"""Exact finite controls for ONE_READING_RU.md. All comparisons in Q(p)."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb, isqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[4] /
                       "d0_condensed_observations_2026-12-29"))
from check_observations import Golden, ONE, R, ZERO, check

P, Q, TWO = R, R*R, Golden(2)


@lru_cache(None)
def power(k):
    return P*power(k-1) if k else ONE


def cost(w):
    return len(w)+w.count("B")


def mass(w):
    return power(cost(w))


@lru_cache(None)
def words(n):
    return tuple("".join(row) for row in product("AB", repeat=n))


def tree(n):
    for k in range(n+1):
        yield from words(k)


def exchange(w, name):
    if name.startswith(w+"B"):
        return w+"AA"+name[len(w)+1:]
    if name.startswith(w+"AA"):
        return w+"B"+name[len(w)+2:]
    return name


def defect(route, s, amp):
    # Read from the receiver towards the source, including the initial point.
    drift = ZERO
    for w in route:
        if s.startswith(w+"B"):
            drift += amp(w)
        elif s.startswith(w+"AA"):
            drift += -amp(w)
        s = exchange(w, s)
    return s, drift


def squares():
    def bad(w):
        return mass(w) if w.endswith("B") else ZERO

    n = 0
    for w in ("B", "BA", "ABB"):
        for u in tree(4):
            loop = [w, w+"AA"+u, w, w+"B"+u]
            for tail in words(4+len(u)):
                s = w+tail
                check(defect(loop, s, mass) == (s, ZERO), "square")
                check(defect([w, w], s, bad) == (s, ZERO), "involution")
                n += 1
            s = w+"B"+u+"B"
            check(defect(loop, s, mass) == (s, ZERO), "edge")
        cycle = [w, w+"AA", w, w+"B"]
        for k in range(1, 9):
            x = w+"BB"
            check(defect(cycle*k, x, bad) == (x, -Golden(k)*mass(w+"B")), "drift")
    print("%d square and two-step tests; 24 accumulated errors for the bad rule" % n)


def parity_controls():
    # At relative cost 2m+3 all four prefixes are complete.
    for m in range(1, 9):
        source = ("B"+"A"*(2*m+1), "A"+"B"*(m+1))
        dest = ("A"*(2*m)+"BA", "A"*(2*m)+"AB")
        check(len(set(source+dest)) == 4, "collision")
        check(set(map(cost, source+dest)) == {2*m+3}, "not the same cut")
        for r in (Fraction(1, 2), Fraction(3, 4)):
            def tag(word):
                bits = "".join("0" if c == "A" else "10" for c in word)
                return sum((r**i for i, bit in enumerate(bits) if bit == "1"), Fraction())

            def jump(k):
                return r**k*(1-r/(1-r*r))

            # Common prefix v=B of cost two. Differences use the same tails.
            d1 = tag("B"+source[0])-tag("B"+dest[0])
            d2 = tag("B"+source[1])-tag("B"+dest[1])
            check(d1-d2 == jump(2)-jump(2+2*m), "jump identity")
            for sign in (-1, 1):
                delivered = Golden(d1-d2)+Golden(Fraction(sign, 3))*power(2+2*m)
                check(delivered*Golden(jump(2)) > ZERO, "not stuck")
    for i in range(20):
        w = "B"+"A"*i+"B"
        check(cost(w) == i+4, "wrong antichain")
        low = Golden(Fraction(1, 2)**cost(w))
        high = Golden(Fraction(3, 4)**cost(w))
        check(low < mass(w) < high, "normalized shift")
    print("16 same-cost controls, strict same sign on both inputs; 20 disjoint supports")


def clocks():
    count = 0
    for n in range(1, 13):
        images = defaultdict(set)
        for u in words(n+1):
            y = exchange("", u)
            check(len(y) >= n and exchange("", y) == u, "lookahead / inverse")
            check(cost(y) == cost(u), "not cost preserving")
            images[u[:n]].add(y[:n])
            count += 1
        bad = {u for u, outputs in images.items() if len(outputs) > 1}
        wanted = {"A"} if n == 1 else {"AA"+x for x in words(n-2)}
        check(bad == wanted, "wrong unresolved words")
    print("%d continuations to N=12, exactly one raw letter of lookahead" % count)


def binomial(m, j):
    return Golden(comb(m, j))*power(m+j) if 0 <= j <= m else ZERO


@lru_cache(None)
def minimum(m):
    gaps = []
    shared = ZERO
    for j in range(m+3):
        a = binomial(m+1, j-1)
        b = binomial(m, j)
        shared += min(a, b)
        gaps.append(b+Q*binomial(m, j-1))
    d = 5*m*m+12*m+8
    ceiling = isqrt(d)
    ceiling += (ceiling*ceiling < d)
    index = (3*m+4-ceiling)//2
    error = gaps[index]
    check(ZERO < error <= ONE and error == max(gaps) == ONE-shared, "TV formula")
    return error


def early_and_full():
    count, cases = 0, 0
    for n in range(2, 13):
        for k in range(n-1):
            m = n-k-2
            groups = defaultdict(lambda: ([], []))
            schedule = {}
            for u in words(n):
                if u.startswith("AB"):
                    schedule[u] = u
                else:
                    side = int(u.startswith("AA"))
                    v = u[1+side:1+side+k]
                    groups[v, u.count("B")][side].append(u)
            for left, right in groups.values():
                for u, v in zip(left, right):
                    schedule[u], schedule[v] = v, u
                for u in left+right:
                    schedule.setdefault(u, u)
            success = defaultdict(lambda: ZERO)
            for u in words(n):
                v = schedule[u]
                check(schedule[v] == u and mass(u) == mass(v), "mass or inverse")
                if u == v:
                    continue
                if u.startswith("B"):
                    kept = u[1:1+k]
                    check(v.startswith("AA"+kept), "wrong preserved tail on AA")
                else:
                    kept = u[2:2+k]
                    check(v.startswith("B"+kept), "wrong preserved tail on B")
                success[kept, u[0]] += mass(u)
            for w in words(k):
                for side in "AB":
                    check(success[w, side] == Q*mass(w)*(ONE-minimum(m)), "word optimum")
            count += len(schedule)
            cases += 1
    for m in range(257):
        minimum(m)
    check(minimum(0) == ONE and minimum(1) == P, "endpoints")
    print("%d raw cuts/tail lengths, %d named inputs; optimal laws for m=0..256" %
          (cases, count))


def conjugate(x):
    return Golden(x.a-x.b, -x.b)


@lru_cache(None)
def left(u):
    if not u:
        return ZERO
    return left(u[:-1])+(mass(u[:-1]+"A") if u[-1] == "B" else ZERO)


@lru_cache(None)
def exact(n):
    if n <= 0:
        return ("",) if n == 0 else ()
    return tuple("A"+w for w in exact(n-1))+tuple("B"+w for w in exact(n-2))


def conjugate_controls():
    sixteen = Golden(16)
    neutral = different = 0
    for n in range(3, 11, 2):
        # A fixed initial B, arbitrary sources of the two tails on the exact cut.
        for a, b in product(exact(n), repeat=2):
            if a == b:
                continue
            d = left("B"+a)-left("B"+b)-power(n+2)
            if d == ZERO:
                neutral += 1
                continue
            t = conjugate(d)
            number = d.a*d.a-d.a*d.b-d.b*d.b
            check(number != 0 and d*t == Golden(number), "integer norm")
            check(t*t >= ONE and sixteen*t*sixteen*t > Golden(64), "mask")
            different += 1
    for k in range(1, 33):
        u = "B"+"A"*(2*k+1)
        n = cost(u)
        names = ["B"+w for w in ("B"+"A"*(2*k+1), "A"+"B"*(k+1),
                                 "A"*(2*k+3), "A"*(2*k+1)+"B")]
        check(len(set(names)) == 4 and {cost(w) for w in names} == {n+2}, "prices")
        sl, sr, dl, dr = names
        check(left(sl)-left(sr) == mass(sr), "old boundary")
        d = left(dl)-left(dr)-mass(dr)
        check(d == -power(n), "new pair")
        from_slots = conjugate(left(sl)-left(dl))-conjugate(left(sr)-left(dr))
        check(from_slots == -conjugate(d), "difference transfer")
        threshold = sixteen*conjugate(d)*conjugate(d)
        check(threshold*power(2*n) == sixteen, "budget lower bound")
        # Test both signs directly on f0 +/- (threshold+1)*z.
        old = Golden(Fraction(-1, 3)) if len(u) % 2 else ZERO
        answers = [d*(old+sign*(threshold+ONE))+sixteen*from_slots for sign in (ONE, -ONE)]
        check(answers[0]*answers[1] < ZERO, "separate finite inputs")
    print("conjugate control: %d unchanged gaps, %d masked pairs, 32 sharp scales" %
          (neutral, different))


if __name__ == "__main__":
    squares()
    parity_controls()
    clocks()
    early_and_full()
    conjugate_controls()
