"""Exact calculation for FOUR_GFULL_RU §21."""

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
Y = S.symbols("Y")


def normalized(z, fact=1):
    return scale(z).expand().subs({j: 1, k: 1, x: X**2, y: Y, r: b * X, ell: h / X}).expand() / fact


def coeffs(z, deg, f):
    f0 = normalized(z, f).expand().coeff(t, deg).subs({u: 1})
    f1 = normalized(z, f).expand().coeff(t, deg + 1).subs({u: 1})
    return f0.expand().subs(X**2, N + h**2).expand(), f1.expand().subs(X**2, N + h**2).expand()


F, Gg = coeffs(A[0], -2, 2 * X**2)
Jj, Kk = coeffs(A[1], -1, 2 * X)

F1 = (2 * X * Gg).expand().subs(X**2, N + h**2).expand()
J1 = (2 * X * Kk).expand().subs(X**2, N + h**2).expand()


Y0 = 1 + 3 / (4 * v * v)
sub = {Y: Y0, b: h * (1 + v - N) / (v * (N - 2))}
f11 = S.factor(
    S.cancel(F1.subs(sub) / h).subs(h**2, (7 - 4 * N) * (N - 2) ** 2 / (4 * (1 - v) ** 2 * N))
)
j11 = S.factor(
    S.cancel(J1.subs(sub)).subs(h**2, (7 - 4 * N) * (N - 2) ** 2 / (4 * (1 - v) ** 2 * N))
)

w0 = S.symbols("w0", nonzero=True)
sub3 = {N: S.Rational(3, 2), b: w0 * (1 - h / w0 * (v + 1)) / (2 * v), Y: Y0}
f13 = S.factor(S.cancel(F1.subs(sub3).subs(h, X * w0) / w0).subs(w0**2, S.Rational(3, 8)))
j13 = S.factor(S.cancel(J1.subs(sub3).subs(h, X * w0)).subs(w0**2, S.Rational(3, 8)))

K = (4 * v - 3) * (16 * v**2 - 20 * v + 5)
for f, g, var in [(f11, j11, N), (f13, j13, X)]:
    R = S.resultant(S.numer(f), S.numer(g), var)
    assert S.gcd(R, K) == 1
print(S.factor(J1.subs({N: S.Rational(7, 4), h: 0, Y: Y0, b: 0})))
