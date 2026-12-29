"""Exact calculation for FOUR_GFULL_RU §22."""

import sympy as S
from sympy import Matrix, symbols

u, v, x, y, r, A, B, c, d, a, b, Z, Y, j, k, ell = symbols("u v x y r A B c d a b Z Y j k l")
m, t, lam, eta = S.symbols("m t L H")
e, f, w = map(lambda i: S.eye(3)[:, i], range(3))
g = x * e + r * f + w
h = r * e + y * f + lam * w
a = x * Z + r * Y + m
b = r * Z + y * Y + lam * m


def wedge(x, y):
    return x * y.T - y * x.T


beta = a * e + b * f + t * w

P = -Y * e + Z * f
H = -2 * u * wedge(e, g) - 2 * v * wedge(f, h)
Hi = -2 * u * g + 2 * u * x * e + 2 * v * r * f

T = beta - 2 * u * a * e - 2 * v * b * f - u * Y * g - v * Z * h + (v * y - u * x) * P
V = wedge(g, T) + wedge(beta, Hi) + a * H - 2 * u * x * wedge(P, g) + 2 * v * r * wedge(P, h)

Vz = [S.factor(q.subs({lam: 0, x: 1, Z: 3 - u, Y: v - 3})) for q in [V[0, 2], V[1, 2], V[0, 1]]]


def solve0(r0):
    eq = [ex.subs(r, r0).expand() for ex in Vz]
    mat, vec = S.linear_eq_to_matrix(eq, [y, m, t])
    det = S.factor(mat.det())
    sol = [S.factor(i / det) for i in (mat.adjugate() * vec)]
    return det, sol


Z1 = 3 - u
Y1 = v - 3


def rd(z):
    p = S.Poly(S.expand(z), u, v, domain=S.ZZ)

    def val(t):
        return (int(abs(t)) & -int(abs(t))).bit_length() - 1

    cs = [(e, val(c) - 2 * sum(e)) for e, c in p.terms()]
    if not cs:
        return 0
    mn = min(c for e, c in cs)
    expr = sum(u**a * v**b for (a, b), c in cs if c == mn)
    return S.Poly(expr, u, v, modulus=2).as_expr()


def sta(r0):
    den, sol = solve0(r0)
    y1, m1, t1 = sol
    n = S.factor(t1 - Z1)
    m0 = S.factor(n - m1)
    de = S.factor(y1 * m0 - n)
    Pn = S.factor(y1 * n)
    Kn = m0
    Ln = -r0 * n
    A0 = 3 * de - 4 * ((Pn - de) * u**2 + (Kn * y1 - de) * v**2 + 2 * Ln * r0 * u * v)
    U0 = S.Matrix(
        [
            [
                -2 * u * (2 * Kn * r0 * v + Ln * u + Ln * v * y1 + (-2 * u + 3) * de),
                u * (2 * Pn * u + 2 * Pn * v * y1 + 4 * Ln * r0 * v + (-2 * u - 1) * de),
            ],
            [
                v * (2 * Kn * u + 2 * Kn * v * y1 + 4 * Ln * r0 * u + (-2 * v - 1) * de),
                -2 * v * (2 * Pn * r0 * u + Ln * u + Ln * v * y1 + (-2 * v + 3) * de),
            ],
        ]
    )
    return [m1, n, A0 * t1 + (U0 * Matrix([Z1, Y1]))[0]]


for r0 in [1, -1]:
    den, sol = solve0(r0)
    print(den, [S.factor(z.subs(v, u)) for z in sol])
    print([rd(S.factor(S.together(term).as_numer_denom()[0])) for term in sta(r0)[::2]])
