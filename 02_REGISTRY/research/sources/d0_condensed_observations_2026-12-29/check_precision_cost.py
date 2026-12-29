#!/usr/bin/env python3
"""Exact controls for PRECISION_COST_RU.md. All comparisons in Q[p]."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import factorial

from check_observations import Golden as G, ZERO, ONE, R as P, PHI, tape as code, check as require


def total(xs):
    return sum(xs, ZERO)


def square(x):
    return x * x


def absolute(x):
    return max(x, -x)


@lru_cache(maxsize=None)
def scale(n):
    if n == 0:
        return ONE
    if n < 0:
        return PHI * scale(n+1)
    return P * scale(n-1)


def length(w):
    return len(w) + w.count("B")


def prefix(w, h):
    bits = code(w)[:h]
    out = []
    while bits:
        if bits[0] == "0":
            out.append("A")
            bits = bits[1:]
        else:
            require(len(bits) == 1 or bits[1] == "0", "invalid tape")
            out.append("B")
            bits = bits[2:]
    return "".join(out)


@lru_cache(maxsize=None)
def words(h):
    if h <= 0:
        return frozenset({""})
    return frozenset(a+v for a, price in (("A", 1), ("B", 2))
                     for v in words(h-price))


def cost_cuts(limit=12):
    require(P + square(P) == ONE == P*PHI, "clock")
    fib = [0, 1]
    for _ in range(limit+1):
        fib.append(sum(fib[-2:]))
    # Stop at this node, use only one branch, or offer both branches.
    capacity = [1, 1]
    for _ in range(limit):
        capacity.append(max(1, capacity[-1], capacity[-2], sum(capacity[-2:])))
    mean, cases = [], 0
    for H in range(limit+1):
        leaves = words(H)
        require(len(leaves) == fib[H+2], (H, "distinct profiles"))
        require(total(scale(length(v)) for v in leaves) == ONE, (H, "Kraft"))
        require(sum(length(v) == H+1 for v in leaves) == fib[H], "crossings")
        require(max(map(length, leaves)) == (H+1 if H else 0), (H, "maximum"))
        if H:
            require(capacity[H] < len(leaves) == capacity[H+1], "minimax")
        mean.append(total(G(length(v))*scale(length(v)) for v in leaves))
        require(mean[H] == G(H)+G(fib[H])*scale(H+1), (H, "mean"))
        if H:
            require(mean[H]-mean[H-1] == ONE-G((-1)**H)*scale(2*H), "one step")
        for h in range(H+1):
            ledger, groups = ZERO, defaultdict(set)
            for k in leaves:
                i = prefix(k, h)
                require(k.startswith(i), "old answers")
                suffix = k[len(i):]
                groups[i].add(suffix)
                L, R, I = length(suffix), length(k), length(k)
                step = L + R - I
                require(step == length(k) - length(i), "joint receipt")
                require(step == 2*R-length(i)-I, "symmetric cost")
                require(scale(length(i))*scale(step) == scale(length(k)), "law")
                ledger = ledger + G(step)*scale(length(k))
                cases += 1
            require(groups.keys() == words(h), "no missing old answer")
            require(ledger == mean[H]-mean[h], "total price")
            for i, tails in groups.items():
                d = max(0, H-length(i))
                require(tails == words(d), ("conditional cut", h, H, i))
                avg = total(G(length(v))*scale(length(v)) for v in tails)
                require(avg == mean[d], (d, "conditional mean"))
    print(f"h=0..{limit} | {cases} nested deliveries | minimax, mean, joins, carry")


def sensor_gaps(n=10):
    # Independently enumerate every length-n string allowed by the bit grammar.
    bits = ["".join(w) for w in product("01", repeat=n) if "11" not in "".join(w)]
    require(set(bits) == {code(w)[:n] for w in words(n)}, "grammar")
    for linear in (False, True):
        den = factorial(n) if linear else 1
        a = [G(8*den//(k+1) if linear else 1)*scale(k) for k in range(n)]
        def channel(w, c):
            return total(a[j] for j in range(c, n, 2) if w[j] == "1")
        points = [(channel(w, 0), channel(w, 1)) for w in bits]
        smallest = [None]*n
        for i, j in combinations(range(len(bits)), 2):
            k = next(t for t in range(n) if bits[i][t] != bits[j][t])
            dist = max(absolute(x-y) for x, y in zip(points[i], points[j]))
            if smallest[k] is None or dist < smallest[k]:
                smallest[k] = dist
        for k in range(n):
            gap = a[k] - total(a[k+2::2])
            require(smallest[k] == gap, (linear, k, "exact finite extremum"))
            # The remaining same-parity tail is at most u_k*p^(j-1).
            j = k+2*len(a[k::2])
            lower = gap - a[k]*scale(j-1-k)
            require(lower >= (ONE-P)*a[k], "infinite lower bound")
            if not linear:
                require(lower == (ONE-P)*a[k], "constant row")
    print(f"gap | {len(bits)} words | {len(bits)*(len(bits)-1)//2} pairs per instrument")


def sensor_depths():
    # Bound both infinite gaps from outside. The printed threshold is certified.
    n = 46
    den = factorial(n)
    for linear in (False, True):
        def coefficient(k):
            return G(8*den//(k+1) if linear else den)
        a = [coefficient(k)*scale(k) for k in range(n)]
        out = []
        for power in (1, 2, 3, 4, 6):
            h = 0
            for k in range(n):
                j = k+2*len(a[k::2])
                upper = a[k] - total(a[k+2::2])
                lower = upper - coefficient(k)*scale(j-1)
                if G(10**power)*lower > G(2*den):
                    h += 1
                else:
                    require(G(10**power)*upper <= G(2*den), "indeterminate threshold")
                    break
            require(h < n, "depth outside test")
            out.append(h)
        print(("linear" if linear else "clip") + f" | noise=10^(-1,-2,-3,-4,-6) | h={out}")



def parity_control():
    # First calculate the four independently wired rows, then compare to (6).
    mu_pair = [P, square(P)]
    tests = 0
    for f1, f2 in product([scale(k) for k in range(-2, 4)], repeat=2):
        for prior in ([ONE, ONE], mu_pair, [G(3), G(8)]):
            rows = [total(w * (f if a else ONE) * (f if b else ONE)
                          for w, f in zip(prior, [f1, f2]))
                    for a, b in product((0, 1), repeat=2)]
            gap = rows[0] - rows[1] - rows[2] + rows[3]
            require(gap == prior[0]*square(ONE-f1)+prior[1]*square(ONE-f2), "square")
            require((gap == ZERO) == (f1 == ONE == f2), "positive support")
            tests += 1
    # Fair input. Ordinary cap is tight, and the single-read check misses it.
    fA, fB = [G(2)*x for x in mu_pair]
    require(fA+fB == G(2), "one read")
    excess = square(G(2)*P-ONE)
    twice = square(fA)+square(fB)
    require(twice == G(2)*(ONE+excess) > G(2), "two reads")
    # At read two, discount each f by 1/(1+excess). Clear that denominator.
    wrong_repeat = (G(2)-G(2)*(fA+fB))*(ONE+excess) + twice
    require(wrong_repeat == ZERO and fA != ONE, "nonrepeatable collision")
    require(ONE+excess < G(2), "second credit is still positive")
    require(G(2)*square(P) < ONE, "claiming c=I on B exceeds the cap")
    require(P > square(P) and P+square(P) == ONE, "unoriented pair")

    # Sparse extra work for the pure full-address test. At h=12
    # a large legal integer surcharge can be checked without real powers.
    h = 12
    n = next(j for j in range(1000) if G(j)*scale(h) >= ONE)
    f, a = scale(n), scale(h)
    num, denom = a*square(ONE-f), G(4)*(ONE-a)+a*square(ONE+f)
    require(G(1000)*num < denom and G(n)*a >= ONE, "small test, large work")
    print(f"parity | {tests} comparisons | fair and changing-credit controls "
          f"| rare charge {n} at h={h}")


def prospective_control():
    # One old paid STOP with probability p, otherwise issue W_2.
    leaves = sorted(words(2))
    before = [P] + [square(P)*scale(length(x)) for x in leaves]
    require(total(before) == ONE, "all preparations")
    same, count = [], 0
    for adjustments in product(range(-2, 3), repeat=len(leaves)):
        e = (0,) + adjustments
        signs = [G((x > 0)-(x < 0)) for x in e]
        f = [scale(x) for x in e]
        weights = [u*r for u, r in zip(before, f)]
        Z = total(weights)
        require(Z > ZERO, "positive normalizer")
        num = total((Z*u-v)*s for u, v, s in zip(before, weights, signs))
        U = total(u*absolute(r-ONE) for u, r in zip(before, f))
        bias = total(u*s for u, s in zip(before, signs))
        require(num == U+bias*(Z-ONE), "signed identity")
        require(num >= (ONE-absolute(bias))*U >= before[0]*U, "stopped comparison")
        two_tv_Z = total(absolute(Z*u-v) for u, v in zip(before, weights))
        require(two_tv_Z <= G(2)*U, "variation")
        if num < before[0]*Z:
            require(U*(before[0]*Z-num) <= num, "stable recovery")
            for t in (1, 2):
                tail = total(u for u, charge in zip(before, e) if abs(charge) >= t)
                require(tail*(before[0]*Z-num)*(ONE-scale(t)) <= num, "price tail")
        if all(x >= 0 for x in e):
            require(Z <= ONE and ((Z == ONE) == (max(e) == 0)), "early flag")
        if num == ZERO:
            same.append(e)
        count += 1
    require(same == [(0, 0, 0, 0)], "unique zero")
    # The first delivery swaps A,B. Scalar total passes even with wrong odds.
    require(P*scale(1) + square(P)*scale(-1) == ONE, "swapped total")
    require((P-square(P)) - (square(P)-P) > ZERO, "sign sees a swap")
    # Equal charge on all histories cancels in every normalized conditional.
    shifted = [P*u for u in before]
    require(total(shifted) != total(before) and
            all(v*total(before) == u*total(shifted) for u, v in zip(before, shifted)),
            "normalization")
    print(f"continuation | {count} signed price tables | equality only at zero "
          "| orientation and missing-stop controls")


def adaptive_control(limit=6):
    # Every possible cut of a small binary tree with costs A=1, B=2.
    @lru_cache(maxsize=None)
    def subtrees(d):
        if d <= 0:
            return (("",),)
        out = [("",)]
        for left, right in product(subtrees(d-1), subtrees(d-2)):
            out.append(tuple("A"+w for w in left) + tuple("B"+w for w in right))
        return tuple(out)
    checked = 0
    for leaves in subtrees(limit):
        require(total(scale(length(v)) for v in leaves) == ONE, "adaptive cut")
        checked += 1
    print(f"adaptive | {checked} stopping rules on W_{limit} | conserved total")


def calibration():
    # Two lines paid in full. Standard code lengths are one and two.
    nu = (P, square(P))
    rare = scale(3)
    swap = (square(P), P)
    def avg(m, x):
        return total(a*b for a, b in zip(m, x))
    address = (G(1), G(2))
    actual = (G(2), G(1))
    entropy = avg(swap, actual)
    d = avg(swap, address)-entropy
    require(d == rare, "one-step relative entropy")
    # At cumulative two-line C=2L the Bellman normalizer has log_phi=-2d.
    log_z = -G(2)*d
    s = tuple(x-log_z for x in actual)
    credit = tuple(G(2)*l-x for l, x in zip(address, s))
    require(avg(swap, credit) == entropy and credit[0] < ZERO and credit[1] > actual[1],
            "mean gain does not imply a pointwise cap")
    require(log_z < ZERO and avg(swap, actual) < avg(swap, address), "scale matters")
    require(G(2)*entropy-avg(swap, address) == G(3)*square(P), "original single-line control")
    # Z=1, C=(2,4), I=(0,3). For the first law only relative quality fails.
    mu = (ONE-rare, rare)
    require(total(mu) == ONE and total(swap) == ONE, "normalization")
    require(avg(mu, actual) > avg(mu, address), "quality test fails")
    require(avg(mu, (ZERO, G(3))) == G(3)*rare, "bounded by entropy of rare name alone")
    require(avg(swap, (ZERO, G(3))) > entropy, "mean credit matters")
    # Exchange both address lengths; calibration fails the absolute charge bound.
    wrong_cost = tuple(G(2)*x for x in actual)
    require(avg(swap, wrong_cost) - G(2)*avg(swap, address) == -G(2)*rare,
            "charge test fails by exactly twice the address gap")
    require(avg(nu, address) == ONE+square(P), "calibrated gain")
    # Repeated surprisal substitution gives an involution, even for a
    # non-normalized reference w (a deadline with a missing tail).
    for n in range(1, 10):
        w = [scale(j+2) for j in range(n+1)]
        a = [G(F(1, n+1)) for _ in w]
        def divide(x, y):
            norm = y.a*y.a-y.a*y.b-y.b*y.b
            require(norm != 0, "denominator")
            return x*G(F(y.a-y.b, norm), F(-y.b, norm))
        def transform(x):
            v = [divide(square(weight), b) for weight, b in zip(w, x)]
            z = total(v)
            return [divide(t, z) for t in v], z
        first, _ = transform(a)
        fixed = [divide(t, total(w)) for t in w]
        require(first != a and transform(first)[0] == a, "two-cycle")
        require(transform(fixed) == (fixed, square(total(w))), "fixed deadline")
    print("calibration | mean credit, absolute scale, old CAR pair and deadline cycles")


def paired_receipt(limit=5):
    # A row records old name, announcement, probability, warm length, and
    # net price. Compare two independent runs directly, then by (94).
    def experiment(rows):
        require(total(m for _, _, m, _, _ in rows) == ONE, "one warm input")
        q = defaultdict(lambda: ZERO)
        lengths = {}
        for _, k, m, L, _ in rows:
            q[k] += m
            lengths[k] = L
        score = total(m1*m2*scale(-max(L, S))
                      for _, k1, m1, L, S in rows for _, k2, m2, _, _ in rows if k1 == k2)
        unused = ONE-total(scale(L) for L in lengths.values())
        defect = total(square(q[k]-scale(L))*scale(-L) for k, L in lengths.items())
        charge = total(m*q[k]*scale(-L)*(scale(-max(0, S-L))-ONE)
                       for _, k, m, L, S in rows)
        require(min(unused, defect, charge) >= ZERO, "three positive losses")
        require(score-ONE == unused+defect+charge, "exact independent-pair test")
        return score

    checked = 0
    for h in range(limit+1):
        for H in range(h, limit+1):
            for a in range(h, H+2):
                old_rows = set()
                whole = defaultdict(list)
                for s in words(max(a, H)):
                    x, k, i = prefix(s, a), prefix(s, H), prefix(s, h)
                    old_rows.add((x, k))
                    L = length(k)-length(i)
                    c = length(x)-length(prefix(k, min(a, H)))
                    S = L+length(k)+c-length(x)
                    whole[i].append((x, k, scale(length(s)-length(i)), L, S))
                scores = [experiment(rows) for rows in whole.values()]
                require(min(scores) >= ONE and (max(scores) == ONE) == (a >= H), "old debt")
                covered = total(scale(length(x)) for x, _ in old_rows)
                require((covered == ONE) == (a >= H), "one image per old name")
                checked += len(scores)
    # A legitimate old obligation with the same prices but fair preparations.
    fair = [("A", "A", G(F(1, 2)), 1, 1), ("B", "B", G(F(1, 2)), 2, 2)]
    require(experiment(fair) == G(F(1, 4))*scale(-3) > ONE, "M1 alone fails the test")
    # Exchange old and new addresses: the uncapped version misses an error.
    reversed_old = [("B", "A", P, 1, 0), ("A", "B", square(P), 2, 3)]
    signed = total(square(m)*scale(-S) for _, _, m, _, S in reversed_old)
    require(signed == ONE < experiment(reversed_old), "a discount hides an overcharge")
    # Old code W3. In the residual code AAA uses A, all other x use Bx.
    residual = {"AAA": "A", **{x: "B"+x for x in words(3) if x != "AAA"}}
    require(total(scale(length(c)) for c in residual.values()) <= ONE, "legitimate suffixes")
    missing = [("AAA", k, scale(length(k)), length(k), 2*length(k)+1-3) for k in ("A", "B")]
    require(experiment(missing) == ONE and G(2)*scale(3) < ONE, "untested old inputs")
    broadcast = [(k, k, scale(length(k)), length(k), 0) for k in ("A", "B")]
    require(experiment(broadcast) == ONE, "two receivers may share one charge")
    # Two fair preparations forced to be opposites have no equalities.
    joint = {("A", "B"): G(F(1, 2)), ("B", "A"): G(F(1, 2))}
    require(total(m*scale(-length(x)) for (x, y), m in joint.items() if x == y) == ZERO,
            "dependent comparison cannot certify calibration")
    print("paired receipts |", checked, "warm inputs, old coverage and signed controls")


if __name__ == "__main__":
    paired_receipt()
    cost_cuts()
    sensor_gaps()
    sensor_depths()
    parity_control()
    prospective_control()
    adaptive_control()
    calibration()
