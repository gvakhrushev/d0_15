import sympy as S

P, a, b, m, n, Q = S.symbols("P a b m n Q", nonzero=True, real=True)
F = {n: a * a * (a * a - P * P) / (a * a + P * P), Q: -b * (P * P + a * a) / (2 * P * a)}
T = m + n + Q * Q + b * b
M = m + Q * Q - P * P
D = n + b * b - a * a
J = P * a + Q * b
r = 1 + Q * Q / m + b * b / n
cc = -Q * b - (r - 1) * P * a
cw = (r - 1) * D - r * b * b
vc = -((P * P + a * a) * Q * b + T * P * a)
vw = M * D - J * J


def f(z):
    return S.factor(z.subs(F))
