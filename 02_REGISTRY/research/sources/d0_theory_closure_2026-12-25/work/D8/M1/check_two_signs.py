"""Finite checks of TWO_SIGNS_RU.md. No floats or optimisable asserts."""
from collections import defaultdict
from functools import lru_cache
from itertools import product

from check_substitution import (
    Golden, ONE, P, Q, TWO, ZERO, check, jump, left, mass,
    minus, plus, power, right, strict, words,
)


def paid():
    # Projection on a correct interior row, with the omitted bit exposed.
    # r receives B at the turn. Its previous contents are restored.
    def one(x, m, sigma, common, old_r, wrong=False):
        a, c, h = x
        route = h[m]
        if route:
            a, c = c, a
        holder = a
        # The two assigned entries agree on an accepted inner row.
        scores = (common, common)
        submitted = m ^ (1-scores[0])
        correction = (1-scores[sigma]) ^ wrong
        pol = submitted ^ correction
        pol, r = old_r, pol
        flip = 1-r
        k = list(h)
        k[flip] ^= 1
        read = r
        pol, r = r, pol
        check(r == old_r, "old r lost")
        pol ^= correction
        check(pol == submitted, "inverse orientation")
        if k[m]:
            a, c = c, a
        return (a, c, tuple(k)), (route, holder, k[m]), read

    possible = []
    for table in product((0, 1), repeat=4):
        fibers = [{table[2*m], table[2*m+1]} for m in (0, 1)]
        if fibers[0].isdisjoint(fibers[1]):
            possible.append(table)
    check(possible == [(0, 0, 1, 1), (1, 1, 0, 0)], "one-bit separation")
    groups, selected, total = defaultdict(list), set(), 0
    for bits in product((0, 1), repeat=7):
        a, c, m, h0, h1, sigma, common = bits
        for r in range(4):  # including the two original unformatted contents
            x = a, c, (h0, h1)
            y, w, ans = one(x, m, sigma, common, r)
            back, route, again = one(y, m, sigma, common, r)
            check(back == x and w == route and ans == again == m, "second V")
            check(y[:2] == (a, c), "old letter before second V")
            z, t, b = one((a, c, (h1, h0)), 1-m, sigma, common, r)
            check((t, b, z) == (w, 1-ans, (a, c, y[2][::-1])), "pairing")
            groups[a, c, sigma, common, r, w].append(ans)
            if a != c and (h0, h1) == (1, 0):
                check((w[1] != a) == (ans == 0), "wrong selected path")
                selected.add((sigma, w[1] != a, ans))
            if a != c and h0 == h1 == 0:
                err, _, _ = one(x, m, sigma, common, r, True)
                check(err[0] != a and one(err, m, sigma, common, r, True)[0] == x,
                      "late read hides early failure")
            total += 1
    check(selected == {(s, not m, m) for s, m in product((0, 1), repeat=2)}, "selection")
    check(all(sorted(y) == [0, 0, 1, 1] for y in groups.values()), "mass")
    print("paid projection:", total, "inputs,", len(groups), "balanced paths, 2 orientations")


def cost(w):
    return len(w)+w.count("B")


@lru_cache(None)
def cut(n):
    if n <= 0:
        return ("",)
    return tuple(c+w for c, d in (("A", 1), ("B", 2)) for w in cut(n-d))


def parity():
    cases = 0
    for a in ("B", "BA", "AAB", "BABA"):
        for gap in range(3, 18):
            good = ZERO
            for u in cut(gap-3):
                rest = gap-cost(u)
                options = {2: ("AA", "B"), 3: ("AAA", "AB")}[rest]
                tail, = [t for t in options if len(a+u+t) % 2 == 0]
                check(cost(u+tail) == gap, "cost parity")
                good += mass(u+tail+"A")
                cases += 1
            check(good >= power(4), "conditional mass")
    allowed = [(s, t) for s, t in product((-1, 1), repeat=2) if (s, t) != (-1, 1)]
    chains = [u for u in product((-1, 1), repeat=14)
              if all(pair in allowed for pair in zip(u, u[1:]))]
    check(set(chains) == {(1,)*j+(-1,)*(14-j) for j in range(15)}, "sign chains")
    print("cost and parity:", cases, "stopped prefixes, 15 possible sign chains of length 14")


def weave(u, t):
    return "".join(x+y for x, y in zip(u, t))


def partial_recovery():
    # All x in check_substitution are scaled by 3. The recovered y here is 2y.
    count = 0
    for e in ("AA", "AB", "BA", "BB", "ABBA"):
        for x in (minus, plus):
            def recovered(u):
                return sum((mass(t)*x(e+weave(u, t)) for t in words(len(u))), ZERO)

            for k in range(5):
                for u in words(k):
                    direct = set()
                    for t in words(k):
                        w = e+weave(u, t)
                        check(jump(x, w+"A") == jump(x, w+"B"), "duplicate children")
                        direct.add(jump(x, w)+jump(x, w+"A"))
                    check(direct == {jump(recovered, u)}, "two-step inversion")
                    count += 1
    print("recovery under five even prefixes:", count, "two-step identities")


def constant(w):
    return ONE


def alt(w):
    # Three times the span of F in (8).
    return (ONE if len(w) % 2 == 0 else ZERO) * Golden((-1)**(len(w)//2))


def bar(x):
    return Golden(x.a-x.b, -x.b)


def abs_g(x):
    return x if x >= ZERO else -x


def control_pairs():
    # P has saturated jumps on the two descendants B, AA of v=B.
    # P and F are scaled by 3. Lip(3P)<=2, K=32 is sufficient.
    v = "B"
    def step(w, tail):
        padded = w+tail*5
        return sum((mass(v+t) for t in ("B", "AA")
                    if padded >= v+t+"B"), ZERO)

    for j in range(7):
        for w in words(j):
            check(jump(alt, w) == Golden((-1)**(len(w)//2)), "alternating q")
            p = step(v+w+"B", "A")-step(v+w+"A", "B")
            check(p == (mass(v+w) if cost(w) == 2 else ZERO), "step")
    check((ONE+P)*(ONE+Q)*power(-1) == TWO+power(-1) < Golden(4), "oscillation")
    total = strict_pairs = ties = margins = 0
    for n in (3, 5, 7, 9):
        stems = [v+w for w in cut(n) if cost(w) == n]
        for a, b in product(stems, repeat=2):
            if a == b:
                continue
            delta = left(constant, a)-right(constant, b)
            base = left(alt, a)-right(alt, b)
            shift = step(a, "A")-step(b, "B")
            ensemble = [Golden(e)*base+Golden(96*t)*delta-shift
                        for e, t in product((-1, 1), repeat=2)]
            check(min(ensemble) <= ZERO <= max(ensemble), "four preparations")
            both = min(ensemble) < ZERO < max(ensemble)
            check(both == (delta != ZERO or shift == ZERO), "strict/tie criterion")
            strict_pairs += both
            ties += not both
            total += 1
            if delta == ZERO:
                continue
            for l in range(13):
                ratio = bar(power(l))*power(-l)
                c = bar(delta)-TWO*ratio*delta
                check(abs_g(Golden(4)*c) > ONE and abs_g(c*bar(c)) >= ONE,
                      "uniform arithmetic gap")
                margins += 1
    check(ties > 0, "missing equality")
    print("station:", total, "source pairs,", strict_pairs, "strict,", ties,
          "saturated,", margins, "integer label margins")


def scales_and_raw():
    raw, scales = 0, 0
    v = "B"
    u = v+"AABB"
    lo, hi = left(constant, u), right(constant, u)

    def tent(z):  # Six times H.
        return max(ZERO, min(z-lo, hi-z))

    check(tent(hi)-tent(left(constant, u+"B")) == -mass(u+"B"), "lost span")
    for j in range(1, 21):
        for i, k in product(range(j), repeat=2):
            a, b = v+"A"*i+"B", v+"B"*k+"A"
            d = left(constant, a)-right(constant, b)
            check(d == mass(v)*(power(i+1)+power(2*k+2)-ONE), "raw gap")
            check(d == ZERO if i == k == 0 else d <= -mass(v)*power(3), "raw bound")
            check(tent(left(constant, a)) == tent(right(constant, b)) == ZERO,
                  "unexpected visible point")
            # Three times F-16z. Test even the worst allowed drift
            # for C=1, without drift on the stationary input.
            result = left(alt, a)-right(alt, b)-Golden(48)*d
            check(result > (ZERO if d == ZERO else Golden(3)*mass(v)),
                  "preselected raw signs")
            raw += 1
    bridge = "BABABAB"
    start, stop = left(constant, bridge), right(constant, bridge)
    check(start < stop, "empty test")
    for j in range(8):  # all larger j also start with seven As
        for suffix in ("B"+"A"*7, "A"+"B"*7):
            old = ("A"*j+"B"+suffix)[:7]
            for k in range(8):
                changed = old if k == 7 else old[:k]+("A" if old[k] == "B" else "B")+old[k+1:]
                check(changed != bridge and
                      (right(constant, changed) <= start or left(constant, changed) >= stop),
                      "exposed by W")
    check(right(constant, bridge)-left(constant, bridge+"B") == mass(bridge+"B")
          and TWO*(left(constant, bridge+"B")-start) > stop-start, "triangle slope")
    for stem in ("B", "AB"):
        for k in range(1, 33):
            m = 2*k
            n = cost(stem)+m+1
            w = stem+"A"*(m+1)
            r = ("B"+"A"*(m+1), "A"+"B"*(k+1))
            for first in ("A"*m+"BA", "A"*(m+3)):
                s = (first, "A"*(m+1)+"B")
                check(len(set(r+s)) == 4 and {cost(t) for t in r+s} == {m+3},
                      "two disjoint transpositions")
                d = left(constant, stem+s[0])-right(constant, stem+s[1])
                if first.endswith("BA"):
                    check(d == ZERO, "single coordinate")
                    continue
                check(d == -mass(w), "span")
                zero = left(plus, stem+s[0])-right(plus, stem+s[1])-Golden(48)*bar(d)
                chosen = zero+Golden(96)*bar(power(n))*power(-n)*d
                check(strict(zero, chosen), "opposite answers at label n")
                check(power(-2*n)*abs_g(d) == abs_g(bar(d)), "budget bound")
                scales += 1
    print("old clock:", raw, "positions;", scales, "scales, empty label against n")


if __name__ == "__main__":
    paid()
    parity()
    partial_recovery()
    control_pairs()
    scales_and_raw()
