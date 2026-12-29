"""Д8. Два блока полного символа, исходные 48 путей, рациональная проверка."""

from itertools import product, permutations
from math import prod
import sympy as sp
from check_symbol import skew, loop_matrix

axes = range(4)
eye = sp.eye(4)


def laurent():
    t = sp.symbols("t0:4", nonzero=True)
    half = [(1 + 1 / x) / 2 for x in t]
    back = [(1 + x) / 2 for x in t]
    D = [(x - 1 / x) / 2 for x in t]
    total = 0
    checked = 0
    for i, j in permutations(axes, 2):
        F = sp.zeros(4, 1)
        H = sp.zeros(4)
        for a, b in product([1, -1], repeat=2):
            total += 1
            loc = sp.zeros(4, 1)
            edges = []
            for k, s in ((i, a), (j, b), (i, -a), (j, -b)):
                start = loc if s == 1 else loc - eye.col(k)
                p = prod(t[r] ** start[r] for r in axes)
                F[k] += a * b * s * p
                # H[k,r] — коэффициент при [X_k(+),V_r(-)].
                for r, e, q in edges:
                    w = sp.Rational(a * b * s * e, 2)
                    H[r, k] += w * q / p
                    H[k, r] -= w * p / q
                edges.append((k, s, p))
                loc += s * eye.col(k)
            assert loc == sp.zeros(4, 1)
        F[j] -= 4 * D[i] * half[j]
        F[i] += 4 * D[j] * half[i]
        H[i, j] -= 4 * half[i] * back[j]
        H[j, i] += 4 * half[j] * back[i]
        assert F.applyfunc(sp.expand) == sp.zeros(4, 1)
        assert H.applyfunc(sp.expand) == sp.zeros(4)
        checked += 20
    assert total == 48
    print("48 words, Laurent coefficients verified", checked)


def full(g, s, c):
    D = [(1 + C) / 2 for C in c]
    a = [s[i] / (4 * D[i]) for i in axes]
    H = sp.zeros(45)
    frames = [eye.col(i) * eye.col(j).T for i, j in product(axes, repeat=2)]
    for r, F in product(axes, range(6)):
        v = 16 + 6 * r + F
        X = skew[F]
        for u, B in enumerate(frames):
            L = B.trace() * X - B * X - X * B.T
            H[u, v] = 2 * sum(s[i] * L[i, r] for i in axes)
        for t, U in product(axes, range(6)):
            v2 = 16 + 6 * t + U
            V = skew[U]
            H[v, v2] = (X * g * V - V * g * X)[r, t]
        Y = X * g
        for i in axes:
            H[v, 41 + i] += c[i] * Y[r, i] - a[r] * s[i] * Y[r, r]
            H[v, 41 + r] += -c[i] * Y[i, i] + a[r] * s[i] * Y[i, r]
    for r, i in product(axes, repeat=2):
        H[4 * r + i, 41 + i] -= D[i] * s[r]
        H[4 * r + r, 41 + i] += s[i] * D[r]
    for i in axes:
        H[40, 41 + i] = s[i] * (sum(D) - D[i])
    return H + H.T


def rational_test():
    # q=exp(-ik/2), сравнение всех производных по началам без подстановки решения.
    q = [
        sp.Rational(3, 5) - sp.I * sp.Rational(4, 5),
        sp.Rational(5, 13) - sp.I * sp.Rational(12, 13),
        sp.Integer(1),
        sp.Rational(7, 25) + sp.I * sp.Rational(24, 25),
    ]
    half = [sp.expand_complex((x + 1 / x) / 2) for x in q]
    s = [sp.expand_complex((x**-2 - x**2) / (2 * sp.I)) for x in q]
    c = [sp.expand_complex((x**-2 + x**2) / 2) for x in q]
    A = sp.Matrix([[1, 1, 0, 0], [0, 1, 0, 0], [1, 1, 1, 0], [0, 0, 1, 1]])
    g = A.T * sp.diag(1, -1, -2, -3) * A
    L = loop_matrix(g, q)
    H = full(g, s, c)
    for i in range(41):
        r = i if i < 16 else 40 if i == 16 else i - 1
        w = 1 if i <= 16 else sp.I / half[(i - 17) // 6]
        for j in axes:
            assert sp.expand_complex(-sp.I * w * L[i, j + 1]) - H[r, 41 + j] == 0
    print("All 164 origin couplings agree in a non-diagonal frame")


def reduce_on(g, s, c):
    s = sp.Matrix(s)
    H = full(g, s, c)
    D = sp.diag(*[(1 + x) / 2 for x in c])
    C = sp.diag(*c)
    r = sp.Matrix.hstack(s, D * s).rank()
    rhs = sp.Matrix.hstack(s, D * s).T
    V = sp.Matrix.hstack(*rhs.nullspace())
    A = H[:40, :40]
    B = H[:40, 41:] * V
    assert A.rank() == 30
    # Исключение на образе без выбора определённой калибровки.
    sol, params = A.gauss_jordan_solve(B)
    sol = sol.xreplace({v: 0 for v in params})
    schur = -B.T * sol
    assert schur == V.T * g * D * (7 * D - 4 * eye) * V / 4
    Y = sp.Matrix.hstack(*(((D.trace() * eye - D) * s).T).nullspace())
    K = H[16:40, 16:40]
    T = H[16:40, 41:] * Y
    assert K.rank() == 24
    W = sp.zeros(4)
    for i in axes:
        M = sp.zeros(3, 4)
        for j, k in enumerate(a for a in axes if a != i):
            M[j, i] = g[i, i] * C[i, i]
            M[j, k] = -s[i] * s[k] * g[k, k] / (4 * D[k, k])
        W -= M.T * (sp.eye(3) - sp.ones(3) / 2) * M / (2 * g[i, i])
    assert -T.T * K.inv() * T == Y.T * W * Y
    assert H.rank() == 34 + r
    assert H[16:, 16:].rank() == 29
    return 34 + r, 29


def samples():
    ranks = []
    for p in ((1, 0, 0, 0), (1, 2, 0, 0), (1, 2, 4, 0), (1, 2, -3, 5), (2, -2, 2, -2)):
        P = [sp.Rational(x, 7) for x in p]
        s = [2 * x / (1 + x * x) for x in P]
        c = [(1 - x * x) / (1 + x * x) for x in P]
        ranks.append(reduce_on(sp.diag(1, -2, -5, -11), s, c))
    print("Common and relative ranks", ranks)
    g = sp.Matrix([[-sp.Rational(1, 5), 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    s = [sp.sqrt(3) / 2, sp.Integer(0), sp.Integer(0), sp.Integer(0)]
    c = [-sp.Rational(1, 2)] + [sp.Integer(1)] * 3
    H = full(g, s, c)
    assert H[:40, :40].rank() == 28
    assert H.rank() < 35
    print("Null counterexample of order 3", H[:40, :40].rank(), H.rank())


def one_missing():
    d, e, T = sp.symbols("d e T")
    tau = sp.Symbol("tau")
    C = 2 * d - 1
    U = -(1 - e) * (T - e) / (T - d)
    V = 2 * e - 1

    def Q(B):
        return sum(x * x for x in B) - sum(B) ** 2 / 2

    b = sp.Symbol("b", nonzero=True)
    W = sp.Symbol("W")
    P = Q([C * tau * W - b, C * tau * W - b, C * tau * W])
    lin = sp.diff(P, tau).subs(tau, 0).subs(W, U / b)
    lin += Q([V, V - (1 - e), V])
    expected = (2 - 3 * e) * (5 * e - 2) - 4 * C * (1 - e) * (T - e) / (T - d)
    assert sp.cancel(2 * lin - expected) == 0
    assert sp.cancel(expected.subs(e, d) - d * (4 - 7 * d)) == 0
    print("Three nonzero sines, first coefficient and D(4-7D) exact")


if __name__ == "__main__":
    laurent()
    rational_test()
    samples()
    one_missing()
