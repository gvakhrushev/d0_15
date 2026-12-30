"""Exact controls for SUBSTITUTION_RU.md, over Q(p)."""
from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product, permutations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] /
                       "d0_condensed_observations_2026-12-29"))
from check_observations import Golden, ONE, PHI, R, ZERO, check

P, Q, TWO, THREE = R, R*R, Golden(2), Golden(3)


@lru_cache(None)
def power(k):
    if k < 0:
        return PHI*power(k+1)
    return P*power(k-1) if k else ONE


@lru_cache(None)
def words(n):
    return tuple("".join(w) for w in product("AB", repeat=n))


@lru_cache(None)
def mass(w):
    return power(len(w)+w.count("B"))


def jump(x, w):
    return x(w)-P*x(w+"A")-Q*x(w+"B")


def base(w):
    if not w:
        return ZERO
    if w.startswith(("A", "BA")):
        return -P
    return ONE if len(w) <= 2 else ZERO if len(w) == 3 else -ONE


def twin(w, orientation):
    # All spans and readings in this checker are multiplied by 3.
    x = TWO*base(w[::2])
    if len(w) % 2:
        x += TWO*jump(base, w[:-1:2])-ONE
    if len(w) >= 4 and w[:3] in ("AAB", "ABA"):
        t = orientation if w[:3] == "AAB" else -orientation
        x += t*P*(Q if w[3] == "A" else -P)
    return x


def plus(w):
    return twin(w, ONE)


def minus(w):
    return twin(w, -ONE)


@lru_cache(None)
def left(x, w):
    if not w:
        return ZERO
    a = left(x, w[:-1])
    if w[-1] == "B":
        a += mass(w[:-1])*x(w[:-1])-mass(w)*x(w)
    return a


def right(x, w):
    return left(x, w)+mass(w)*x(w)


def moved(x, u, a, b):
    # The common comparator at u b a sees L_(u b a B) and R_(u a b A).
    return left(x, u+b+a+"B")-right(x, u+a+b+"A")


def strict(a, b):
    return a*b < ZERO


def inside_plus(w):
    return twin(w, Golden(Fraction(3, 4)))


def inside_minus(w):
    return twin(w, Golden(Fraction(-3, 4)))


def both_ends(x, w):
    # Independent propagation using only the old d and the left child.
    lo, hi, u = ZERO, x(""), ""
    for c in w:
        edge = lo+mass(u+"A")*x(u+"A")
        if c == "A":
            hi = edge
        else:
            lo = edge+mass(u)*jump(x, u)
        u += c
    return lo, hi


def vertex_checks():
    for k in range(10):
        for w in words(k):
            ans = jump(plus, w)
            check(ans in (ONE, -ONE), "missing jump")
            for x in (plus, minus, inside_plus, inside_minus):
                check(-THREE <= x(w) <= THREE and jump(x, w) == ans, "wrong old response")
                check(both_ends(x, w) == (left(x, w), right(x, w)), "end propagation")
                check(left(x, w+"B")-right(x, w+"A") == mass(w)*ans, "boundary")
    for x in (plus, minus, inside_plus, inside_minus):
        check(x("BAB") == ONE*THREE and all(x("BAB"+v) == -THREE for v in words(6)),
              "lost budget witness")
        check(x("") == ZERO, "moved external endpoint")
    print("old data: 1023 vertices, four representatives, identical signed jumps and budget 1")


def adjacent(word, pos):
    return word[:pos]+word[pos:pos+2][::-1]+word[pos+2:]


def exchanges():
    def two(word):
        return adjacent(adjacent(word, 3), 2)

    for w in words(5):
        v = two(w)
        check(mass(w) == mass(v) and adjacent(adjacent(v, 2), 3) == w, "inverse")
    check(two("ABABB") == "ABBAB" and two("ABABA") == "ABAAB", "wrong recipients")
    for x, t in ((plus, ONE), (minus, -ONE),
                 (inside_plus, Golden(Fraction(3, 4))), (inside_minus, Golden(Fraction(-3, 4)))):
        a = left(x, "ABBAB")-right(x, "ABAAB")
        check(a == t*power(8), "overlapping pairs")
        check(left(x, "AABAB")-right(x, "AAAAB") == t*power(9), "second witness")
        check(a == t*Q*mass("ABAB"), "normalisation")
    # L is the upper bound in #596 for unscaled readings of budget 1.
    bound = TWO*(ONE+Q)*power(-2)
    error = bound*(mass("ABBAB"+"A"*8)+mass("ABAAB"+"B"*8))
    check(Golden(4)*error < power(8), "uncontrolled tails")
    check(left(plus, "ABBA")-right(plus, "ABAA") == TWO*power(8), "tie witness +")
    check(left(minus, "ABBA") == right(minus, "ABAA"), "tie witness -")
    # All equal-weight transpositions on a fixed depth and every affected edge.
    counts = []
    for n in range(1, 5):
        flips = []
        for a, b in combinations(words(n), 2):
            if mass(a) != mass(b):
                continue
            table = {a: b, b: a}
            for k in range(n):
                for w in words(k):
                    l, r = w+"B"+"A"*(n-k-1), w+"A"+"B"*(n-k-1)
                    u, v = table.get(l, l), table.get(r, r)
                    if strict(left(plus, u)-right(plus, v), left(minus, u)-right(minus, v)):
                        flips.append((a, b, w))
        counts.append(len(flips))
    check(counts == [0, 0, 0, 1] and flips == [("AABB", "BABA", "BA")], "first strict swap")
    check(left(plus, "AABB")-right(plus, "BAAB") == power(7), "strict +")
    check(left(minus, "AABB")-right(minus, "BAAB") == -power(10), "strict -")
    print("strict swaps on levels 1..4:", *counts, "AABB/BABA at BA; one-slot tie at ABA")
    print("overlap: 32 inverse checks; 3*raw gap = t*p^8 at ABAB, signs fixed by 13 letters")


# All pairings on slots (1,2),(3,4),... or on (2,3),(4,5),... separately.
# Before the boundary the two histories agree, so orientations may change
# independently but pair counts agree. At the boundary their tails are fixed.
MIX = ("AB", "BA")
SAME = (("AA", "AA"), ("BB", "BB"))+tuple(product(MIX, MIX))
LAST = tuple(product(MIX, MIX))+tuple(product(("AA",), MIX))+tuple(product(MIX, ("BB",)))


@lru_cache(None)
def kind(w):
    if len(w) < 8:
        return w
    even = w if len(w) % 2 == 0 else w+"A"
    return (plus(even), minus(even), len(w) % 2)


@lru_cache(None)
def local(x, w, a, last):
    f = right if last else left
    return (f(x, w+a)-left(x, w))*power(-len(w)-w.count("B"))


def one_phase(offset):
    start = [(a, a, ZERO, ZERO) for a in ("A", "B")] if offset else [("", "", ZERO, ZERO)]
    todo = deque(start)
    seen = set()
    cut, ties = 0, 0
    check(THREE*TWO*(ONE+Q)*power(-2) < Golden(24), "unsafe tail bound")
    while todo:
        u, v, g, h = todo.popleft()
        check(mass(u) == mass(v) and len(u) == len(v), "bad common scale")
        key = (kind(u), kind(v), g, h)
        if key in seen:
            continue
        seen.add(key)
        for a, b in LAST:
            x = g+local(plus, u, a, True)-local(plus, v, b, False)
            y = h+local(minus, u, a, True)-local(minus, v, b, False)
            check(not strict(x, y), "opposite strict results in a single alignment")
            ties += (x == ZERO) != (y == ZERO)
            # At any two interior points of the segment equalities agree too.
            check((Golden(7)*x+y == ZERO) == (x+Golden(7)*y == ZERO), "interior tie")
        for a, b in SAME:
            scale = power(-2-a.count("B"))
            x = (g+local(plus, u, a, False)-local(plus, v, b, False))*scale
            y = (h+local(minus, u, a, False)-local(minus, v, b, False))*scale
            if min(x, y) > Golden(24) or max(x, y) < Golden(-24):
                cut += 1
            else:
                todo.append((u+a, v+b, x, y))
    print("fixed alignment", offset, "states", len(seen), "tail exclusions", cut,
          "one-sided terminal ties", ties)


def block_exchange(w, k):
    # Move the two length-k blocks using adjacent exchanges only when
    # the last control pair says AB. This is a logical permutation test.
    if w[2*k:] != "AB":
        return w
    for j in range(k):
        for i in range(k+j-1, j-1, -1):
            w = adjacent(w, i)
    return w


def thresholds():
    # t where the block comparison changes sign on the open interval.
    def divide(a, b):
        norm = b.a*b.a-b.a*b.b-b.b*b.b
        check(norm != 0, "zero slope")
        return a*Golden(Fraction(b.a-b.b, norm), Fraction(-b.b, norm))

    all_cuts, counts = set(), []
    for k in range(1, 8):
        cuts = set()
        for a, b in permutations(words(k), 2):
            y = moved(plus, "", a, b)
            z = moved(minus, "", a, b)
            if strict(y, z):
                t = divide(-y-z, y-z)
                check(-ONE < t < ONE and (ONE+t)*y+(ONE-t)*z == ZERO, "bad cut")
                cuts.add(t)
        all_cuts |= cuts
        counts.append(len(cuts))
    check(counts == [0, 0, 1, 3, 3, 45, 152], "changed cut census")
    # Choose 15 thresholds near equal spacing. The same comparisons work
    # as a fixed list or as a balanced decision tree with four answers.
    chosen = []
    for j in range(1, 16):
        c = Golden(Fraction(j, 8)-1)
        chosen.append(min(all_cuts, key=lambda t: ((t-c)*(t-c), t)))
    seq = [-ONE]+chosen+[ONE]
    check(all(a < b for a, b in zip(seq, seq[1:])), "duplicate cut")
    gap = max(b-a for a, b in zip(seq, seq[1:]))
    check(gap < Golden(Fraction(1, 5)), "too coarse")
    print("distinct interior thresholds at lengths 1..7:", *counts,
          "fixed 15 or adaptive 4 give error < 1/10")


def universal():
    total = 0
    for k in range(1, 6):
        for w in words(2*k+2):
            p = block_exchange(w, k)
            expected = w[k:2*k]+w[:k]+"AB" if w[2*k:] == "AB" else w
            check(p == expected and block_exchange(p, k) == w and mass(p) == mass(w), "block")
            total += 1
    check(moved(plus, "", "ABA", "ABB") == Golden(-309, 500) > ZERO, "block pair +")
    check(moved(minus, "", "ABA", "ABB") == Golden(131, -212) < ZERO, "block pair -")
    # Sum of common-prefix masses in a path through the leaves.
    dist = {}
    for u, v in combinations(words(3), 2):
        i = next(i for i in range(3) if u[i] != v[i])
        dist[u, v] = dist[v, u] = mass(u[:i])
    best = min(sum((dist[u, v] for u, v in zip(row, row[1:])), ZERO)
               for row in permutations(words(3)))
    check(best == THREE, "wrong connection cost")
    print("controlled block swap:", total, "words incl. inactive formats; 40320 paths, minimum 3")
    pruned = 0
    for size in range(1, 9):
        for leaves in combinations(words(3), size):
            # Prim's algorithm with the common-prefix metric.
            tree, other, cost = {leaves[0]}, set(leaves[1:]), ZERO
            while other:
                price, v = min((dist[u, v], v) for u in tree for v in other)
                tree.add(v)
                other.remove(v)
                cost += price
            alive = {u[:i] for u in leaves for i in range(4)}
            branching = sum((mass(u) for u in alive
                             if u+"A" in alive and u+"B" in alive), ZERO)
            amount = sum((mass(u) for u in leaves), ZERO)
            check(cost == branching, "pruned tree formula")
            check(cost >= THREE*amount-(ONE-amount)*power(-2), "omitted one-child vertices")
            pruned += 1
    print("pruned trees:", pruned, "nonempty leaf sets, exact connection cost and lower bound")


if __name__ == "__main__":
    vertex_checks()
    exchanges()
    one_phase(0)
    one_phase(1)
    universal()
    thresholds()
