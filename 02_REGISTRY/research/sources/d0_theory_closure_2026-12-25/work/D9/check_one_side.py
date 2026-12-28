"""Д9. Независимые угловые строки, исходные 48 обходов и суммирование по частям."""

from itertools import combinations, permutations, product
import sympy as sp

eye4 = sp.eye(4)
axes = range(4)
pairs = list(combinations(axes, 2))


def internal(g, s, c):
    """Hessian in 24 rotations, one log-unit and four origins (RESONANCE, eq. 6)."""
    d = [(1 + x) / 2 for x in c]
    H = sp.zeros(29)
    skew = [eye4.col(i) * eye4.col(j).T - eye4.col(j) * eye4.col(i).T for i, j in pairs]
    C = sp.diag(*c)
    for i in axes:
        H[24, 25 + i] = s[i] * (sum(d) - d[i])
        for a, U in enumerate(skew):
            u = 6 * i + a
            Y = U * g
            # Terms linear in z from J2, before imposing X_i=0 on active axes.
            row = Y.row(i) * C
            row[i] -= (C * Y).trace()
            row += (
                s[i]
                / (4 * d[i])
                * (sp.Matrix(s).T * Y.col(i) * eye4.row(i) - Y[i, i] * sp.Matrix(s).T)
            )
            H[u, 25:] = row
            for j, T in enumerate(skew):
                K = Y * T - T * g * U
                for k in axes:
                    H[u, 6 * k + j] = K[i, k]
    return H + H.T


def symbol(g):
    H = internal(g, [sp.S.Zero] * 4, [sp.S.One] * 4)
    active = tuple(range(24)) + tuple(range(25, 29))
    S = H.extract(active, active)
    assert S.rank() == 28
    Bs = sp.zeros(28, 4)
    Bs[24:, 0:4] = -3 * eye4
    for idx in axes:
        b = eye4.col(idx)
        U = g.inv() * b
        W = [eye4.col(i) * U.T - U * eye4.col(i).T for i in axes]
        A = sp.Matrix([a[j, k] for a in W for j, k in pairs] + list(4 * U))
        assert S * A + Bs * b == sp.zeros(28, 1)
    misses = 0
    for flag in product((0, 1), repeat=4):
        A = [i for i in axes if flag[i]]
        if not A:
            continue
        B = [i for i in axes if not flag[i]]
        T = S.extract(
            range(28), [6 * i + j for i in B for j in range(6)] + list(range(24, 28))
        ).row_join(Bs[:, A])
        assert T.cols == 28 - 5 * len(A)
        if len(A) == 1:
            only = A[0]
            if T.rank() < T.cols:
                misses += 1
            row = sp.zeros(1, T.cols)
            row[0, 6 * len(B) + only] = 1
            T = T.col_join(row)
        assert T.rank() == T.cols
    return misses


def single_phi():
    # Raw 48-word action, exact Laurent monomial in only one direction.
    q = sp.symbols("q", nonzero=True)
    s = (q**-2 - q**2) / (2 * sp.I)
    for a in axes:
        h = sp.zeros(4, 1)
        for i, j in permutations(axes, 2):
            for left, right in product((-1, 1), repeat=2):
                n = 0
                for axis, sgn in ((i, left), (j, right), (i, -left), (j, -right)):
                    m = n + sgn * int(axis == a)
                    h[j if axis == i else i] += sp.Rational(
                        left * right * sgn * (1 if axis == i else -1), 16
                    ) * (q ** (2 * n) + q ** (2 * m))
                    n = m
                assert n == 0
        assert (h - 3 * sp.I * s * eye4.col(a)).applyfunc(sp.expand) == sp.zeros(4, 1)


def sbp():
    # Cyclic compact support by periodic summation. Unimodular Lorentz frames suffice.
    from random import Random

    r = Random(782)
    for length in [3, 4, 5, 7, 16, 27, 43]:
        chi = [r.randint(-9, 9) for _ in range(length)]
        A = [eye4 + sp.Matrix(4, 4, lambda i, j: r.randint(-1, 1) if j > i else 0) for _ in chi]
        eta = sp.diag(1, -1, -1, -1)
        g = [a.T * eta * a for a in A]
        balance = 0
        for k in range(length):
            t = (k + 1) % length
            m = k - 1
            X = A[k].inv() * A[t] - eye4
            Y = A[k].inv() * A[m] - eye4
            C = X + Y
            d = g[t] - g[k]
            L = g[t] + g[m] - 2 * g[k]
            assert L == C.T * g[k] + g[k] * C + X.T * g[k] * X + Y.T * g[k] * Y
            balance += (
                chi[k] * ((d.T * d).trace() + (g[k].T * L).trace())
                + (chi[t] - chi[k]) * (g[t].T * d).trace()
            )
        assert balance == 0
    print("105 exact matrix Laplacians in seven weighted summation by parts tests")


if __name__ == "__main__":
    light = sp.Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
    U = sp.Matrix([[2, 1, 3, -1], [0, 2, 1, -1], [0, 0, 1, 2], [0, 0, 0, 3]])
    R = sp.diag(1, -7, -1, -1)
    R[1, 2] = R[2, 1] = 2
    cases = [light, U.T * light * U, R, sp.diag(1, -1, -1, -1)]
    fail = sum(symbol(g) for g in cases)
    assert fail == 8
    print("60 restricted symbols full column rank at identity, 16 exact constant solutions.")
    print("Omitting the scalar row loses rank in", fail, "restricted symbols.")
    single_phi()
    print("Four one-axis Laurent scalar rows checked against all 48 words.")
    sbp()
