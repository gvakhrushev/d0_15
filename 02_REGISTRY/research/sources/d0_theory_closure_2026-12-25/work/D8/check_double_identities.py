"""Independent exact check of all linear variations of the 48 affine words at R=identity."""

from fractions import Fraction as Q
from itertools import permutations, combinations, product
from functools import lru_cache
import numpy as np
import sympy as sp

axes = range(4)
identity = np.eye(4, dtype=object)
eta = np.diag([0, 0, -1, -1]).astype(object)
eta[0, 1] = eta[1, 0] = 1
gen = []
for i, j in combinations(axes, 2):
    H = np.zeros((4, 4), dtype=object)
    H[i, j] = 1
    H[j, i] = -1
    gen.append(H @ eta)
gen = np.array(gen, dtype=object)
nvars = 45


def check():
    h = Q(1, 7)
    b = [Q(3, 5), Q(4, 3), Q(5, 2)]
    P = [Q(2, 3), Q(5, 3), Q(4, 7)]
    L = [Q(7, 2), Q(3, 2), Q(5, 4)]
    Y = [Q(7, 5), Q(-3, 5), Q(5, 6)]
    z = np.array([0, 1, 0, 0], dtype=object)

    def e(t):
        return np.diag([P[t], 1 / P[t], b[t], b[t]]).astype(object)

    def inv(t):
        return np.diag([1 / P[t], P[t], 1 / b[t], 1 / b[t]]).astype(object)

    J = np.zeros((nvars, 4, 4), dtype=object)
    J[:16] = np.eye(16, dtype=object).reshape(16, 4, 4)
    V = np.zeros((nvars, 4), dtype=object)
    V[16:20] = identity

    @lru_cache(None)
    def edge(t, i, s):
        end = t + s * int(i == 0)
        ratio = L[end] / L[t]
        X = np.zeros_like(J)
        q = t if s == 1 else end
        if q == 0:
            X[21 + 6 * i : 27 + 6 * i] = s * gen
        X[20] = identity * (int(end == 0) - int(t == 0))
        A = np.eye(5, dtype=object)
        A[:4, :4] = ratio * identity
        A[:4, 4] = s * h * (e(t)[:, i] + ratio * e(end)[:, i]) / 2
        Z = np.zeros((nvars, 5, 5), dtype=object)
        Z[:, :4, :4] = ratio * X
        Z[:, :4, 4] = (
            s
            * h
            * Q(1, 2)
            * (
                (e(t) @ J)[:, :, i] * int(t == 0)
                + ratio * ((e(end) @ J)[:, :, i] * int(end == 0) + X @ e(end)[:, i])
            )
        )
        return A, Z

    data = np.zeros(nvars, dtype=object)
    n = 0
    for (i, j), a, c in product(permutations(axes, 2), (-1, 1), (-1, 1)):
        path = ((i, a), (j, c), (i, -a), (j, -c))
        for home in {0, -a} if i == 0 else {0, -c} if j == 0 else {0}:
            t = home
            W = np.eye(5, dtype=object)
            dW = np.zeros((nvars, 5, 5), dtype=object)
            for k, r in path:
                A, dA = edge(t, k, r)
                dW = dW @ A + W @ dA
                W = W @ A
                t += r * int(k == 0)
            assert t == home and np.array_equal(W[:4, :4], identity)
            B = inv(home)
            y = Y[home] * z
            T = B @ W[:4, 4]
            dT = (B @ dW[:, :4, 4].T).T - int(home == 0) * (J @ T)
            dH = (
                B @ dW[:, :4, :4] @ eta @ B.T
                + dT[:, :, None] * y[None, None, :]
                + (T[None, :, None] * V[:, None, :] * int(home == 0))
            )
            assert T[i] * y[j] == T[j] * y[i]
            data += a * c * b[home] ** 2 * (dH[:, i, j] - dH[:, j, i])
            n += int(home == 0)
    assert n == 48
    B = [x * x for x in b]
    Z = [L[i] * P[i] for i in range(3)]
    W = [L[i] / P[i] for i in range(3)]

    def D(f):
        return (f(1) - f(-1)) / 2

    expect = np.zeros(nvars, dtype=object)
    expect[1] = (
        -8 * h * (Z[0] * D(lambda i: B[i] * Y[i] / Z[i]) + B[0] * Y[0] * D(lambda i: W[i]) / W[0])
    )
    expect[16] = (
        -8 * h * B[0] * (D(lambda i: W[i]) / W[0] + 2 * D(lambda i: L[i] * b[i]) / (L[0] * b[0]))
    )
    x = -16 * (D(lambda i: B[i]) + h / 8 * sum(B[i] * Y[i] * (1 + Z[0] / Z[i]) for i in (1, -1)))
    expect[27:33] = x * gen[:, 0, 0]
    y = 16 * (D(lambda i: b[i] / P[i]) + h / 2 * b[0] * Y[0] / P[0])
    for k in (2, 3):
        expect[21 + 6 * k : 27 + 6 * k] = y * gen[:, k, 1]
    assert np.array_equal(data, expect), [
        (i, d, e) for i, (d, e) in enumerate(zip(data, expect)) if d != e
    ]
    jets()
    print("48 affine paths, all 45 independent responses of one ruler agree exactly.")


def jets():
    """First two terms for arbitrary smooth amplitudes. No ODE is imposed."""
    h, L, dL, a, da, c, dc = sp.symbols("h L L1 a a1 c c1")

    def trunc(expr, n=2):
        return sp.expand(sum(expr.expand().coeff(h, k) * h**k for k in range(n + 1)))

    def exp2(t):
        return trunc(1 + h * t + h**2 * t * t / 2)

    aa = (1, 1, -1, -1)
    for t, eps in product(range(4), (-1, 1)):

        def w(i):
            return eps * aa[(t + i) % 4] * (a + i * h * da)

        def v(i):
            return (1 - 2 * ((t + i) % 2)) * (c + i * h * dc)

        def vol(i, degree=1):
            return (
                1 - 2 * degree * L * i * h + (2 * degree**2 * L * L - degree * dL) * i * i * h * h
            )

        @lru_cache(None)
        def inverse(i):
            return trunc(vol(i, -1) * exp2(w(i) + v(i)))

        @lru_cache(None)
        def f(i):
            return trunc(vol(i) * exp2(-w(i) - v(i)))

        @lru_cache(None)
        def y(i):
            return trunc(sp.cancel(-(f(i + 1) - f(i - 1)) / h) * inverse(i), 1)

        def ratio(i, degree):
            return trunc(vol(i, degree) * exp2((w(0) - w(i)) * 4 / 3 + 2 * (v(0) - v(i))), 1)

        now = w(0)
        phase = eps * aa[(t + 1) % 4] * a
        assert (
            sp.expand(
                y(0)
                - 4 * L
                - 2 * phase
                - h
                * (
                    (4 * L + 4 * c) * now
                    + 2 * now * phase
                    + 8 * L * v(0)
                    - 2 * (1 - 2 * (t % 2)) * dc
                )
            )
            == 0
        )
        plus = (-1, 1)
        angular = -2 * L + sum((vol(i) + ratio(i, 2)) * y(i) for i in plus) / 8
        exact = eps * aa[t] * (-da + 13 * L * a / 3) + (1 - 2 * (t % 2)) * (dc - a * a / 3)
        assert sp.expand(trunc(angular, 1) - h * exact) == 0
        d1 = sum(i * exp2((-w(i) + now) * 2 / 3) for i in plus) / 2
        d2 = sum(i * exp2((w(i) - now) / 3 + v(i) - v(0)) for i in plus) / 2
        assert trunc(d1 + 2 * d2, 1) == 0
        frame = trunc(sum(i * ratio(i, 2) * y(i) for i in plus) / 2 + y(0) * d1, 1)
        assert sp.expand(frame + 2 * now - 4 * h * (dL - 4 * L * L - a * a - (L + c) * phase)) == 0
    print(
        "Eight signed phases: all coefficients for arbitrary b, a, c agree before imposing the ODE"
    )


if __name__ == "__main__":
    check()
