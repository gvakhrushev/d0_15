"""Exact tests for AMPLITUDE_RU.md, using the arithmetic of the D0 archive."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] /
                       "d0_condensed_observations_2026-12-29"))
from check_observations import Golden, ONE, PHI, R, ZERO, check

P = R
HALF = Golden(Fraction(1, 2))
D = Golden(Fraction(2, 3))
I, J, K, L = "AABA", "AABB", "ABAA", "ABAB"


@lru_cache(None)
def power(n):
    if n < 0:
        return PHI*power(n+1)
    return ONE if n == 0 else P*power(n-1)


def sq(x):
    return x*x


def words(depth):
    return ("".join(a) for a in product("AB", repeat=depth))


def length(word):
    return len(word)+word.count("B")


def weight(word):
    return power(length(word))


def h(v):
    return {I: D*power(3), J: -D*power(2),
            K: -D*power(3), L: D*power(2)}.get(v[:4], ZERO)


def verify_no_shorter():
    # At depth 4 unchanged cells must keep their length multisets.
    counts = []
    for m in (0, 1):
        all_costs = range(4+m, 2*(4+m)+1)
        options = list(combinations_with_replacement(all_costs, 2**m))
        stock = Counter(length(v+s) for v in (I, J, K, L) for s in words(m))

        def value(pair):
            return sum((power(j) for j in pair), ZERO)

        for v in words(4):
            old = tuple(sorted(length(v+s) for s in words(m)))
            check([x for x in options if value(x) == weight(v)] == [old], "nonunique")
        seen = 0

        def exhaust(left, k, delta):
            nonlocal seen
            if not k:
                check(not left, "lost length")
                seen += 1
                check(delta[0] == ZERO or
                      delta != [delta[0], -delta[0], -delta[0], delta[0]], "short lift")
                return
            for choice in options:
                take = Counter(choice)
                if not (take-left):
                    exhaust(left-take, k[1:], delta+[value(choice)-weight(k[0])])

        exhaust(stock, (I, J, K, L), [])
        counts.append(seen)
    print("short registers: exhausted active length tables", *counts, "no nonzero response")


def assignment(n, mode):
    perm = {w: w for w in words(n+2)}

    def swap(a, b):
        check(a != b and perm[a] == a and perm[b] == b, "reused endpoint")
        check(length(a) == length(b)+1, "not consecutive")
        perm[a], perm[b] = b, a

    for r in words(n-4):
        swap((K if mode == "hidden" else I)+r+"AB", K+r+"AA")
        for c in "AB":
            plus, minus = {"hidden": (J, J), "aligned": (L, J), "cross": (J, L)}[mode]
            swap(plus+r+"B"+c, minus+r+"A"+c)
    return perm


def measure(n, perm):
    check(all(perm[y] == w for w, y in perm.items()), "not an involution")
    delta = defaultdict(lambda: ZERO)
    distribution = Counter()
    mean = variance = tv = kraft = compensated = ZERO
    for w, y in perm.items():
        f = power(length(y)-length(w))
        mass = weight(w)
        delta[w[:n]] += mass*(f-ONE)
        distribution[length(w), length(y)] += 1
        mean += mass*f
        variance += mass*sq(f-ONE)
        tv += mass*max(f-ONE, ONE-f)
        kraft += weight(y)
        compensated += mass*sq(f)
    check(mean == kraft == ONE and variance == compensated-ONE, "wrong column")
    check(variance == HALF*tv == Golden(2)*power(9), "sharp integer price")
    check(power(2)*variance == Golden(2)*power(11) and
          P*variance == Golden(2)*power(10), "both old rejections")
    return dict(delta), distribution


def pair():
    count = 0
    for n in range(4, 11):
        aligned, bills = measure(n, assignment(n, "aligned"))
        hidden, same = measure(n, assignment(n, "hidden"))
        cross, other = measure(n, assignment(n, "cross"))
        check(bills == same == other, "length data")
        check(all(v == ZERO for v in hidden.values()), "visible inside cell")
        check(sum(aligned.values(), ZERO) == ZERO, "moved root")
        for v in words(n):
            expected = Golden(Fraction(3, 2))*P*weight(v)*h(v)
            check(aligned[v] == expected, "bad gain")
            check(cross[v] == (-expected if v[:4] in (J, L) else expected), "bad crossing")
        check(cross != aligned and any(x != ZERO for x in cross.values()), "weak control")
        count += len(aligned)*4
    print("depths 4..10:", count, "names per rule; equal length tables and rejection powers, aligned/zero/cross")


def many_steps():
    # Every charge slack can only decrease the final f. Check the support
    # inequalities at the integer envelope, including cancelled shifts.
    cases = 0
    for t in range(1, 8):
        for row in combinations_with_replacement(range(-3, 7), t):
            u = sum(max(-k, 0) for k in row)
            d = sum(((ONE-power(k))*power(-2) for k in row if k > 0), ZERO)
            g = power(sum(row))
            q = d-Golden(u)
            check(d <= Golden(sum(max(0, k) for k in row)), "excess saving")
            check(sum((power(k)-ONE for k in row if k < 0), ZERO) >= P*Golden(u),
                  "improvement too cheap")
            check(q <= ZERO or g <= P, "no support gap")
            if g < ONE:
                if t <= 2:
                    check(sq(ONE-g)+power(3)*(ONE-g) >= power(3)*q, "one or two steps")
                else:
                    check(Golden(t)*sq(ONE-g) >= power(2)*q, "many steps")
            cases += 1
    print("integer address envelopes:", cases, "rows; all signs, 1..7 stages")


def root_approx(t):
    lo, hi = Fraction(0), Fraction(1)
    for _ in range(30):
        mid = (lo+hi)/2
        if Golden(t*mid*mid) <= P:
            lo = mid
        else:
            hi = mid
    return Golden(lo)


def sharp():
    # Rational lower approximations to sqrt(p/t). Store only the changed
    # ends of the old complete code. All other equal-depth words stay put.
    for t in (3, 4, 9, 16):
        n = 128
        j = 16
        parents = [v for v in words(j) if v.count("B") == j//2]
        z = parents[0]
        rows = [parents[1+k*(n-1):1+(k+1)*(n-1)] for k in range(t)]
        check(len(rows[-1]) == n-1, "not enough distinct gain groups")
        donors = [w+"B" for w in rows[0]+[z]]
        tail = ["A"*7+w for w in words(7)]
        lot = {z+"B", *[w+"B" for row in rows for w in row],
              *[w+"A" for row in rows for w in row]}
        shifts = Counter()
        for k, row in enumerate(rows):
            table = {w: w for w in lot}
            for v, b in zip(row, rows[0]):
                if k:
                    table[v+"B"] = b+"B"
                table[v+"A"] = v
            for w, suffix in zip(donors, tail):
                table[w] = z+"B"+suffix
            ends = sorted(table.values())
            check(not any(b.startswith(a) for a, b in zip(ends, ends[1:])), "prefix collision")
            # No unchanged outside address can clash with a shortened or extended one.
            for dest in ends:
                if len(dest) == j:
                    check(dest+"A" in lot and dest+"B" in lot, "short outside collision")
                else:
                    check(dest[:j+1] in lot, "long outside collision")
            check(sum((weight(v) for v in ends), ZERO) <=
                  sum((weight(v) for v in lot), ZERO), "overbudget code")
            for a, b in table.items():
                shifts[a] += length(b)-length(a)
        gain = root_approx(t)
        check(ZERO < gain < P and Golden(t)*sq(gain) <= P, "bad gain approximation")
        groups = defaultdict(lambda: ZERO)
        for v in lot:
            cap = power(shifts[v])
            if v in donors:
                check(cap <= power(14*t), "short donor")
                groups[cap] += weight(v)
            elif shifts[v]:
                check(cap == PHI and v[-1] == "A", "unexpected high name")
                groups[ONE+gain] += weight(v)
        rest = ONE-sum(groups.values(), ZERO)
        check(rest > ZERO, "no remaining mass")
        extra = sum(((f-ONE)*w for f, w in groups.items()), ZERO)
        check(ZERO < extra < rest, "reserve for balancing")
        # Multiply V and L1 by rest to avoid division in Q(p).
        variance = rest*sum((sq(f-ONE)*w for f, w in groups.items()), ZERO)+sq(extra)
        l1 = rest*(sum((max(f-ONE, ONE-f)*w for f, w in groups.items()), ZERO)+extra)
        check(ZERO < P*sq(l1) <= Golden(t)*sq(variance) <
              P*sq(l1)*sq(Golden(Fraction(101, 100))), "sharp envelope")
    print("sharpness: prefix codes for 3/4/9/16 stages, 128 donors, V/L1 within 1 percent")


def field():
    # z_j in Z[p] in units of one common positive factor. Greedily build
    # transfers through a single balancing cell. No matrix search needed.
    cells = list(words(3))
    coeff = [(1, 2), (0, -1), (-3, 2), (2, -2), (1, -1), (-1, 1), (2, 0)]
    target = [Golden(a, b) for a, b in coeff]
    target.append(-sum(target, ZERO))
    m = 12
    shift = 3+m+m//2+2
    free = defaultdict(list)
    for c in cells:
        for s in words(m):
            free[c, length(c+s)].append(c+s)
    result = defaultdict(lambda: ZERO)
    swaps = 0
    for v, pair in zip(cells, coeff):
        for j, a in enumerate(pair):
            source, dest = (cells[-1], v) if a >= 0 else (v, cells[-1])
            for _ in range(abs(a)):
                x = free[source, shift+j-2].pop()
                y = free[dest, shift+j-1].pop()
                result[source] += weight(y)-weight(x)
                result[dest] += weight(x)-weight(y)
                swaps += 1
    check(all(result[c] == power(shift)*z for c, z in zip(cells, target)), "field direction")
    print("field direction: 8 cells,", swaps, "disjoint swaps, two independent coefficients")


def local_and_scale():
    # AAB and ABA agree locally in this experiment. The third presentation fails.
    s = weight(I+"BB")
    y = weight(J+"AA")
    check(y-s == power(10), "single crossing delta")
    b = [y-s, s-y, ZERO, ZERO]
    check(b[0]+b[1] == b[2]+b[3] == ZERO and b[0]+b[2] != ZERO, "missing third")
    z = [weight(v)*h(v) for v in (I, J, K, L)]
    check(z == [D*power(8), -D*power(8), -D*power(8), D*power(8)], "third presentation")
    # Integral interpolation, from the actual three permutations.
    for mode in ("aligned", "hidden", "cross"):
        table = assignment(4, mode)
        for v in words(4):
            row = [table[v+w] for w in words(2)]
            at_half = sum((Fraction(1, 2**len(w)) for w in row), Fraction(0))
            at_p = sum((weight(w) for w in row), ZERO)
            check(at_half == Fraction(1, 16), "wrong number of addresses")
            if mode == "aligned":
                check(at_p == weight(v)*(ONE+Golden(Fraction(3, 2))*P*h(v)), "bad evaluation")
    for v in (I, J, K, L):
        target = weight(v)*(ONE+h(v))
        check(any(Fraction(x).denominator != 1 for x in (target.a, target.b)),
              "unit gain should not be integral")
    # Every projected pair is a difference of means at the same length.
    words4 = list(words(4))
    for i in range(16):
        raw = {v: ONE if v == words4[i] else -ONE for v in words4}

        def contrast(shift):
            vals = [sum((weight(a)*(raw[c+a[0]+"A"+a[1]]+shift)
                        for a in words(2)), ZERO) for c in "AB"]
            return Golden(Fraction(3, 4))*(vals[0]-vals[1])

        check(contrast(Golden(17)) == contrast(ZERO), "constant seen")
        check(Golden(-3) <= Golden(2)*contrast(ZERO) <= Golden(3), "contrast norm")
    print("locality: third presentation, address counts, unit-gain obstruction, constant cancellation")


def numerical_only():
    # Without one integer address, r_i = mu_i f_i suffices for all
    # averaged inequalities. V/L1 can then be arbitrarily small.
    for j in range(1, 33):
        a = Golden(Fraction(1, 2**j))
        data = [(weight(v), ONE+a*h(v)) for v in words(4)]
        check(all(f > P for _, f in data) and any(f > ONE for _, f in data), "lattice gap")
        check(sum((w*f for w, f in data), ZERO) == ONE, "Kraft equality")
        var = sum((w*sq(f-ONE) for w, f in data), ZERO)
        l1 = sum((w*max(f-ONE, ONE-f) for w, f in data), ZERO)
        check(ZERO < var < HALF*l1, "hidden assumption of a code")
    print("numerical relaxation: 32 gains, early bound holds, positive late loss below V=L1/2")


if __name__ == "__main__":
    verify_no_shorter()
    pair()
    many_steps()
    sharp()
    field()
    local_and_scale()
    numerical_only()
