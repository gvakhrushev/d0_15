"""Д8. Градиентная полуразность на общем косинусе 1/3."""

import sympy as S
from itertools import combinations, product

e = S.eye(4)
d = S.Rational(2, 3)
c = 2 * d - 1
a = S.sqrt(1 - c * c)
n = S.ones(4, 1)
s = a * n
v = S.Matrix([3, -1, -1, -1])
p = a * v
parameter = S.symbols("lambda")
u = e[:, 0]
Z = parameter * (v * u.T - u * v.T)
H = (S.diag(*v) - 6 * parameter * (v * u.T + u * v.T)) / (1 - 6 * parameter)
G = H.inv().applyfunc(S.factor)


def zero(x):
    if hasattr(x, "applyfunc"):
        assert x.applyfunc(S.factor).is_zero_matrix, x
    else:
        assert S.factor(x) == 0, S.factor(x)


def ext(x, y):
    return x * y.T - y * x.T


zero(H * s - p)
zero(Z * s - parameter * p)
z = p
psi = -parameter / 3
zero((Z * G + psi * e).T * s * d - ((Z * G + psi * e) * d).trace() * s)
R = s * (z * d).T - (s.T * z)[0] * e * d
zero(R.trace())
zero(R * G - G * R.T)
zero(R.T * Z + d * parameter * p * p.T)
for i in range(4):
    r = e[:, i]
    S0 = ext(r, G * z * c) + a / (4 * d) * ext(s * z[i], G * r)
    zero(2 * ext(G * Z * s, r) + 2 * ext(s, G * Z * r) + S0)
print("conjugated system verified, Hdet", S.factor(H.det()))


def price(F, G, z):
    A = sum((F[i] * G * F[j] - F[j] * G * F[i])[i, j] for i, j in product(range(4), repeat=2))
    B = sum(
        c * ((F[j] * G)[j, i] * z[i] - (F[j] * G)[i, i] * z[j])
        + a * a / (4 * d) * ((F[j] * G)[i, j] * z[j] - (F[j] * G)[j, j] * z[i])
        for i, j in product(range(4), repeat=2)
    )
    return A + B


F = [-a * Z for i in range(4)]
q = S.symbols("q")


def directed(V, h):
    z1 = z + q * h
    return price([f + q * w for f, w in zip(F, V)], G, z1) + psi * (s.T * z1)[0] * (3 * d)


for j in range(4):
    zero(directed([S.zeros(4)] * 4, e[:, j]).diff(q).subs(q, 0))
    for i, k in combinations(range(4), 2):
        V = [S.zeros(4)] * 4
        V[j] = ext(e[:, i], e[:, k])
        zero(directed(V, S.zeros(4, 1)).diff(q).subs(q, 0))
M = S.Matrix(4, 4, lambda i, j: S.Symbol(f"L{min(i, j)}{max(i, j)}"))
print("raw", S.factor(price(F, M, z)))
zero(price(F, M, z) - d * parameter * (p.T * M * p)[0])
print("all 29 original equations and signed pressure verified")
