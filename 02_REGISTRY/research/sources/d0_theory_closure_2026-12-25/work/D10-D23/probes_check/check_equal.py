"""Д18. Одна и та же таблица на обеих мерках, арифметика Q(i)."""
from itertools import combinations

from sympy import I, Matrix, Rational, eye, expand, simplify, symbols, zeros

axes = range(4)
r = [eye(4)[:, i] for i in axes]
pairs = list(combinations(axes, 2))


def wedge(a, b):
    return a * b.T - b * a.T


def dot(a, b):
    return (a.T * b)[0]


basis = [wedge(r[a], r[b]) for a, b in pairs]


def polar(g, z, rho, W, Z, alpha):
    """Строки φ и W из C2 §1 и их свёртка в (1). Без сопряжения."""
    s = Matrix([(v - 1 / v) / (2 * I) for v in z]).applyfunc(simplify)
    x = Matrix([(v + 1 / v) / 2 for v in z]).applyfunc(simplify)
    C = [(1 + v) / 2 for v in x]
    a = [s[i] / (4 * C[i]) for i in axes]
    H = sum((x[i] * wedge(r[i], g[:, i]) for i in axes), zeros(4))
    Y = 4 * alpha * s + 2 * g * W * rho + g * Matrix.diag(*x) * Z
    rows = [sum((C[i] - sum(C)) * s[i] * Z[i] for i in axes)]
    for i in axes:
        compact = (wedge(r[i], Y) - 2 * wedge(rho, g * W[:, i])
                   - Z[i] * H + a[i] * wedge(Z[i] * s - dot(s, Z) * r[i], g[:, i]))
        for (p, q), B in zip(pairs, basis):
            L = B * g
            angular = -4 * alpha * dot(s, B[:, i])
            for j in axes:
                angular += 2 * rho[j] * (L * W - W * g * B)[i, j]
                angular += x[j] * (L[i, j] * Z[j] - L[j, j] * Z[i])
                angular -= a[i] * s[j] * (L[i, i] * Z[j] - L[j, i] * Z[i])
            assert expand(angular - compact[p, q]) == 0
            rows.append(expand(angular))
    return Matrix(rows)


def projected(g, z, rho, name):
    w = symbols('w0:6')
    y = symbols('y0:4')
    alpha = symbols('alpha')
    W = sum((c * B for c, B in zip(w, basis)), zeros(4))
    A = polar(g, z, rho, W, Matrix(y), alpha).jacobian((*w, *y, alpha))
    assert A.shape == (25, 11)
    extra = A.rank() - A[:, 6:].rank()
    assert extra == 6
    print(name, "independent W columns =", extra)


def cancellation(z):
    g = Matrix.diag(1, -1, -1, -1)
    W = wedge(r[2], r[3])
    # Нумерация от единицы только в знаках шагов. Пропуски от нуля.
    words = [(-1, 4, 0), (-1, -4, 1), (-2, 4, 1), (-2, -4, 2),
             (-3, 4, 3), (-3, -4, 3), (2, 3, 0), (3, 1, 2)]
    phase, P = {}, {}
    for i in axes:
        j = i + 1
        phase[j], phase[-j] = z[i], simplify(1 / z[i])
        P[j] = W * g if i == 1 else zeros(4)
        P[-j] = -phase[-j] * P[j]
        assert g * P[j] + P[j].T * g == zeros(4)
    for a, b, skip in words:
        S = P[a] + phase[a] * P[b] + P[-b] + phase[-b] * P[-a]
        assert all(S[:, i] == zeros(4, 1) for i in axes if i != skip)
    # У свободного направления 1 все четыре строки начала (3) Д18 нулевые.
    assert z[1] == 1 and (W * g)[1, :] == zeros(1, 4)
    assert (W * g).diagonal() == zeros(1, 4)
    # В угловой сумме эти два ненулевых отклика взаимно уничтожаются.
    p, m = [polar(g, z, r[1], eps * W, zeros(4, 1), 0) for eps in (1, -1)]
    k = 1 + 6 * 2 + pairs.index((1, 3))
    assert p + m == zeros(25, 1) and (p[k], m[k]) == (-2, 2)
    print("opposite W, angular row (2,13) =", p[k], m[k], "sum =", p[k] + m[k])


if __name__ == "__main__":
    z = Rational(3, 5) + Rational(4, 5) * I
    single = Matrix([z, 1, 1, 1])
    cancellation(single)
    # Световая нормаль, у которой (g^-1)_{01} = (g^-1)_{11} = 0.
    g = Matrix([[-1, 1, 0, 0], [1, -1, 1, 0], [0, 1, 0, 0], [0, 0, 0, -1]])
    assert g.inv() * r[1] == r[2]
    projected(g, single, r[1], "single phase")
    # Действительная прямая, ортогональная s и rho, сама световая.
    s = Matrix([1, 1, -1, 1])
    w, u, v = r[0] - r[1], Matrix([1, 1, 2, 0]), r[2] + r[3]
    g = w * s.T + s * w.T - u * u.T - v * v.T
    assert g.inv() * s == w / 2 and dot(w, g * w) == 0
    d = simplify(1 / z)
    rho = Matrix([-d**2, -d**2, 1, d]).applyfunc(expand)
    assert dot(w, rho) == 0
    projected(g, Matrix([z, z, d, z]), rho, "inverse phases")
