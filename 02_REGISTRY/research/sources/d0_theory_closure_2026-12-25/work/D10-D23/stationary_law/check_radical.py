"""Strict interior sign from DEPTH and the radical case of (19)-(21)."""

from itertools import product

import sympy as sp

from check_depth import AXES, GRID, interpolation, value


def strict_reserve():
    # Remove the common interpolation denominator before reporting coefficients.
    scale, rows = interpolation()
    coef = {(i, j, k): value((2*i, 2*j, 2*k))
            for i, j, k in product(GRID, repeat=3)}
    for _ in AXES:
        coef = {(j, k, r): sum(coef[i, j, k]*rows[i][r] for i in GRID)
                for j, k, r in product(GRID, repeat=3)}
    assert all(v % scale**3 == 0 for v in coef.values())
    coef = {k: v // scale**3 for k, v in coef.items()}
    assert [k for k, v in coef.items() if v < 0] == [(10, 10, 10)]
    m = min(coef[8, 11, 11], coef[11, 8, 11], coef[11, 11, 8])
    reserve = 3*m+coef[10, 10, 10]
    assert reserve > 0
    print("strict reserve", reserve)


def equations():
    # Order i,l,r. Q is the spatial block of X_3, with Qz = z cross a.
    a, b, c, l, m, r, u, v, w = sp.symbols("a b c l m r u v w")
    Q = sp.Matrix([[0, c, -b], [-c, 0, a], [b, -a, 0]])
    B = sp.Matrix([[0, 0, 0], [0, l, m], [0, m, r]])
    assert Q*sp.Matrix([u, v, w]) == sp.Matrix([u, v, w]).cross(sp.Matrix([a, b, c]))
    assert sp.expand(sp.trace(sp.diag(u, v, w)*Q*B)) == a*m*v - a*m*w
    # The two columns of B impose independent constraints on a common error.
    assert (Q*B)[:, 1:].subs(m, 0) == sp.Matrix([[l*c, -r*b], [0, r*a], [-l*a, 0]])
    print("passive row and both transverse columns")


def signs():
    b, c = sp.symbols("b c", positive=True)  # c_l, c_i
    masks = list(product((1, -1), repeat=2))
    amp = {(e, n): (1 + e*b + n*c + e*n*c/b)/2 for e, n in masks}
    moments = [sum(amp[e, n]*(1, e, n, e*n)[j] for e, n in masks)
               for j in range(4)]
    assert [sp.expand(z) for z in moments] == [2, 2*b, 2*c, 2*c/b]
    x, y = b*b, c*c
    growth = (2-x-y)*sum(z*z for z in amp.values())-4*(x*(1-x)+y*(1-y))
    assert sp.cancel(growth - (2-x-y)*(x+y)*(1-x)/x - 2*(x-y)**2) == 0
    print("four moments and strict growth")


if __name__ == "__main__":
    strict_reserve()
    equations()
    signs()
