"""KF. Exact first returns at the Spin root, and positive stability tests."""
from fractions import Fraction

import check_cylinder_clock as f
from check_clock_gain import clock_rows
from check_single_sign_integer import sign
from check_single_sign_clock_gauge import add, mul, need, neg, one, p, total, zero


def q(n, d=1):
    return (Fraction(n, d), 0, 0, 0)


def steps():
    _, lengths, stages = clock_rows()
    from check_clock_ratio import paths
    start = [stages.index(i) for i in range(9)]+[len(stages)]
    table = paths(start)
    tick = f.plain([{} for _ in lengths], len(stages))
    for j, column in enumerate(lengths):
        for i, k in column.items():
            z = f.ap(k)
            tick.cols[j][i] = z if table[i, j][1] == 1 else neg(z)
    need(f.join(tick.adj(), tick) == f.eye(len(stages)), "entire tick")
    return tick, lengths


def root_returns(tick, periods):
    dim = len(tick.src)
    live = f.plain([{j: one} for j in range(4)], dim)
    sums = zero
    result = {}
    for age in range(1, periods+1):
        live = f.join(tick, live)
        K = f.plain([{i: col.pop(i) for i in range(4) if i in col}
                     for col in live.cols], 4)
        gram = f.join(K.adj(), K)
        s = gram.cols[0].get(0, zero)
        need(gram == f.plain([{i: s} if s != zero else {} for i in range(4)], 4),
             "every initial Spin column")
        sums = add(sums, s)
        if s != zero:
            result[age] = s
    tail = f.join(live.adj(), live)
    rem = add(one, neg(sums))
    need(tail == f.plain([{i: rem} if rem != zero else {} for i in range(4)], 4),
         "unreturned part")
    return result


def pos(x):
    # ev + sqrt(p) odd, both parts in Q(p)
    ev, odd = (x[0], 0, x[2], 0), (x[1], 0, x[3], 0)
    l, r = sign(ev), sign(odd)
    if l*r >= 0:
        return l+r > 0
    return l*sign(add(mul(ev, ev), neg(mul(p, mul(odd, odd))))) > 0


def fixture():
    t, lengths = steps()
    need(len(lengths) == 132, "all stages")
    # Entropy in units log(phi), counting all ordered pairs with multiplicity.
    h = total(mul(q(k), f.ap(2*k)) for col in lengths for k in col.values())
    need(h == mul(q(160), add(q(2), neg(p))), "full entropy")
    K = root_returns(t, 13)
    bounds = {9: 563, 11: 273, 13: 207}
    need(K.keys() == bounds.keys(), "first arrivals")
    for n, lo in bounds.items():
        need(pos(add(K[n], neg(q(lo**2, 10**6)))) and
             pos(add(q((lo+1)**2, 10**6), neg(K[n]))), "rational enclosure")
    need(sum(bounds.values()) == 1043, "strict finite separation")
    # A stable positive lift would require attenuation across the three ages.
    need(sum(Fraction(lo, 1000)*Fraction(1000, 1003)**n
             for n, lo in bounds.items()) > 1, "return lower bound on radius")
    print("132D first-hit amplitudes in (563,564), (273,274), (207,208) / 1000")


def controls():
    # Unitary signed G is obtained in the odd sector of a nonnegative
    # regular lift. Its even sector has row sum a+p > 1. Only rescaling
    # that sector preserves G while reducing the total spectral radius.
    a = f.ap(1)
    lam = add(a, p)
    need(pos(add(lam, neg(one))), "even expansion")
    need(pos(add(a, neg(p))), "second even eigenvalue")
    need(add(mul(a, a), mul(p, p)) == one, "odd isometry")
    # Match F and the entire first nonzero return on the generated cut,
    # preserving root recurrence even though later probabilities differ.
    b, u = Fraction(3, 5), Fraction(4, 5)
    v = (1-b)/u
    need(b+u*v == 1 and b*b+u*u == 1, "fixed point and G9")
    need(b*b+(v*u)**2 < 1 and b*v > 0, "late mass and cross term")
    # A recurrent positive contraction. Verify the leakage gap directly.
    w = [b, u]
    X = [[x*y for x in w] for y in w]
    need(all(sum(x*y for x, y in zip(row, w)) == y for row, y in zip(X, w)),
         "positive recurrent contraction")
    s = X[0][0]
    need(X[1][0]**2 == s*(1-s), "projection leakage")
    need(1-s*s-X[1][0]**2 == 1-s, "projection loss")
    print("separate-sector normalization, spectral-only and contractive controls")


if __name__ == "__main__":
    fixture()
    controls()
