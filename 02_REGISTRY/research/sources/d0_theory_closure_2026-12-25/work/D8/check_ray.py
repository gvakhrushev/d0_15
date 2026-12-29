"""Д8. Точный главный символ 74 строк и вклад на световом конусе.
Формулы до исключения берутся из (8) SINGLE и (3) PRESSURE.
"""

from itertools import combinations
from functools import lru_cache

import sympy as s

axis = range(4)
eye = s.eye(4)
e = tuple(eye[:, i] for i in axis)
eta = s.diag(1, -1, -1, -1)
skew = [e[i] * e[j].T - e[j] * e[i].T for i, j in combinations(axis, 2)]
sym = [v * v.T for v in e] + [e[i] * e[j].T + e[j] * e[i].T for i, j in combinations(axis, 2)]


def src(X, y, D):
    # Раскрытие четырёх сумм с прежней ориентацией.
    A = [a * D for a in X]
    comm = sum((A[i] * X[j] - A[j] * X[i])[i, j] for i in axis for j in axis)
    transfer = sum(A[j][j, i] * y[i] - A[j][i, i] * y[j] for i in axis for j in axis)
    return comm + transfer


def initial(X, y, g, n, k, alpha):
    ginv = g.inv()
    theta = (ginv * k).trace() / 4
    B = ginv * k / 2 - theta * eye / 2
    E = B + (alpha + theta / 2) * eye
    A = -2 * sum(
        n[i] * (theta * X[j] - B * X[j] - X[j] * B.T)[i, j] for i in axis for j in axis if i != j
    )
    J = sum((n[i] * E[i, j] - n[j] * E[i, i]) * y[j] for i in axis for j in axis)
    return src(X, y, g) + A + J


@lru_cache(None)
def internal(g_tuple):
    g = s.Matrix(4, 4, g_tuple)
    v = s.symbols("x:28")
    X = [sum((v[6 * i + j] * gen for j, gen in enumerate(skew)), s.zeros(4)) for i in axis]
    y = s.Matrix(v[24:])
    mat = s.hessian(s.expand(src(X, y, g)), v)
    assert mat.rank() == 28
    return mat.inv(), v, X, y


def solve(g, n):
    v = g.inv() * n
    nu = (n.T * v)[0]
    params = s.symbols("k:10")
    alpha = s.Symbol("a")
    k = sum((p * gen for p, gen in zip(params, sym)), s.zeros(4))
    A = g.inv() * k / 2
    t = A.trace()
    Minv, unknown, x, Y = internal(tuple(g))
    expr = initial(x, Y, g, n, k, alpha)
    rhs = s.Matrix([expr.diff(w).subs(dict.fromkeys(unknown, 0)) for w in unknown])
    sol = -(Minv * rhs).applyfunc(s.expand)
    # Сначала восстанавливаем 24+4 поля из старых строк.
    X = [m.xreplace(dict(zip(unknown, sol))) for m in x]
    y = sol[24:, :]
    assert y == 4 * alpha * v
    for i in axis:
        r = (A + alpha * eye)[:, i]
        assert (X[i] - r * v.T + v * r.T).applyfunc(s.expand).is_zero_matrix
    reduced = initial(X, y, g, n, k, alpha)
    expected = (
        (t**2 - (A * A).trace() - 6 * alpha**2) * nu
        - 2 * t * (n.T * A * v)[0]
        + 2 * (n.T * A * A * v)[0]
    )
    assert s.expand(reduced - expected) == 0
    test = s.symbols("d:10")
    D = sum((p * gen for p, gen in zip(test, sym)), s.zeros(4))
    price = src(X, y, D)
    ans = ((A * A).trace() - t**2 + 6 * alpha**2) * (v.T * D * v)[0] + 2 * (
        v.T * D * (t * A - A * A) * v
    )[0]
    assert s.expand(price - ans) == 0

    # Вторая мерка имеет собственную амплитуду. Общая рамка одна.
    beta = s.Symbol("b")
    rem = s.expand(reduced)
    psi = s.hessian(rem + rem.xreplace({alpha: beta}), (*params, alpha, beta))
    kernel = psi.nullspace()
    assert len(kernel) == (4 if nu else 8)
    basis = s.Matrix.hstack(*kernel)
    angles = s.Matrix(s.symbols("p:" + str(len(kernel))))
    vals = dict(zip((*params, alpha, beta), basis * angles))
    A0 = A.xreplace(vals)
    E = s.expand((A0 * A0).trace() - A0.trace() ** 2 / 2 + 3 * (vals[alpha] ** 2 + vals[beta] ** 2))
    out = s.expand((price + price.xreplace({alpha: beta})).xreplace(vals) / 2)
    if nu:
        assert out == 0
    else:
        assert s.expand(out - E * (v.T * D * v)[0]) == 0
        gram = s.hessian(E, angles)
        assert gram.rank() == 4 and gram.is_positive_semidefinite
    print(f"nu={nu}, internal=28+28, independent modes={len(kernel)}, energy rank={0 if nu else 4}")


def check():
    # Ранги символа в трёх канонических случаях и в косом базисе.
    for n in (e[0], e[1], e[0] + e[1]):
        solve(eta, n)
    P = s.Matrix([[2, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1], [0, 0, 0, 1]])
    solve(P.T * eta * P, P.T * (e[0] + e[1]))


if __name__ == "__main__":
    check()
