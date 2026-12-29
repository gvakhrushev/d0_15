"""Exact calculation for FOUR_GFULL_RU §16."""

import sympy as S
from sympy import Matrix, symbols

u, v, x, y, r, A, B, c, d, a, b, Z, Y, j, k, ell = symbols("u v x y r A B c d a b Z Y j k l")
U = Matrix(
    [
        [
            -2 * u * (2 * k * r * v + ell * u * x + ell * v * y - 2 * u + 3),
            u * (2 * j * u * x + 2 * j * v * y + 4 * ell * r * v - 2 * u - 1),
        ],
        [
            v * (2 * k * u * x + 2 * k * v * y + 4 * ell * r * u - 2 * v - 1),
            -2 * v * (2 * j * r * u + ell * u * x + ell * v * y - 2 * v + 3),
        ],
    ]
)

alpha = 3 - 4 * ((j * x - 1) * u**2 + (k * y - 1) * v**2 + 2 * ell * r * u * v)

z = Matrix([Z, Y])

ee = list(alpha * Matrix([A, B]) + U * z)
cc = [A + j * c + ell * d - Z, B + ell * c + k * d - Y]

R = -Z * u * x / ((1 + 2 * u) * Y)
BB = v * Z / (1 + 2 * u)
aa = (Z - BB) * R
AA = ((1 + 2 * u) * (Z - 2 * BB) * R - Y * (u * x + v * y)) / x
cd = S.factor(aa - AA * x - BB * R)
dd = S.factor(cd * R * v / (u * x))
bb = S.factor(dd + AA * R + BB * y)
M3 = S.factor((1 + 2 * u - 2 * v) * dd - 2 * BB * y * v + Z * (u * x + v * y))

YY = S.factor(-M3.subs(y, 0) / M3.diff(y))

subs = {r: R, A: AA, B: BB, c: cd, d: dd, a: aa, b: bb}
eqs = cc + ee


def cm(e):
    return S.Matrix([[e.diff(j), e.diff(k), e.diff(ell), e.subs({j: 0, k: 0, ell: 0})]])


rows = []
for eq in eqs[:4]:
    ex = S.together(eq.subs(subs).subs(y, YY).subs({x: 1, Y: v - 3, Z: 3 - u})).as_numer_denom()[0]
    rr = [S.Poly(S.expand(et), u, v, domain=S.ZZ) for et in cm(ex)]
    gcd = rr[0]
    for rr0 in rr:
        gcd = S.gcd(gcd, rr0)
    print(S.factor(gcd.as_expr()))
    rows.append([w.exquo(gcd) for w in rr])


def det(M):
    if len(M) == 1:
        return M[0][0]
    return sum(
        (-1) ** i * w * det([r[:i] + r[i + 1 :] for r in M[1:]])
        for i, w in enumerate(M[0])
        if not w.is_zero
    )


pol = det(rows)
cf = S.factor(cd.subs(y, YY).subs({x: 1, Y: v - 3, Z: 3 - u}))
for p, m in pol.factor_list()[1]:
    deg = p.total_degree()
    if deg == 5:
        print(m, S.factor(cf / p.as_expr()))
    elif deg == 9:
        q = p.as_expr()
        print(m, S.factor(q.subs(v, u)))
        Q = S.Poly(S.together(q.subs({u: u / 4, v: v / 4})).as_numer_denom()[0], u, v, domain=S.ZZ)
        print(S.Poly(Q.primitive()[1], u, v, modulus=2).as_expr())
    else:
        print(m, p.as_expr())
