"""Exact Golden pairs before LB207. No postselection; all four raw outputs survive.

Import the six-socket arithmetic fixture. Integrate untouched groups by
separate affinity. This is not a compiler for the full field experiment.
"""
from fractions import Fraction as F
from itertools import product
from math import prod

from check_blind_balance import (K, P, ZERO, axes, baseline, gamma, law, move,
                                 ratios, rho, section)


def check(ok, msg):
    if not ok:
        raise ArithmeticError(msg)


ONE = K(1)
W = 2*P**3
CHECK_PARITY = (ONE-W, W)
ETA = W/(ONE-W)   # square of the one-slot attenuation
M = 3
ROWS = list(product((0, 1), repeat=M))
EMPTY = (0,)*M
STEP = F(1, 64)


def physical_pair():
    # Each entry of G = ((a,-p),(p,a)) as (sign, exponent of a=sqrt(p)).
    g = (((1, 1), (-1, 2)), ((1, 2), (1, 1)))
    mass = {}
    for i, j in product((0, 1), repeat=2):
        kernel = [ZERO, ZERO]
        for x, y in product((0, 1), repeat=2):
            factors = (g[x][i], g[y][i], g[x][j], g[y][j])
            n = sum(e for _, e in factors)
            check(n % 2 == 0, "even power")
            kernel[x ^ y] += prod(s for s, _ in factors)*P**(n//2)
        mass[i, j] = tuple(kernel)
        check(mass[i, j] == (CHECK_PARITY if i == j else (W, -W)),
              "literal G tensor G, equal-index inputs")
        check(sum(kernel) == K(int(i == j)), "full pair Gram")
    check(W.sign() > 0 and (ONE-ETA).sign() > 0, "strictly attenuated")
    return mass


def kernels(pair):
    # X[s,z] is the signed overlap for mask s versus the blank, at parity z.
    x = {(s, z): prod((pair[0, j][b] for j, b in zip(s, z)), start=ONE)
         for s in ROWS for z in ROWS}
    weights = {z: x[EMPTY, z] for z in ROWS}
    check(sum(weights.values()) == ONE and all(w.sign() > 0 for w in weights.values()),
          "no missing parity")
    norms = {s: ETA**sum(s) for s in ROWS}
    dual = {(s, z): x[s, z]/(weights[z]*norms[s]) for s in ROWS for z in ROWS}
    for s, t in product(ROWS, repeat=2):
        check(sum(x[s, z]*dual[t, z] for z in ROWS) == K(int(s == t)),
              "exact biased inverse on every mask")
    return x, weights, norms, dual


def row(v, group, z, cubic):
    # E[W-z_i]=0 independently. The optional centred third-order term
    # exercises a genuinely attenuated high-degree contrast on the same law.
    out = v
    for i, axis in enumerate(axes(group, len(v[group]))):
        offset = W-z[i]
        if cubic and i == 0:
            offset += prod((W-j for j in z), start=ONE)/2
        out = move(out, group, axis, STEP*offset)
    return out[group]


def replace(v, group, value):
    return v[:group]+(value,)+v[group+1:]


def audit(v, on_shell, cubic, data):
    kernel, w, norm, dual = data
    tables = [{z: row(v, g, z, cubic) for z in ROWS} for g in range(6)]
    for g, table in enumerate(tables):
        for i, value in enumerate(v[g]):
            check(sum(w[z]*r[i] for z, r in table.items()) == K(value), "weighted centre")
        for r in table.values():
            if g >= 4:
                check(sum(r) == ONE and all(x.sign() > 0 for x in r), "interior simplex")
            else:
                check(all((ONE-x.absolute()).sign() > 0 for x in r), "interior sign")
    # |C_i|<=2, every |y_i|<1/4: bounds cover all joint inputs.
    check(all((K(F(1, 4))-x.absolute()).sign() > 0
              for r in tables[3].values() for x in r), "multiplier range")
    radius = 3*gamma/2+max(ratios)/2+rho
    check(0 < baseline-radius and baseline+radius < F(499, 1000), "both outcomes")
    centre = K(law(v))
    singles = []
    for g, table in enumerate(tables):
        q = {z: K.of(law(replace(v, g, table[z]))) for z in ROWS}
        a = {s: sum(kernel[s, z]*q[z] for z in ROWS) for s in ROWS}
        check(a[EMPTY] == centre, "one group mean")
        for s in ROWS:
            other = sum(kernel[s, z]*(ONE-q[z]) for z in ROWS)
            check(a[s]+other == K(int(s == EMPTY)), "both b sectors")
        for z in ROWS:
            check(sum(a[s]*dual[s, z] for s in ROWS) == q[z], "recover every row")
        variance = sum(w[z]*(q[z]-centre)**2 for z in ROWS)
        energy = sum(a[s]**2/norm[s] for s in ROWS if s != EMPTY)
        check(variance == energy, "Parseval including attenuation")
        check((energy == ZERO) == on_shell, ("row detects displacement", g))
        if not on_shell:
            check((energy-sum(a[s]**2 for s in ROWS if s != EMPTY)).sign() > 0,
                  "unweighted recovery would fail")
        for i, axis in enumerate(axes(g, len(v[g]))):
            slope = K(law(move(v, g, axis, STEP))-law(v))/STEP
            single = tuple(int(j == i) for j in range(M))
            check(a[single] == W*STEP*slope, "recover every physical partial")
            if i == 0:
                target = W**3*STEP*slope/2 if cubic else ZERO
                check(a[(1, 1, 1)] == target, "third-order overlap")
                if cubic and not on_shell:
                    check(target != ZERO, "nontrivial high-degree contrast")

        singles.extend(a[s] for s in ROWS if s != EMPTY)
    # One selector routed to i or j using a fresh chi. Tracing chi removes
    # cross-terms in the probability and preserves BOTH overlaps at input.
    check(P+P**2 == ONE and P.sign() > 0 and (P**2).sign() > 0, "selector")
    for left, right in zip(singles, singles[1:]):
        blank_pair = P*left + P**2*right
        check((blank_pair == ZERO) or not on_shell, "return on the connected family")
        check(P*centre+P**2*centre == centre, "unchanged paid input")
    # For two causes sharing a selector all probabilities and overlaps
    # can be tested directly without a model of the remainder of the graph.
    for j in range(1, len(ROWS)-1):
        s, t = ROWS[j], ROWS[j+1]
        key = tuple(a ^ b for a, b in zip(s, t))
        gram = {}
        for b in (0, 1):
            likelihood = {z: (q[z] if b else ONE-q[z]) for z in ROWS}
            base = sum(w[z]*likelihood[z] for z in ROWS)
            cross = sum(kernel[key,z]*likelihood[z] for z in ROWS)
            gram[b] = (P*base+P**2*cross, P*cross+P**2*base)
        check(tuple(x+y for x,y in zip(gram[0],gram[1])) == (P,P**2),
              "connected across both public sectors")
    # A joint change of both address sockets keeps parity marginals but
    # violates blank preservation even when every first row vanishes.
    single = (1, 0, 0)
    mixed = [ZERO, ZERO]
    for z, t in product(ROWS, repeat=2):
        q = law(v[:4]+(tables[4][z], tables[5][t]))
        mass = kernel[single, z]*kernel[single, t]
        mixed[0] += mass*(ONE-q)
        mixed[1] += mass*q
    expected = 2*rho*(W*STEP)**2
    check(mixed == [-expected, expected] and expected.sign() > 0, "joint pi,tau obstruction")
    print("six groups, stationary =", on_shell, "cubic =", cubic,
          "all masks and both b sectors; joint pi,tau nonzero")


if __name__ == "__main__":
    data = kernels(physical_pair())
    stationary = section(F(1, 4))
    # All six first rows are live here, including both sampler tangents.
    off = ((F(1, 5),), (F(1, 6), F(1, 12)), (F(1, 7),),
           (F(1, 19), F(1, 17), F(-1, 15)),
           (F(5, 12), F(1, 3), F(1, 4)), (F(1, 4), F(5, 12), F(1, 3)))
    for cubic in (False, True):
        audit(stationary, True, cubic, data)
        audit(off, False, cubic, data)
    print("G tensor G: all raw outcomes, biased reconstruction and exact Parseval; GR_closed=false")
