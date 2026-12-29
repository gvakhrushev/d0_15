"""Exact calculation for FOUR_GFULL_RU §26."""

import sympy as S
from sympy import Poly

p, t, d, m = S.symbols("p t d m", positive=True)
D = 1 - p
h = 3 * p - 1
L = 4 * p * t
K = D * d + 4 * p * t * t - h / 2
eq = S.factor(K * (L**2 - h**2) - d * (L**2 + h**2) + 8 * p * t * t * h)
dv = S.solve(eq, d)[0]
kv = S.factor(K.subs(d, dv))
R = S.factor((t * t - dv * dv) / 4)
A = S.factor((L**2 - h**2) * kv)

c = 1 - 2 * p
X, Y, T, U, H, R = S.symbols("X Y T U H R")
tt, uu, tu = S.symbols("tt uu tu")


def rep(f):
    return f.expand().xreplace({T**2: tt, U**2: uu, T * U: tu}).subs({T * U: tu})


a = L + h
b = L - h
u = (t + d) / 2
v = (t - d) / 2
Z = (a * X + b * Y) / (2 * D)
de = -D / p * (u * X / a - v * Y / b)


def e2():
    A = (8 * D - 4 * p * R) * (u * X**2 - v * Y**2) - 4 * D**2 * (
        (T * X - U * Y) ** 2 - d * (u * X**2 - v * Y**2)
    )
    B = (
        -4 * D * c * (U + T) * (T * X - U * Y)
        + (4 * D**2 * d + 2 * (D**2 + 1 + p)) * (u * X + v * Y)
        + 4 * p * (-c + (2 - p) * R) * de
    )
    e = -D * ((2 * t - 1) * X + (2 * t + 1) * Y)
    f = (X + Y) ** 2
    D2 = (
        -4 * c * c * ((T + U) ** 2 + (U**2 / v - T**2 / u))
        + 4 * D**2 * d * d
        + (3 * p * p - 2 * p - 1) * d
        - 7 * p * p
        + 10 * p
        - 3
    )
    block_zero = rep(4 * D**2 * (A - H * Z**2 - 2 * K * e * Z - K * K * f))
    P = rep(2 * D * a * b * (B + H * Z + K * e))
    Q = rep(4 * u * v * (H - D2))
    return [
        block_zero.coeff(X, 2),
        block_zero.coeff(X, 1).coeff(Y, 1),
        block_zero.coeff(Y, 2),
        P.coeff(X),
        P.coeff(Y),
        Q,
    ]


vv = [tt, uu, tu, H, R]


def mt():
    A1, B1 = S.linear_eq_to_matrix(e2(), vv)
    return A1.row_join(-B1)


def clean(row):
    r = [S.factor(S.cancel(v.subs(d, dv))) for v in row]
    y = S.lcm([S.denom(v) for v in r])
    z = [S.cancel(v * y) for v in r]
    h = S.gcd_list(z)
    print("removed", S.factor(h), flush=True)
    return [S.cancel(v / h) for v in z]


mat = mt()
sol = [
    S.factor(-mat[i, 3:6].dot(S.Matrix([H, R, 1])) / mat[i, j]) for i, j in [(0, 0), (2, 1), (1, 2)]
]
red = [S.cancel(mat[i, :].dot(S.Matrix(sol + [H, R, 1]))) for i in [3, 4, 5]]
ma, mb = S.linear_eq_to_matrix(red, [H, R])
mm = ma.row_join(-mb)
rr = S.Matrix([clean(mm[i, :]) for i in range(3)])
print("rr", [(S.degree(k, p), S.degree(k, t)) for k in rr], flush=True)


def po(v):
    return Poly(v, p, t, domain=S.QQ)


wr = [[po(v) for v in row] for row in rr.tolist()]


def cross(x, y):
    return [x[i] * y[j] - x[j] * y[i] for i, j in [(1, 2), (2, 0), (0, 1)]]


def dot(x, y):
    return sum(a * b for a, b in zip(x, y))


v0 = cross(wr[0], wr[1])
d0 = dot(v0, wr[2])


def simp(v):
    g = S.Poly(S.factor(16 * p**3 * t**2 - 9 * p**3 + 24 * p**2 - 13 * p + 2), p, t)
    for h in [
        po(t),
        po(p),
        po(p - 1),
        po(2 * p - 1),
        g,
        po(a),
        po(b),
        po(8 * p * t**2 - 10 * p * t + 3 * p + 4 * t - 1),
        po(8 * p * t**2 + 10 * p * t + 3 * p - 4 * t - 1),
    ]:
        while not v.is_zero and v.rem(h).is_zero:
            v = v.exquo(h)
    return v.primitive()[1]


d0 = simp(d0)
solA, solB = S.linear_eq_to_matrix(sol, [H, R])
smat = solA.row_join(-solB)
raw = [S.factor(S.cancel(q.subs(d, dv))) for q in smat]
com = S.factor(S.lcm([S.denom(v) for v in raw]))
raw = [po(S.cancel(v * com)) for v in raw]


def newpol(i, j):
    v = cross(wr[i], wr[j])
    aa, bb, cc = [dot(raw[3 * i : 3 * i + 3], v) for i in range(3)]
    return simp(aa * bb - cc * cc)


d1 = newpol(0, 1)


def conv(d):
    assert all(j % 2 == 0 for (i, j), c in d.terms())
    return S.Poly.from_dict({(j // 2, i): c for (i, j), c in d.terms()}, t, p, domain=S.ZZ)


F = conv(d0).resultant(conv(d1))
print("deg", F.degree(), flush=True)


def vd(u):
    return int(u & -u).bit_length() - 1


def final_expression(F):
    terms = [(vd(abs(int(c))) - 2 * j, j) for (j,), c in F.terms()]
    lo = min(a for a, _ in terms)
    print("low", lo, [(a, j) for a, j in terms if a == lo], flush=True)


final_expression(F)
