"""Д4. Метрика орбит, знак тензора и двойной угол."""

from itertools import combinations_with_replacement, product
from random import Random
import sympy as sp

Id3 = sp.eye(3)
A = sp.diag(-1, -1, -1, 1)


def sym(n, prefix):
    return sp.Matrix(n, n, lambda a, b: sp.Symbol(f"{prefix}{min(a, b)}{max(a, b)}"))


B = sym(3, "b")
D = sp.diag(B, -sp.trace(B))
test = sp.diag((sp.trace(B) * Id3 - B) / 2, 0)
assert (test.T * A + A * test - sp.trace(test) * A - D).is_zero_matrix
T = sym(4, "t")
S = T - A * sp.trace(T * A) / 2
assert (
    sp.expand(2 * sp.trace(S * test * A) - sp.trace(B * (T[:3, :3] - Id3 * T[3, 3])))
    == 0
)
print("trace reversal: 6/6")


def block(a, b, c):
    P = sp.zeros(4)
    P[2, 3], P[3, 1], P[1, 2] = a, b, c
    return P - P.T


def Q(M, X, z):
    return sp.expand(
        sum(
            (X[i] * M * X[j] - X[j] * M * X[i])[i, j] + (X[i] * M)[i, j] * z[j]
            for i, j in product(range(4), repeat=2)
        )
    )


def skew(prefix):
    s = sp.zeros(4)
    for i, j in combinations_with_replacement(range(4), 2):
        if i != j:
            s[i, j] = sp.Symbol(f"{prefix}{i}{j}")
    return s - s.T


g, x, y, z, w = sp.symbols("g x y z w")
X = [skew("m"), block(g, 0, y + w / 2), block(0, g, -x - z / 2), block(y, -x, g)]
Z = sp.Matrix([0, z, w, 0])
U = sp.Matrix([0, x + z / 4, y + w / 4])
eps = Z[:3, :]
assert (
    sp.expand(
        Q(D, X, Z) - 2 * g * g * B[0, 0] - 2 * U.dot(B * U) - 3 * eps.dot(B * eps) / 8
    )
    == 0
)
print("ordinary directions and axis including arbitrary longitudinal components: exact")
# Пропуск i при k_i=π вне углов.
u = sp.Symbol("u")
X = [skew("r"), block(u, 0, w), block(0, 0, 0), block(w, 0, 0)]
assert sp.expand(Q(D, X, sp.zeros(4, 1)) - 2 * w * w * B[2, 2]) == 0
print("one missing boost, arbitrary u: exact")
# Двойная π, ось i=0. Сверяем до и после новой строки.
beta = sp.Matrix(sp.symbols("a:3"))
axis = beta.col_join(sp.ones(1, 1))
d = sp.Symbol("d")
H = sym(3, "h")
v = sp.Matrix(sp.symbols("v1:3"))
w = sp.Matrix(sp.symbols("w1:3"))
xi = sp.Symbol("xi")


def corner(v, xi, w, beta, H):
    M = sp.zeros(4)
    N = sp.zeros(4)
    M[0, 1:3] = w.T
    M[0, 3] = beta[0] * xi
    M[1:3, 3] = 2 * beta[0] * w + (H[0, 0] - beta[0] ** 2) * v
    N[0, 1:3] = v.T
    N[0, 3] = xi
    N[1:3, 3] = w
    return [M - M.T, sp.zeros(4), sp.zeros(4), N - N.T]


X = corner(v, xi, w, beta, H)
Y = w - beta[0] * v
assert (
    sp.expand(
        Q(sp.diag(B, 0), X, [0] * 4) / 2
        - Y.dot(B[1:, 1:] * Y)
        + H[0, 0] * v.dot(B[1:, 1:] * v)
        - xi * Y.dot(B[1:, 0])
    )
    == 0
)
X = corner(sp.zeros(2, 1), 0, w, beta, H)
assert (
    sp.expand(
        Q(sp.diag(B, 0) - d * axis * axis.T, X, [0] * 4) / 2
        - w.dot(B[1:, 1:] * w)
        + d * beta[1:, :].dot(w) ** 2
    )
    == 0
)
print("double angle: cross term xi y^t B[J,i], removed together with v")
X = corner(sp.zeros(2, 1), 2, sp.Matrix([1, 0]), sp.zeros(3, 1), Id3)
c = sp.Matrix([-1, 1, 0])
q = Q(sp.diag(c * c.T, -c.dot(c)), X, [0] * 4)
assert q == -2
print("corner before extra test, rank-one value", q)
# Отдельный тензорный расчёт в обычных координатах при разных
# ориентациях, с ненулевым сдвигом, градиентом длины и закручиванием.
# Используются все 2-струи. Коэффициенты рациональны.

rng = Random(3509)


def sample():
    return sp.Rational(rng.randint(-4, 4), 3)


def jet(c):
    return (c, [sample() for _ in range(3)], sp.Matrix(3, 3, lambda i, j: sample()))


def field(f, x):
    u, v, w = f
    return u + sum(a * b for a, b in zip(v, x)) + (x.T * w * x)[0] / 2


def derivatives(M, x):
    n = M.rows
    at = {s: 0 for s in x}
    dx = [M.diff(z) for z in x] + [sp.zeros(n)] * (n - 3)
    dd = [[row.diff(z).subs(at) for z in x] + [sp.zeros(n)] * (n - 3) for row in dx]
    return M.subs(at), [r.subs(at) for r in dx], dd


def ric(M, x):
    g, e, d = derivatives(M, x)
    inv = g.inv()
    n = g.rows
    rr = range(n)
    h = [-inv * u * inv for u in e]

    def christ(a, b):
        return sp.Matrix(n, 1, lambda i, _: (e[a][b, i] + e[b][a, i] - e[i][a, b]) / 2)

    def gamma(a, b):
        return inv * christ(a, b)

    def G(c, a, b):
        res = sp.Matrix(
            n, 1, lambda i, _: (d[c][a][b, i] + d[c][b][a, i] - d[c][i][a, b]) / 2
        )
        return inv * res + h[c] * christ(a, b)

    ga = {(a, b): gamma(a, b) for a, b in product(rr, repeat=2)}

    def term(a, b):
        return sum(
            G(k, b, a)[k]
            - G(b, k, a)[k]
            + sum(ga[k, j][k] * ga[b, a][j] - ga[b, j][k] * ga[k, a][j] for j in rr)
            for k in rr
        )

    R = sp.Matrix(n, n, term)
    assert R.is_symmetric()
    return R


def geometric_test(k):
    x = sp.Matrix(sp.symbols("x0:3"))
    P = sp.Matrix(3, 3, lambda a, b: sample()) + sp.diag(4, 3, 2)
    gram = P.T * P
    assert gram.det() > 0
    v = sp.Rational(3 + k, 2)
    V = field(jet(v), x)
    beta = sp.Matrix([field(jet(sample()), x) for _ in x])
    entries = {
        (i, j): field(jet(gram[i, j]), x)
        for i, j in combinations_with_replacement(range(3), 2)
    }
    gamma = sp.Matrix(3, 3, lambda i, j: entries[tuple(sorted((i, j)))])
    at = {s: 0 for s in x}
    L = Id3.col_join(-beta.subs(at).T)
    axis = beta.col_join(sp.ones(1, 1))
    M = V**2 * axis * axis.T - sp.diag(gamma, 0)
    h = V**2 * gamma
    R = ric(M, x)
    Rh = ric(h, x)
    dU = sp.Matrix([V.diff(z).subs(at) / v for z in x])
    f = beta.jacobian(x).subs(at)
    omega = (f.T - f) * v / 2
    w = gram * sp.Matrix([omega[i, j] for i, j in [(1, 2), (2, 0), (0, 1)]])
    res = Rh - L.T * R * L + gram * R[3, 3] / v**2
    assert dU.norm() and w.norm()
    assert res == 2 * (dU * dU.T + w * w.T / gram.det())
    assert res.rank() == 2
    print("shifted stationary two-jet", k, "exact; omission of twist fails")


for i in range(3):
    geometric_test(i)

# Полная гладкая метрика с ненулевой кривизной и линейным ростом.
r = sp.Symbol("r", positive=True)
s = (r + sp.atan(r)) / 2
v = s.diff(r)
acc = v.diff(r)
assert sp.simplify(v - sp.Rational(1, 2) - 1 / (2 * (1 + r**2))) == 0
assert sp.simplify(acc + r / (1 + r * r) ** 2) == 0
density = 4 * sp.pi * (-4 * s * acc + 2 * (1 - v**2))
alpha = sp.limit((s / r) ** 2, r, sp.oo)
assert alpha == sp.Rational(1, 4)
assert sp.limit(density, r, sp.oo) == 8 * sp.pi * (1 - alpha)
assert sp.integrate(4 * sp.pi * r**2 * sp.exp(-r), (r, 0, sp.oo)) == 8 * sp.pi
print(
    "warped example: volume ratio 1/4, integral per radius -> 6*pi; exponential mass in flat space 8*pi"
)
