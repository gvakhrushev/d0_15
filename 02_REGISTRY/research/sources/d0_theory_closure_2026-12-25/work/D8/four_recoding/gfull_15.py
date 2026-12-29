"""Exact calculation for FOUR_GFULL_RU §15."""

import sympy as S

from sympy import Matrix, eye

x, y, r, j, k, ell, u, v, t = S.symbols("x y r j k l u v t", nonzero=True)
D = Matrix([[x, r], [r, y]])
P = Matrix([[j, ell], [ell, k]])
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
W = Matrix(
    [
        [
            4 * k * r**2 * u * v
            - k * (u * x + v * y) ** 2
            + 4 * u**2 * x
            + 2 * u * v * x
            + v**2 * y,
            -4 * ell * r**2 * u * v + ell * (u * x + v * y) ** 2 + 7 * r * u * v,
        ],
        [
            -4 * ell * r**2 * u * v + ell * (u * x + v * y) ** 2 + 7 * r * u * v,
            4 * j * r**2 * u * v
            - j * (u * x + v * y) ** 2
            + u**2 * x
            + 2 * u * v * y
            + 4 * v**2 * y,
        ],
    ]
)
alpha = 3 - 4 * ((j * x - 1) * u**2 + (k * y - 1) * v**2 + 2 * ell * r * u * v)
B = alpha * eye(2) + U
M = B.T * P.adjugate() * B + P.det() * (alpha * W - U.T * D * U)
A = M * Matrix([3 - u, v - 3])


def scale(m):
    return m.subs({x: x / t**2, j: j * t**2, r: r / t, ell: ell * t})


b, h, X, N, p = S.symbols("b h X N p", nonzero=True)


def normalized(z, fact=1):
    return (
        scale(z).expand().subs({j: 1, k: 1, x: X**2, y: X**2, r: b * X, ell: h / X}).expand() / fact
    )


def coeffs(z, deg, f):
    f0 = normalized(z, f).expand().coeff(t, deg).subs({u: 1})
    f1 = normalized(z, f).expand().coeff(t, deg + 1).subs({u: 1})
    return f0.expand().subs(X**2, N + h**2).expand(), f1.expand().subs(X**2, N + h**2).expand()


F, Gg = coeffs(A[0], -2, 2 * X**2)
Jj, Kk = coeffs(A[1], -1, 2 * X)

F1 = (2 * X * Gg).expand().subs(X**2, N + h**2).expand()
J1 = (2 * X * Kk).expand().subs(X**2, N + h**2).expand()
w = S.factor(F.diff(v) * J1 - Jj.diff(v) * F1)


def check(z):
    assert S.cancel(z) == 0


for i in range(2):
    assert not S.denom(S.cancel(t ** (2 - i) * normalized(A[i]))).has(t)
check(F - (4 * N**2 - 7 * N + 4 * (2 * b * v + h * (v + 1)) ** 2))
check(Jj + h * F - 2 * (2 * N - 3) * ((N - 2) * b * v + h * (N - 1 - v)))
check(
    normalized(B.det()).expand().coeff(t, -2).subs(u, 1) + 2 * v * X**2 * (2 * X**2 - 2 * h**2 - 3)
)
check(F1.subs({N: 1, b: -h, v: 1 - p}) - h * (9 * p + 2) * (4 * h**2 * p**2 - 3))
check(F.diff(v).subs({N: 1, b: -h, v: 1 - p}) + 8 * h**2 * p)
sub0 = {N: 0, b: -h * (v + 1) / (2 * v)}
check(J1.subs(sub0) - 3 * (8 * h**2 * v**2 - 8 * h**2 * v - 8 * v**2 + 3 * v - 19))
check(Jj.diff(v).subs(sub0) + 6 * h / v)
sub3 = {N: S.Rational(3, 2)}
res = S.resultant(w.subs(sub3), F.subs(sub3), b)
num = S.together(
    res.expand().subs({h**2: 3 / (4 * p**2) - S.Rational(1, 2), v: 1 - p})
).as_numer_denom()[0]
check(S.gcd(num, (4 * p - 3) * (16 * p**2 - 20 * p + 5)) - 1)
print("pair curve excluded")
