"""Finite tests for D0_GR_VERIFIABLE_ARCHIVE_RU.md, standard library only.

Exact optimizer and slopes use rational arithmetic. Decimal logarithms are
numerical cross-checks for the separate analytical moment proof. The public
five-letter input is the rational midpoint used in check_block_code.py.
No files, repository state or network are needed to run this script.
"""
from collections import defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import prod
import json


def require(condition, note):
    if not condition:
        raise ArithmeticError(note)


def bit_tests(n):
    rows = list(product((0, 1), repeat=n))
    for j in range(n):
        for x in rows:
            y = x[:j] + (1 - x[j],) + x[j + 1:]
            require(sum(a != b for a, b in zip(x, y)) == 1, "wrong challenge")
            # With only x=y promised, the always-agree channel passes.
            require(x[j] != y[j], "diagonal-only control failed")
            require(x[:j] == y[:j], "early transcript leaked the answer")
    # All partitions of four possible two-bit histories induced by binary
    # encoders to four labels. A collision on either side gives a contradiction.
    rows = list(product((0, 1), repeat=2))
    valid = 0
    for code in product(range(4), repeat=4):
        # The second line may even send the full row. Is any judge possible?
        table = {}
        ok = True
        for i, x in enumerate(rows):
            for y in rows:
                for j in range(2):
                    value = x[j] == y[j]
                    if table.setdefault((code[i], y, j), value) != value:
                        ok = False
        require(ok == (len(set(code)) == 4), "separate encoder criterion")
        valid += ok
    require(valid == 24, "not exactly the permutations")


def optimal_profiles(mass):
    """Minimum over full F/R trees. Each step opens one price level."""
    tail = [F(0)] * (len(mass) + 1)
    for i in reversed(range(len(mass))):
        tail[i] = tail[i + 1] + mass[i]

    @lru_cache(None)
    def visit(i, live, later):
        if i == len(mass):
            return F(0), ((),)
        best = None
        winners = []
        for here in range(live + 1):
            branches, j = live - here, i + here
            if j + later + 2 * branches > len(mass):
                continue
            if j < len(mass) and not (later or branches):
                continue
            val, profiles = visit(j, later + branches, branches)
            val += tail[j]
            if best is None or val < best:
                best, winners = val, []
            if val == best:
                winners.extend((here,) + t for t in profiles)
        require(best is not None, "no complete tree")
        return best, tuple(winners)

    return visit(0, 1, 0)


def lengths(profile):
    return [depth for depth, count in enumerate(profile) for _ in range(count)]


def dec(x):
    return D(x.numerator) / D(x.denominator)


def evaluate(qs, ell):
    n = len(qs)
    words = sorted(((prod(q if bit else 1 - q for bit, q in zip(w, qs)), w)
                    for w in product((0, 1), repeat=n)), reverse=True)
    masses = [m for m, _ in words]
    require(sum(masses) == 1, "probabilities")
    optimum, profiles = optimal_profiles(masses)
    require(optimum <= sum(1 + q for q in qs), "missing live code")
    # All reassignments within equal-mass classes are optimal. Maximize the
    # l1 error using all sign vectors and the rearrangement inequality.
    classes = defaultdict(list)
    for i, (m, w) in enumerate(words):
        classes[m].append(i)
    B = 2 * ell + D(2).ln()
    C2 = (8 + 4 * B) * B
    worst = D(0)
    for profile in profiles:
        cost = lengths(profile)
        require(sum(m * l for m, l in zip(masses, cost)) == optimum, "min cost")
        require(abs(sum((-ell * l).exp() for l in cost) - 1) < D('1e-49'), "Kraft")
        red = [ell * l + dec(m).ln() for l, m in zip(cost, masses)]
        mean = sum(dec(m) * r for m, r in zip(masses, red))
        second = sum(dec(m) * r**2 for m, r in zip(masses, red))
        require(-D('1e-48') <= mean <= B, "redundancy")
        require(second <= (8 + 4 * B) * mean - mean**2 + D('1e-48'), "moment")
        for signs in product((-1, 1), repeat=n):
            d = [m * sum(v / (q if a else q - 1) for v, q, a in zip(signs, qs, w))
                 for m, w in words]
            require(sum(d) == 0, "probability derivative")
            best = sum(sum(a * b for a, b in zip(sorted(d[i] for i in ids),
                                                  (cost[i] for i in ids)))
                       for ids in classes.values())
            entropy_d = sum(v * (dec(1-q) / dec(q)).ln() / ell
                            for q, v in zip(qs, signs))
            worst = max(worst, dec(best) - entropy_d)
    bound = C2.sqrt() / ell * sum(1 / dec(q * (1-q)) for q in qs).sqrt()
    require(worst <= bound, "dual-norm bound")
    return optimum, profiles, worst


def hostile(ell):
    # Unary paid tail on the all-F leaf. Its expected price is about one,
    # but the derivative of this extra price divided by n stays macroscopic.
    q = F(2, 5)
    for n in (10, 50, 100):
        prob = (1 - q)**n
        added = 1 // prob
        require(F(99, 100) < prob * added <= 1, "rare surcharge")
        require(prob * added / (1 - q) > F(3, 2), "missing extensive derivative")
        require(dec(prob) * (ell * added)**2 > 25, "missing second moment")


def positive_controls(ell):
    """Check VA12--19 on the five-symbol winner and on hidden histories."""
    def kl(law, ref):
        return sum(x * (x / y).ln() for x, y in zip(law, ref))

    def entropy(law):
        return -sum(x * x.ln() for x in law)

    def norm(weights):
        return [w / sum(weights) for w in weights]

    def close(x, y):
        require(abs(x-y) < D('1e-49'), "inconsistent probability identity")

    # Rational outward bounds on p, u and the actual LB83 collar.
    lo, hi = F(61803, 100000), F(61804, 100000)
    require(lo + lo**2 < 1 < hi + hi**2, "wrong golden enclosure")
    require(lo > F(44, 56)**2 and hi**2 + F(207, 1000)*hi**3 < F(431, 1000),
            "missing uniform separation of the two laws")
    p = (-ell).exp()
    u = p.sqrt() / (1 + p.sqrt())
    q = D('0.412469880568555')
    tape = list(product((0, 1), repeat=5))
    P = [q**sum(w) * (1-q)**(5-sum(w)) for w in tape]
    gross = [p**(5+sum(w)) for w in tape]
    credit = [p**(5+sum(w)-int(all(w[:3]))+int(not any(w))) for w in tape]
    close(sum(credit), D(1))
    net = [w / v for w, v in zip(gross, credit)]
    N = norm(net)
    U = norm([w.sqrt() for w in gross])
    close(sum(x for x, w in zip(U, tape) if w[0]), u)
    G = kl(P, credit)
    J = sum(w.sqrt() for w in gross)
    close(kl(P, N)+G, 2*kl(P, U)+(sum(net)/J**2).ln())
    require(kl(P, N) > 0 and kl(P, N)+G >= 2*kl(P, U), "wrong divergence")
    # Overlap bound before the tail estimate in VA15.
    affinity = sum((x*y).sqrt() for x, y in zip(P, U))
    tau = -affinity.ln()
    low = [i for i in range(len(P)) if (P[i]/credit[i]).ln() <= 2*tau]
    require(sum(min(P[i], N[i]) for i in low) <= affinity.sqrt(), "overlap")

    # VA16 with correlated, highly non-product reference on a hidden extension.
    ends = ((D('.39'), D('.43')), (D('.40'), D('.42')))
    words = list(product((0, 1), repeat=2))
    ref = norm(list(map(D, (2, 1, 7, 2, 9, 3, 5, 1))))
    marg = [ref[2*i]+ref[2*i+1] for i in range(4)]
    laws, divs = [], []
    for s in words:
        law = [prod(ends[i][s[i]] if w[i] else 1-ends[i][s[i]] for i in range(2))
               for w in words]
        full = [x*y for i, x in enumerate(law)
                for y in ((q, 1-q) if s[0] == words[i][1] else (1-q, q))]
        divs.append(kl(full, ref))
        require(divs[-1] >= kl(law, marg), "hidden projection")
        laws.append(law)
    mix = [sum(z)/4 for z in zip(*laws)]
    js = sum(entropy([m, 1-m])-(entropy([a, 1-a])+entropy([b, 1-b]))/2
             for a, b in ends for m in [(a+b)/2])
    close(sum(kl(law, marg) for law in laws)/4, js+kl(mix, marg))
    require(2*max(divs) >= 2*js >= sum((a-b)**2 for a, b in ends),
            "independent settings bound")

    # Exact-law control, then add common work. The probabilities cannot
    # detect it. Both absolute actions do detect it, with coefficient one.
    def forced(q, shift):
        law = [1-q, q]
        collision = sum(x*x for x in law)
        w = [x*x/collision * p**shift for x in law]
        net = [e/x for e, x in zip(w, law)]
        close(norm(net)[1], q)
        close(norm([e.sqrt() for e in w])[1], q)
        pressure = -sum(net).ln()/ell
        mean = -sum(x*y.ln() for x, y in zip(law, net))/ell
        close(pressure, collision.ln()/ell + shift)
        close(mean, pressure+entropy(law)/ell)
        dc = [2/(1-q)+(4*q-2)/collision, -2/q+(4*q-2)/collision]
        close(q*(1-q)*(dc[1]-dc[0])**2, 4/(q*(1-q)))
        return pressure, mean

    for a0, a1 in zip(forced(q, 0), forced(q, 3)):
        close(a1-a0, D(3))
    step = D("1e-14")
    g = (4*q-2)/(ell*(q*q+(1-q)**2))
    deriv = [g, g + ((1-q)/q).ln()/ell]
    for v, plus, minus in zip(deriv, forced(q+step, 0), forced(q-step, 0)):
        require(v < 0 and abs((plus-minus)/(2*step)-v) < D('1e-24'), "field slope")
    return float(u), float(kl(P, N)), float(G)


def anchored_port():
    """Rational certificates for VA21--26. Inclusive interval operations."""
    from math import isqrt

    def point(a):
        return F(a), F(a)

    def add(a, b):
        return a[0]+b[0], a[1]+b[1]

    def neg(a):
        return -a[1], -a[0]

    def sub(a, b):
        return add(a, neg(b))

    def mul(a, b):
        p = [x*y for x in a for y in b]
        return min(p), max(p)

    def div(a, b):
        require(b[0] > 0, "positive divisor")
        return mul(a, (1/b[1], 1/b[0]))

    def sq(a):
        return mul(a, a)

    def within(a, lo, hi, name):
        require(F(lo) < a[0] <= a[1] < F(hi), name)

    unit, two, four = point(1), point(2), point(4)

    def comp(a):
        return sub(unit, a)

    scale = 10**32

    def outward(a):
        return (F(a[0]*scale // 1, scale), F(-(-a[1]*scale // 1), scale))

    def log_upper_lower(x):
        require(x >= 1, "log argument")
        y = (x-1)/(x+1)
        n = 64
        s = 2*sum(y**(2*j+1)/(2*j+1) for j in range(n))
        tail = 2*y**(2*n+1)/((2*n+1)*(1-y*y))
        return outward((s, s+tail))

    def log_iv(a):
        return log_upper_lower(a[0])[0], log_upper_lower(a[1])[1]

    root = isqrt(5*scale**2)
    p = F(root-scale, 2*scale), F(root+1-scale, 2*scale)
    ell = log_iv(div(unit, p))
    p2, p3 = sq(p), mul(sq(p), p)
    k = p2
    for _ in range(9):
        k = outward(mul(four, mul(k, comp(k))))
    base = outward(mul(four, mul(k, mul(p, sq(p3)))))
    within(base, '.12921646400972', '.12921646400973', "actual SC7 center")
    # Temperature-independent ratios of the actual compatible LB83 outcomes.
    Q = F('.129'), F('.1294')
    require(Q[0] < base[0] <= base[1] < Q[1], "center collar")
    q = add(p2, mul(p3, Q))
    h = mul(two, mul(p3, mul(Q, comp(Q))))
    dh = mul(two, mul(p3, comp(mul(two, Q))))

    def collision(v, dv):
        v2 = sq(v)
        c = comp(div(h, v2))
        dc = sub(div(mul(two, mul(h, dv)), mul(v2, v)), div(dh, v2))
        return c, div(dc, c)

    c0, d0 = collision(comp(q), neg(p3))
    c1, d1 = collision(q, p3)
    within(c0, '.845', '.847', "collision 0")
    within(c1, '.686', '.690', "collision 10")
    correction = neg(div(log_iv(outward(div(c0, c1))), ell))
    rate = div(sub(d1, d0), ell)
    within(correction, '-.45', '-.41', "work span")
    within(rate, '-2.5', '-2.2', "work slope")

    def slope(a):
        h1 = log_iv(div(comp(a), a))
        h2 = div(mul(two, comp(mul(two, a))), add(sq(a), sq(comp(a))))
        return div(sub(h1, h2), ell)

    require(slope(point('.12841926'))[0] > 0 and
            slope(point('.12841928'))[1] < 0, "critical point bracket")
    within(slope(base), '-.01230', '-.01228', "fixed gross at center")
    within((slope(point(Q[1]))[0], slope(point(Q[0]))[1]), '-.016', '-.008',
           "monotone fixed-gross slope")
    anchored = div(mul(p2, log_iv(div(comp(Q), Q))), ell)
    within(anchored, '1.51', '1.52', "early-end mean slope")

    # Exact same class mass after forgetting the port. No extra path.
    for t in (point('.13')[0], F(1, 5)):
        for y in (F(3, 5), F(5, 8)):
            # General symmetric noisy binary channel with error 1-y.
            m = ((1-t)*y, (1-t)*(1-y), t*(1-y), t*y)
            B = [m[j]+m[j+2] for j in range(2)]
            V = [m[j]**2+m[j+2]**2 for j in range(2)]
            f = [V[j]/B[j]**2 for j in range(2)]
            require(f[0] > f[1] and sum(B) == 1, "coarsening obstruction")
            require(sum(V) == (t*t+(1-t)**2)*(y*y+(1-y)**2), "joint collision")
            require(sum(u/fj for u, fj in zip(V, f)) == sum(z*z for z in B),
                    "wrong work adjustment")
    # K_C / p^c = 1 + p^2 collision(Y) at an early terminal.
    require(add(p, p3)[1] < F(855, 1000), "gross completeness obstruction")
    # KR3 at j=1 is the smallest positive boundary mass at h=6.
    m1 = div(mul(p2, comp(sq(mul(p3, p3)))), add(unit, p2))
    require(m1[0] > F(1, 4) and m1[1] < p2[0] and p[1] < F(3, 4),
            "KR6 departure enclosures")
    require(F(3, 4)**8 < F(1, 8) and sq(p2)[0] > F(1, 8),
            "nine commands versus terminal-only credit")
    require(p2[0] * log_iv(div(comp(Q), Q))[0] > 0, "anchored positive gain")
    return "rational bounds passed"


def main():
    bit_tests(5)
    with localcontext() as ctx:
        ctx.prec = 60
        ell = ((D(1) + D(5).sqrt()) / 2).ln()
        hostile(ell)
        u, div, G = positive_controls(ell)
        q = F("0.412469880568555")
        a = 1 - q
        for n in range(1, 6):
            optimum, winners, error = evaluate([q] * n, ell)
            gap = n * (1 + q) - optimum
            require(gap == (q**3 - a**5 if n == 5 else 0), "five-symbol control")
        require(winners == ((0,) * 6 + (6, 11, 11, 4),), "five-symbol profile")
        # Assign shorter slots to the four words starting RRR. Allow another
        # tie by moving that triple to any three coordinate positions.
        tape = list(product((0, 1), repeat=5))
        costs = []
        slopes = [F(0)] * 5
        price = F(0)
        for word in tape:
            mass = q**sum(word) * a**(5-sum(word))
            saved = int(all(word[:3])) - int(not any(word))
            costs.append(5 + sum(word) - saved)
            price += mass * costs[-1]
            for j, r in enumerate(word):
                slopes[j] += mass * saved / (q if r else -a)
        require(sorted(costs) == lengths(winners[0]) and price == optimum,
                "assignment does not realize the actual optimal slots")
        inside = q**2 + a**4
        outside = a**4
        require(slopes == [inside] * 3 + [outside] * 2, "wrong local slopes")
        require(inside - outside == q**2, "independent-axis split")
        require(3 * inside + 2 * outside == 3 * q**2 + 5 * a**4, "diagonal")
        for v in ([F(2, 5), F(41, 100), F(7, 16), F(11, 25)],
                  [F(1, 10000), F(1, 3), F(1, 2)],
                  [F(1, 2)] * 4):
            evaluate(v, ell)
        # A supplied count is insufficient for delayed site comparisons.
        require(sum([0, 1]) == sum([1, 0]) and (0, 1)[0] != (1, 0)[0], "count")
        print(json.dumps(dict(status="finite controls only", port=anchored_port(),
            half_work_u=u, KL5=div, redundancy_nats5=G, gap5=str(gap), inside=float(inside), outside=float(outside),
            max_dual_error5=float(error)), sort_keys=True))


if __name__ == "__main__":
    main()
