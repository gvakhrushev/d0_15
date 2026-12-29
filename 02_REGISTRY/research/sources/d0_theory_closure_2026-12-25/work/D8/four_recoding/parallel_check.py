"""Exact verification of leading contractions and row elimination in FOUR_PARALLEL_RU.md."""

from sympy import I, Matrix, expand, symbols
from check_clean import answer, pair, r, wedge
from sympy import re, im


def leading(G, reduced=False):
    H = G.inv()
    a, d, g, n = G.diagonal()
    f, b, c = G[0, 1], G[0, 2], G[0, 3]
    x, y, z = G[1, 2], G[1, 3], G[2, 3]
    assert not reduced or (not x and not y and f != 0)
    s, Q = symbols("s Q", real=True)
    F = G[:, 0]
    m = H[0, 0]
    q = [0, 0, I * s, Q]
    alphas = [r[0], r[3] if reduced else r[1]]
    N = [[G[u, 1] * wedge(alpha, G[:, 1]) for u in range(4)] for alpha in alphas]
    for j in (2, 3):
        N.append([-G[u, j] * wedge(r[0], F + q[j] * G[:, j]) for u in range(4)])
    V = [answer(G, p)[0] for p in N]
    T = Matrix(4, 4, lambda j, k: expand(pair(G, N[j], V[k])))
    assert T == T.T
    for i, alpha in enumerate(alphas):
        for j, beta in enumerate(alphas):
            assert T[i, j] == d * alpha[1] * beta[1] - d**2 * alpha.dot(H * beta)
        for j in (2, 3):
            B = F[j] - 2 * f * G[1, j] / d + q[j] * (G[j, j] - 2 * G[1, j] ** 2 / d)
            assert expand(T[i, j] + d * B * alpha.dot(H * r[0])) == 0
    if not reduced:
        assert (
            T[:2, :2].det()
            == d**3 * (d * G.extract([2, 3], [2, 3]).det() - G[1:, 1:].det()) / G.det()
        )
    for j in (2, 3):
        for k in (2, 3):
            u = G[j, k] + m * (
                -a * G[j, k]
                + q[j] * (G[j, j] * F[k] - 2 * G[j, k] * F[j])
                + q[k] * (G[k, k] * F[j] - 2 * G[j, k] * F[k])
                + q[j] * q[k] * (G[j, j] * G[k, k] - 2 * G[j, k] ** 2)
            )
            assert expand(u - T[j, k]) == 0
    assert T[:2, :2].det() != 0
    S = expand(T[2:, 2:] - T[2:, :2] * T[:2, :2].inv() * T[:2, 2:])
    if m == 0:
        assert S[0, 0] == g
        return
    L = a - 1 / m
    A = expand(S[0, 0] / m)
    B = expand(S[1, 0] / m)
    assert expand(im(A) + 4 * s * x / d * (b * x + f * (g - 2 * x**2 / d))) == 0
    assert (
        expand(re(A) + L * g - (b - 2 * f * x / d) ** 2 - 4 * s**2 * (x**2 / d) * (g - x**2 / d))
        == 0
    )
    assert (
        expand(
            re(B)
            + L * z
            - Q * (n * b - 2 * z * c)
            - (b - 2 * f * x / d) * (c - 2 * f * y / d + Q * (n - 2 * y**2 / d))
        )
        == 0
    )
    assert (
        expand(
            im(B)
            - s
            * (
                g * c
                - 2 * z * b
                + Q * (g * n - 2 * z**2)
                + (g - 2 * x**2 / d) * (c - 2 * f * y / d + Q * (n - 2 * y**2 / d))
            )
        )
        == 0
    )


if __name__ == "__main__":
    leading(Matrix([[3, -1, 2, 1], [-1, -5, 3, -2], [2, 3, -2, 5], [1, -2, 5, -6]]))
    leading(Matrix([[3, -1, 2, 1], [-1, -5, 0, 0], [2, 0, -2, 5], [1, 0, 5, -6]]), True)
    leading(Matrix([[-1, 1, 0, 0], [1, -1, 1, 0], [0, 1, -1, 0], [0, 0, 0, -1]]))
    print("parallel: three exact tests including the reduced plane")
