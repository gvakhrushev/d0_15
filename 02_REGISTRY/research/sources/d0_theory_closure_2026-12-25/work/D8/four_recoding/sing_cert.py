"""Universal mixed coefficients, unequal residual cosines and null branch."""

from sing import A, B, G, H, N, S, W, Z, a, b, c, d, f, fac, g, h, pair, u, v, x, y
from sing2 import Kr, q2
from sing3 import qW

X, Y, beta = S.symbols("X Y beta")
U, V = u + v, u - v
P, T = f - g, h - g
S1 = P + T
r = x - y
N0 = a**2 * h - 2 * a * b * g + b**2 * f + (a * y - b * x) ** 2 / 4


def eq(z):
    zz = fac(z)
    assert zz == 0, zz


eq(G.det() - N0)
eq(N.dot(H * N) - (a - b) ** 2 / N0)
eq(pair(Z) - 2 * a * b * (a - b) * (c - d) * U / N0)
eq(pair(W).subs(d, c) - (a - b) ** 2 * ((a - b) * c * (x + y) - (a + b) * r) / N0)
eq(pair(W).subs(b, 0) - a**3 * ((c - 1) * x + (d + 1) * y) / N0.subs(b, 0))
T0 = q2({b: 0})
zer = fac(T0.subs(A, -T0.diff(A).subs(A, 0) / T0.diff(A, 2))).subs(B, beta * u * v)
target = (
    beta**2 / (4 * a**2) * ((4 * S1 + r**2) * X**2 + 2 * a * r * X * Y - 3 * a**2 * Y**2)
    + beta * X / a * (((c + 1) * x - (d + 1) * y) * X - 3 * a * (c + 1) * Y)
    - (c + 3) ** 2 * X**2
)
eq(zer - target.subs({X: U, Y: V}))
eq(S.discriminant(target, beta).expand().coeff(X, 2).coeff(Y, 2) - 6 * (c * c - 3))
print("b = 0")
T1 = q2({b: a})
eq(T1.diff(A) - 2 * B * U / (a * u * v))
eq(T1.diff(B).subs({B: 0, v: -u}) + 4 * a * (c - d) * r / (4 * S1 + r**2))
AA = (-3 * a * V + x * U) * (-c * T - d * P - S1) / (2 * S1)
eq(T1.diff(B).subs({B: 0, y: x, A: AA}))
W1 = fac(qW().subs({b: a, B: 0}))
eq(W1.diff(A) + (c - d) / 2)
eq(
    W1.subs({y: x, A: AA})
    - (c - d)
    / (4 * S1)
    * (
        a * V * (3 * c * P + 3 * d * T - 7 * S1)
        + x * U * (3 * c * P + 3 * d * T + 4 * c * T + 4 * d * P + 5 * S1)
    )
)
print("b = a")
R0 = -(r**2) / S1
A0 = 2 * (c + 3) ** 2 - R0 * (c * c + 4 * c + 5)
B0 = 20 * c * c + 48 * c - 4 - R0 * (7 * c * c + 16 * c + 1)
F0 = 92 * c * c + 24 * c - 4 - R0 * (27 * c * c + 14 * c + 3)
eq(T1.subs({d: c, B: 0}) + 2 * A0 / (4 - R0) * U**2)
eq(W1.subs(d, c) - r * B0 / (4 * (4 - R0)) * U)
eq(Kr(W, W).subs({d: c, b: a}) - S1 * F0 / (4 * (4 - R0)))
print("q = 0, c = d")
