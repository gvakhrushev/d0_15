"""Recover an edge from closed responses."""

from itertools import combinations
from functools import lru_cache
from math import isqrt
import mpmath as mp
import sympy as s
from issued_rows import original, issued, identity, generators, matrix_reader, zero

mp.mp.dps = 100
unit = s.eye(4)
eta = s.diag(1, -1, -1, -1)
pairs = list(combinations(range(4), 2))
Q = s.Rational


def X(i, j):
    return (unit[:, i] * unit[:, j].T - unit[:, j] * unit[:, i].T) * eta


J = [X(0, j) for j in range(1, 4)]
B = X(2, 3)


def cay(K):
    return (unit - K / 2).inv() * (unit + K / 2)


def exact():
    # (4) at an arbitrary remaining affine path.
    z = s.Matrix(s.symbols("z:4"))
    w = s.Matrix(s.symbols("w:4"))
    d = w * z.T
    p = w * w.T / (w.T * w)[0]
    a = (d + d.T) / 2
    assert (d - 2 * p * a + p * a * p).applyfunc(s.cancel).is_zero_matrix
    for k in range(-3, 4):
        for j in (-1, 0, 1):
            assert cay(Q(k, 8) * B + Q(j, 64) * J[0]) == cay(Q(k, 8) * B) * cay(Q(j, 64) * J[0])
    print("Exact rank-one correction and invisible complementary plane.")


def M(A):
    return mp.matrix(
        [[mp.mpf(int(s.numer(x))) / int(s.denom(x)) for x in row] for row in A.tolist()]
    )


U = mp.eye(4)
E = M(eta)


def peak(A):
    return max(abs(t) for t in A)


def ls(A, b):
    X = mp.matrix(A)
    y = mp.matrix(b)
    return mp.lu_solve(X.T * X, X.T * y)


def rows(M):
    return [[M[i, j] for j in range(4)] for i in range(4)]


def recover(B1, B2):
    e = rows(U)
    A = mp.matrix(4)
    a3 = ls(rows(B1.T) + rows(B2.T) + [e[3]], [0] * 8 + [1])
    A[3, :] = a3.T
    for j, D in ((1, B2), (2, B1)):
        aj = ls(rows(D.T) + [e[j], e[3]], [0] * 4 + [1, -a3[j]])
        A[j, :] = aj.T
    A[0, 0] = 1
    for j in (1, 2, 3):
        A[0, j] = A[j, 0]
    return 2 * (A**-1) - U


def correct(C, v):
    w = C * v
    if not peak(w):
        return E * C
    P = w * w.T / (w.T * w)[0]
    S = (C + C.T) / 2
    return E * (C - 2 * P * S + P * S * P)


# Integer inputs need not be stationary for this local, pre-variational identity.
def experiment(n):
    h = Q(1, n)
    t = n**12 * isqrt(n)
    delta = Q(1, n**6)

    def parity(x):
        return (-1) ** (sum(x) % 2)

    def step(x, i):
        return tuple(k + int(a == i) for a, k in enumerate(x))

    def frame(x):
        return unit + Q(parity(x), 8) * s.Matrix(
            [[0, 1, 0, 0], [2, 0, 0, 1], [0, 0, 1, 1], [1, 0, 1, 0]]
        )

    def y(x):
        return Q(parity(x), 16) * s.Matrix([2, 1, -2, 3])

    def ell(x):
        return 1 + Q(parity(x), 8)

    def K(x, i):
        return Q(parity(x), 32) * (X(0, (i % 3) + 1) + 2 * X(1, 2) + 3 * X(2, 3))

    @lru_cache(None)
    def edge(x, i, j=-1):
        z = step(x, i)
        A = K(x, i) + (delta * J[j] if j >= 0 else s.zeros(4))
        R = cay(A) * ell(z) / ell(x)
        return R.row_join(h * (frame(x)[:, i] + R * frame(z)[:, i]) / 2).col_join(
            s.Matrix([[0, 0, 0, 0, 1]])
        )

    @lru_cache(None)
    def V(x, i, j=-1, axis=-1):
        k = (i + 1) % 4
        W = edge(x, i, j) * edge(step(x, i), k) * edge(step(x, k), i).inv() * edge(x, k).inv()
        Z = (
            eta.col_join((y(x) + (delta * unit[:, axis] if axis >= 0 else s.zeros(4, 1))).T)
            * frame(x).inv().T
        )
        T = (W * Z)[:4, :]
        assert max(map(abs, T)) < 8
        return M(T.applyfunc(lambda v: s.floor(v * t + Q(1, 2)) / t))

    @lru_cache(None)
    def C(x, i, j):
        Q0 = V(x, i)
        return n**6 * (E * (V(x, i, j) - Q0) * (Q0**-1))

    @lru_cache(None)
    def angle(x, i, level):
        def observe(j):
            if level == 0:
                return E * C(x, i, j)
            v = (M(frame(x)) if level == 2 else pre(x))[:, i]
            return correct(C(x, i, j), v)

        return recover(observe(0) * E, observe(1) * E)

    def loop(x, level):
        return (
            angle(x, 0, level)
            * angle(step(x, 0), 1, level)
            * (angle(step(x, 1), 0, level) ** -1)
            * (angle(x, 1, level) ** -1)
        )

    @lru_cache(None)
    def pre(x):
        return ((E * (loop(x, 0) ** -1) * V(x, 0)) ** -1).T

    @lru_cache(None)
    def est(x):
        F = pre(x)
        w = F[:, 0]
        j = max(range(3), key=lambda j: peak(C(x, 0, j) * w))
        W = C(x, 0, j) * w
        q = (W.T * (C(x, 0, j) - E * correct(C(x, 0, j), w))) / (W.T * W)[0]
        Y = -2 * n * q * V(x, 0)
        z = n**6 * (V(x, 0, axis=2) - V(x, 0)) * F.T[:, 2]
        return ((E * (loop(x, 1) ** -1) * (V(x, 0) - z * Y)) ** -1).T

    # The artificial calibration in this test depends only on parity.
    # Reuse the two identical stencils during the fixed six refinements.
    def adjacent(x):
        return (1 - x[0], 0, 0, 0)

    @lru_cache(None)
    def clean(x, i, j):
        L0 = (U + angle(x, i, 0)) / 2
        return E * (U - L0 * M(J[j]) / (2 * n**6)) * E * C(x, i, j)

    @lru_cache(None)
    def refined_R(x, i, p):
        v = refined_E(x, p)[:, i]
        return recover(*(correct(clean(x, i, j), v) * E for j in (0, 1)))

    @lru_cache(None)
    def refined_E(x, p):
        if p == 1:
            return pre(x)
        v = refined_E(x, p - 1)[:, 0]
        j = max(range(3), key=lambda j: peak(clean(x, 0, j) * v))
        D = clean(x, 0, j)
        w = D * v
        q = (w.T * (D - E * correct(D, v))) / (w.T * w)[0]
        Y = -2 * n * q * V(x, 0) / (1 - (q * v)[0])
        z = n**6 * (V(x, 0, axis=2) - V(x, 0)) * refined_E(x, p - 1).T[:, 2]

        def R(x, i):
            return refined_R(x, i, p - 1)

        rotation = R(x, 0) * R(adjacent(x), 1) * (R(adjacent(x), 0) ** -1) * (R(x, 1) ** -1)
        return ((E * (rotation**-1) * (V(x, 0) - z * Y)) ** -1).T

    rounded = mp.mpf(0)
    for x in (zero, adjacent(zero)):

        def verify(a, b):
            nonlocal rounded
            y = M(b)
            rounded = max(rounded, peak(a - y) * n**6)
            assert all(mp.nint(t * n**6) == mp.nint(w * n**6) for t, w in zip(a, y))

        verify(refined_E(x, 7), frame(x))
        for i in range(4):
            verify(2 * (U - 2 * ((U + refined_R(x, i, 6)) ** -1)), K(x, i))
    print(
        "n",
        n,
        "exact reconstruction of both integer frames and all K. max raw slot error",
        float(rounded),
    )
    exact_peak = mp.mpf(0)
    hidden_peak = mp.mpf(0)
    for i in range(4):
        R = M(cay(K(zero, i)))
        exact_peak = max(exact_peak, n**6 * peak(angle(zero, i, 2) - R))
        hidden_peak = max(hidden_peak, n**2 * peak(angle(zero, i, 1) - R))
        N = M(frame(zero).inv() * cay(K(zero, i)) * frame(step(zero, i)))
        hidden_peak = max(
            hidden_peak, n**2 * peak((est(zero) ** -1) * angle(zero, i, 1) * est(step(zero, i)) - N)
        )
    assert exact_peak < 100 and hidden_peak < 100
    print(
        "n",
        n,
        "max known angle error / h^6",
        float(exact_peak),
        "max hidden angle or N error / h^2",
        float(hidden_peak),
    )


def hidden(n, markers):
    m = n**6
    for phase in (-1, 1):

        @lru_cache(None)
        def get(x):
            V = identity(m)
            for i in range(4):
                if x[i] % 2 == 0:
                    continue
                z = phase * (-1) ** (sum(t // 2 for t in x) % 2)
                K = m * z * B / 2
                for r, ((j, k), G) in enumerate(zip(pairs, generators)):
                    for a in (0, 1):
                        V[16 + 24 * a + 6 * i + r] = int(K[j, k] * G[j, k])
            return tuple(V)

        rows, slots, _, missed = issued(n, markers, get)
        assert missed == [[], []]
        T = matrix_reader(n, get)
        for i, j in pairs:
            Qw = T(zero, 0, ((i, 1), (j, 1), (i, -1), (j, -1)))
            assert Qw == unit
            assert max(
                map(abs, T(zero, 0, ((i, 1),)) + T(zero, 0, ((i, -1),)) - 2 * unit)
            ) > s.Rational(1, 2)
    print("n", n, "296 original sides, exact angular return, |C|>1/2.")


if __name__ == "__main__":
    exact()
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        experiment(n)
        hidden(n, markers)
