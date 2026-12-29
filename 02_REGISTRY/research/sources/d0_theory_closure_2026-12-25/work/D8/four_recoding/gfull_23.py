"""Exact calculation for FOUR_GFULL_RU §23."""

import sympy as S

eye4 = S.eye(4)


def A(v, w):
    return v * w.T - w * v.T


G = S.Matrix(
    [
        [1, 1, 3, 1],
        [1, -1, -S.Rational(1, 3), S.Rational(2, 3)],
        [3, -S.Rational(1, 3), -2, 0],
        [1, S.Rational(2, 3), 0, -3],
    ]
)
c = S.symbols("c")
s = eye4[:, 2] + eye4[:, 3]
z = eye4[:, 2] - eye4[:, 3]
b = G * z
H = G.inv()
q = s.dot(H * s)
M = H - H * s * s.T * H / q
v = M[:, 1]
d = G[1, 1]
E = G * v
U = E * d - G[:, 1]
print(M, d, M[1, 1], G[0, 1] + (G[0, 0] * d - 2 * G[0, 1] ** 2) * v[0])
C = S.diag(-1, -1, c, c)
T = C * G - G * C


def N(i):
    return A(eye4[:, i], c * b) - z[i] * T + (1 - c) / 2 * z[i] * A(s, G[:, i])


def V(i):
    return A(G[:, i], U) + 2 * G[i, 1] * A(E, G[:, 1])


print(S.factor(sum(S.trace(N(i).T * H * V(i) * H) for i in range(4))), -b[1] * (1 + c))
