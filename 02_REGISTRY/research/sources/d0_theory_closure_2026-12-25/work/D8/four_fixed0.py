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

eq = [S.factor(q.subs({x: 1, r: 0, Z: 3 - u, Y: v - 3})) for q in [V[0, 2], V[1, 2], V[0, 1]]]
so = S.solve(eq, [m, t, y])
M, T, Y0 = [S.factor(so[s]) for s in [m, t, y]]
Z1 = 3 - u
Y1 = v - 3
N = S.factor(T - Z1 - lam * Y1)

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

den = S.factor(Y0 * N - M * (Y0 + lam**2))
sub = {x: 1, y: Y0, r: 0, j: (Y0 * N - M * lam**2) / den, k: (N - M) / den, ell: M * lam / den}
z = Matrix([Z1, Y1])
b0 = Matrix([Z1 + M, Y0 * Y1 + lam * M])


def fast(F):
    Z = F.subs(r, 0).subs(x, 1)
    return Z.subs(y, Y0).subs({j: 0, k: 0, ell: 0}) * den + sum(
        Z.diff(a).subs(y, Y0) * S.cancel(sub[a] * den) for a in (j, k, ell)
    )


UU, WW = [mat.applyfunc(fast) for mat in (U, W)]
al = fast(alpha)
q1 = UU * z
q2 = UU.T * b0 + WW * z
X1 = al * b0 + D.subs(sub) * q1 + q2
X2 = al * T + q1[0] + lam * q1[1]
pol = [S.factor(S.together(f).as_numer_denom()[0]) for f in [X1[0], X1[1], X2]]

L = lam
assert not S.factor(
    S.linear_eq_to_matrix(eq, [m, t, y])[0].det() + 2 * L * v * (v - 3) * (2 * v - 1)
)
g = S.factor(-den * L * v**2 * (v - 3) * (2 * v - 1) ** 2 / (u * (u - 3)))
assert g.is_polynomial(u, v, L)


def red(v0):
    p = S.Poly(v0, u, v)

    def vd(i):
        return int(i & -i).bit_length() - 1

    Z = [(vd(abs(int(c))) - 2 * (i + j), (i, j)) for (i, j), c in p.terms()]
    mn = min(i for i, j in Z)
    return S.factor(sum(u**i * v**j for k, (i, j) in Z if k == mn))


parts = (
    -u * (u - 3) ** 2 * (v - 3) ** 2 * (2 * v - 1) ** 2,
    u * (u - 3) ** 2 * (v - 3) * (2 * v - 1),
    u * (u - 3) * (v - 3) * (2 * v - 1) ** 2,
)
f1, f2, f3 = [S.cancel(p / g / r) for p, r in zip(pol, parts)]
assert all(f.is_polynomial(u, v, L) for f in (f1, f2, f3))
R12 = S.resultant(f1, f2, L)
R13 = S.resultant(f1, f3, L)
