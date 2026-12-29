"""Exact polynomial certificate for DEPTH_RU.md. Uses standard Python only."""

from fractions import Fraction as F
from itertools import permutations, product
from math import lcm, prod

AXES = range(3)
ROWS = range(4)
SIGNS = tuple(product((1, -1), repeat=3))
ORDER = 12
GRID = range(ORDER + 1)


def det4(data):
    """Laplace expansion on first two rows, data is row-major."""
    a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p = data
    return (
        (a*f-b*e)*(k*p-l*o) - (a*g-c*e)*(j*p-l*n)
        + (a*h-d*e)*(j*o-k*n) + (b*g-c*f)*(i*p-l*m)
        - (b*h-d*f)*(i*o-k*m) + (c*h-d*g)*(i*n-j*m)
    )


def independent_det(data):
    result = 0
    for perm in permutations(ROWS):
        inversions = sum(perm[i] > perm[j] for i in ROWS for j in range(i+1, 4))
        result += (-1)**inversions * prod(data[4*i+perm[i]] for i in ROWS)
    return result


def column(eps):
    return eps + (eps[1]*eps[2],)


def moment_check():
    # Nonzero components, two central rows plus the divergence at every sign.
    c = (F(3, 5), F(5, 13), F(8, 17))
    t = (F(4, 5), F(12, 13), F(15, 17))
    assert all(c[i]**2+t[i]**2 == 1 for i in AXES)
    d = tuple(v/(2*t[i]*c[i]) for i, v in enumerate((7, -4, -3)))
    part = {
        e: tuple(d[i]*(1+e[i]*c[i]) *
                 prod(1+e[j]/c[j] for j in AXES if j != i)/8 for i in AXES)
        for e in SIGNS
    }
    for e in SIGNS:
        assert sum(e[i]*t[i]*part[e][i] for i in AXES) == 0
    for i in AXES:
        assert sum(part[e][i] for e in SIGNS) == d[i]
        for j in AXES:
            if i != j:
                assert sum(e[j]*c[j]*part[e][i] for e in SIGNS) == d[i]
    psi = 2*t[0]*c[0]*d[0]/prod(c)
    for r, target in enumerate(column(c)):
        assert sum(column(e)[r]*prod(e)*e[0]*t[0]*part[e][0]
                   for e in SIGNS) == psi*target/2
    print("three spatial components, eight branches, all four moments")


def value(c, verify=False):
    """Polynomial after clearing the product of eight denominators."""
    x = column(c)
    C = sum(i*i for i in c)
    S = 3-C
    r = [sum(e[i]*c[i] for i in AXES) for e in SIGNS]
    P = prod(3+t for t in r)
    assert P
    G = [0]*16
    for e, t in zip(SIGNS, r):
        v = column(e)
        u = 3-t
        w = (prod(1+e[i]*c[i] for i in AXES) * u *
             (4+40*u-3*u*u) * (P//(3+t)))
        for i in ROWS:
            for j in ROWS:
                G[4*i+j] += w*v[i]*v[j]
    Gx = [G[4*i+j]+x[i]*x[j] for i, j in product(ROWS, repeat=2)]
    D = det4(G)
    U = det4(Gx)-D
    if verify:
        assert D == independent_det(G)
        assert U == independent_det(Gx)-D
    result, rem = divmod(8*P*S*(1+20*S-3*S*S)*U-C*D, P**3)
    assert rem == 0
    return result


def interpolation():
    # x = c^2 = u/(1+u). The row for node x_j is the polynomial
    # (1+u)^12 L_j(u/(1+u)), scaled by a common positive integer.
    nodes = [(i*2)**2 for i in GRID]
    den = [prod(x-y for y in nodes if y != x) for x in nodes]
    scale = lcm(*den)
    rows = []
    for x, d in zip(nodes, den):
        a = [scale//d]
        for y in nodes:
            if x != y:
                a = [-y*b+(1-y)*p for b, p in zip(a+[0], [0]+a)]
        rows.append(a)
    return scale, rows


def main():
    moment_check()
    scale, rows = interpolation()
    coef = {(i, j, k): value((2*i, 2*j, 2*k))
            for i, j, k in product(GRID, repeat=3)}
    for _ in AXES:
        coef = {(j, k, r): sum(coef[i, j, k]*rows[i][r] for i in GRID)
                for j, k, r in product(GRID, repeat=3)}
    # Independent evaluations off the interpolation grid.
    for c in ((1, 3, 6), (13, 11, 0), (-1, -2, 3), (0, 1, 0)):
        total = sum(v*prod(x**(2*i)*(1-x*x)**(ORDER-i) for x, i in zip(c, e))
                    for e, v in coef.items())
        assert total == value(c, True)*scale**3
    neg = [e for e, v in coef.items() if v < 0]
    assert neg == [(10, 10, 10)]
    reserve = min(coef[8, 11, 11], coef[11, 8, 11], coef[11, 11, 8])
    assert 3*reserve > -coef[10, 10, 10]
    print("polynomial degree per square <= 12, coefficients", len(coef))
    print("zero coefficients", sum(v == 0 for v in coef.values()))
    print("sole negative", neg[0], "covered by cyclic (8,11,11) via AM-GM")


if __name__ == "__main__":
    main()
