"""Exact calculation for FOUR_GFULL_RU §31."""

import sympy as S


r, p, q, x, y, c = S.symbols("r p q x y c", real=True)
D = S.Matrix([[-1, r], [r, -1]])
d = S.Matrix([-1, -1])
M = d * d.T - 2 * D.multiply_elementwise(D)
n = S.Matrix([x, y])
P = S.Matrix([p, q])
u = S.Matrix([-p * (M * n)[0], q * (M * n)[1]])
Z = S.diag(*n) * u
W = d.dot(n) * D - 2 * D * S.diag(*n) * D
F = S.expand(Z.dot(W * P))
Q = S.expand(n.dot(M * n))
rem = S.rem(F, Q, x)
print(S.factor(S.resultant(F, Q, x)).subs(y, 1))

t, A, B, r, s, c, d = S.symbols("t A B r s c d", nonzero=True)
eye4 = S.eye(4)
G = S.Matrix(
    [[-1, -S.Rational(1, 2), 0, t], [-S.Rational(1, 2), -1, 0, t], [0, 0, A, 0], [t, t, 0, -B]]
)
D = G.inv()
v = S.Matrix([0, 0, r, s])
P = B / (2 * t * s)
E = eye4[:, 0] - P * v
U = -E - G[:, 0]
C = S.diag(-1, -1, d, c)
H = C * G - G * C


def we(x, y):
    return x * y.T - y * x.T


def polar(x):
    z = x
    R = z[2] * r + z[3] * s
    a = [0, 0, (1 - d) / (2 * r), (1 - c) / (2 * s)]
    N = [
        we(eye4[:, i], G * C * z) - z[i] * H + a[i] * we(z[i] * v - R * eye4[:, i], G[:, i])
        for i in range(4)
    ]
    V = [we(G[:, i], U) + 2 * G[i, 0] * we(E, G[:, 0]) for i in range(4)]
    L = sum(S.trace(N[i].T * D * V[i] * D) / 2 for i in range(4))
    return S.factor(S.cancel(L.subs(A, B * r * r / s / s)))


print(polar(eye4[:, 3] - s / r * eye4[:, 2]))
print(polar(P * (eye4[:, 0] + eye4[:, 1]) + eye4[:, 2] / r))
