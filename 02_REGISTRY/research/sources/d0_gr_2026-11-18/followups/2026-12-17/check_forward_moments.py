"""Recover Book 03.25 moments from positive-time absolute word frequencies.

One root, no controlled superposition, two real endpoints of the phase
family. Each 'backward' propagation in the oracle is replaced in the
observable by one of three positive durations. Only the oracle and
the comparison use direct inner products with the whole basis.
"""
from fractions import Fraction
from itertools import product

from check_history_deadline import (
    I, O, W, add, c, check, combine, inner, mul, scale, branch, H,
)
from check_forward_price import (
    d, cols, step, end, orbit, schedule, price, complement, cut, z,
)


def forward(x, n):
    for _ in range(n):
        x = step(x)
    return x


def masses():
    # mu_0 = mu_2 = 1/(2(1-c^2)) = (1/p)^3 / 8
    from check_history_deadline import P
    phi = add(I, P)
    a = scale(Fraction(1, 8), mul(mul(phi, phi), phi))
    b = add(scale(2, I), scale(-2, a))
    check(mul(a, add(I, scale(-1, mul(c, c)))) == scale(Fraction(1, 2), I), "weight")
    # A run always starts on W. No projector is inserted on skipped steps.
    rows = [(w, forward(W, i+j*d)) for j, w in enumerate((a, b, a)) for i in range(d)]
    check(add(*(w for w, _ in rows)) == scale(2*d, I), "trace convention")
    for x in cols:
        check(combine(*((mul(w, inner(y, x)), y) for w, y in rows)) == x, "resolution")
    return rows


beta = add(scale(4, mul(c, c)), scale(-1, I))
lags = [(1, beta), (2, scale(-1, beta)), (3, I)]


def words(k):
    # k transitions after the initial yes. Even ones simulate the inverse.
    for delays in product(lags, repeat=k//2):
        weight = I
        for _, factor in delays:
            weight = mul(weight, factor)
        yield weight, [j for j, _ in delays]


def read(p, q, x, k, delays, wrap):
    # In prefix frames each step is identity except the wrap, acting by M.
    y = p(x)
    for j in range(1, k+1):
        if j % 2:
            y = complement(q, step(y) if wrap else y)
        else:
            # j' d L - 1 ticks, with j' d - 1 wraps across the boundary edge.
            y = p(forward(y, delays[j//2-1]*d - int(wrap)))
        if not y:
            break
    return inner(y, y)


def monitored(rows, ops, k):
    totals = []
    table = {}
    for t, p in enumerate(ops):
        q = ops[(t+1) % len(ops)]
        terms = []
        for i, (a, x) in enumerate(rows):
            for b, delays in words(k):
                val = read(p, q, x, k, delays, t == len(ops)-1)
                if val != O:
                    table[t, i, tuple(delays)] = val
                    terms.append(mul(mul(a, b), val))
        totals.append(add(O, *terms))
    return totals, table


def oracle(ops, k):
    result = []
    for p, q in zip(ops, ops[1:]+[cut(end)]):
        def f(x):
            return p(complement(q, p(x)))
        powers = cols
        for _ in range(k):
            powers = [f(x) for x in powers]
        result.append(add(*(inner(x, y) for x, y in zip(cols, powers))))
    return result


def root_misses():
    # JL10 for an observer who can ask only the root question on each turn.
    u, total = W, O
    for k in range(4*d):
        total = add(total, inner(u, u))
        u = branch(H, step(u), 0)
    tail = mul(c, mul(c, mul(c, mul(c, c))))
    # After 4d terms the unobserved part is (c^2)^3 on one ray of each pair.
    check(total ==
          add(scale(2*d, I), scale(-d, mul(c, tail))), "survival remainder")


def dropped(rows, ops):
    # P, optional R with both answers pooled, P. Compare skipping R
    # entirely, first for the three positive lags and then after weighting.
    cost = O
    for t, p in enumerate(ops):
        q = ops[(t+1) % len(ops)]
        for a, x in rows:
            y = p(x)
            if t == len(ops)-1:
                y = step(y)
            if not y:
                continue
            for j, b in lags:
                def mass(v):
                    w = p(forward(v, j*d-int(t == len(ops)-1)))
                    return inner(w, w)
                gap = add(mass(y), scale(-1, mass(q(y))), scale(-1, mass(complement(q, y))))
                cost = add(cost, mul(mul(a, b), gap))
    return cost


def main():
    check(orbit[0] == W, "source")
    root_misses()
    rows = masses()
    probes = []
    for option in (False, True):
        ops = schedule(option)
        pol = [I]
        moments = []
        for k in range(1, 5):
            vals, table = monitored(rows, ops, k)
            check(vals == oracle(ops, k), "absolute probabilities recover each moment")
            if k == 2:
                probes.append(table)
            moments.append(add(*vals))
            # Newton recurrence for the measured polynomial coefficients
            pol.append(scale(Fraction(-1, k),
                             add(*(mul(pol[k-j], moments[j-1]) for j in range(1, k+1)))))
        integer, tr, tr2, _, _ = price(ops)
        check(dropped(rows, ops) == scale(2, add(tr, scale(-1, tr2))), "cost of reading")
        check(integer == 18, "background")
        # Independent closed form from the root plane and hidden determinant.
        from math import comb
        from check_history_deadline import P
        q = mul(P, P)
        g = c if option else O
        cubic = [I, add(scale(-1, I), scale(-1, q)), add(q, g), scale(-1, mul(q, g))]
        for n in range(5):
            coeff = add(*(scale((-1)**(n-j)*comb(integer, n-j), value)
                          for j, value in enumerate(cubic) if j <= n))
            check(coeff == pol[n], "independent feedback polynomial")
        check(moments[:2] == [tr, tr2], "independent trace and second moment")
        print("swapped", option, "first four coefficients after 1", pol[1:])
    changed = sorted(key for key in probes[0].keys() | probes[1].keys()
                     if probes[0].get(key, O) != probes[1].get(key, O))
    check(changed, "there is a separating forward test from the same root")
    print("first separating (stage, initial turns, lag multipliers)", changed[0],
          [p.get(changed[0], O) for p in probes])
    print("Exact per Spin, z =", z, "GR_closed=false")


if __name__ == "__main__":
    main()
