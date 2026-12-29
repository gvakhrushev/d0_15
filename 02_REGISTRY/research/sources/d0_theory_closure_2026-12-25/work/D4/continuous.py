"""Д4. Смешанная строка ровно на 2-струях. Независимые расчёты кривизны и потока."""

from random import Random

import sympy as sp


def frame(seed):
    # E and its stationary 1- and 2-jets at one point. No field equations.
    rng = Random(seed)

    def coeff():
        M = sp.Matrix(4, 4, lambda i, j: rng.randint(-2, 2) if j != 3 or i == 3 else 0)
        return M

    E = sp.Matrix([[1, 0, 0, 0], [1, 2, 0, 0], [-1, 1, 3, 0], [2 * seed, 1, -2, 2]])
    if seed in (0, 1):
        E[3, :] = sp.Matrix([[seed, 0, 0, 2]])
    dE = [coeff() for _ in range(3)] + [sp.zeros(4)]
    d2E = [[sp.zeros(4) for _ in range(4)] for _ in range(4)]
    for i in range(3):
        for j in range(i + 1):
            d2E[i][j] = d2E[j][i] = coeff()
    return E, dE, d2E


def mixed(seed):
    E, dE, d2E = frame(seed)
    eta = sp.diag(-1, -1, -1, 1)

    def pair(X, Y):
        return X.T * eta * Y

    g = pair(E, E)
    inv = g.inv()
    axes = range(4)

    def sym(A):
        return A + A.T

    d = [sym(pair(X, E)) for X in dE]
    d2 = [[sym(pair(d2E[i][j], E) + pair(dE[i], dE[j])) for j in axes] for i in axes]
    di = [-inv * X * inv for X in d]
    B = sp.Matrix(4, 4, lambda i, j: sp.trace(E.inv() * dE[i]) if i == j else 0)

    def lower(T):
        return [
            sp.Matrix(4, 4, lambda i, j: (T[i][k, j] + T[j][k, i] - T[k][i, j]) / 2)
            for k in axes
        ]

    C = lower(d)
    D = [lower(X) for X in d2]

    def raise_index(A, c):
        return [sum((A[k, m] * c[m] for m in axes), start=sp.zeros(4)) for k in axes]

    G = raise_index(inv, C)
    DG = []
    for r in axes:
        D0 = raise_index(di[r], C)
        D1 = raise_index(inv, D[r])
        DG.append([D0[k] + D1[k] for k in axes])
    Ric = sp.Matrix(
        4,
        4,
        lambda i, j: sum(
            DG[k][k][i, j]
            - DG[j][k][i, k]
            + sum(G[k][k, r] * G[r][i, j] - G[k][j, r] * G[r][i, k] for r in axes)
            for k in axes
        ),
    )
    assert Ric.is_symmetric()

    def ext(T):
        return sp.Matrix(4, 4, lambda i, j: T[i][j, 3] - T[j][i, 3])

    F = ext(d)
    U = inv * F * inv
    dU = [X * F * inv + inv * F * X + inv * ext(d2[i]) * inv for i, X in enumerate(di)]
    div = sp.Matrix([sum(dU[i][i, j] + B[i, i] * U[i, j] for i in axes) for j in axes])
    assert div == -2 * inv * Ric[:, 3]
    rho = E[3, 3]
    S = E[:3, :3]
    gamma = S.T * S
    gi = gamma.inv()
    beta = E[3, :3] / rho

    def db(X):
        return (X[3, :3] - X[3, 3] * beta) / rho

    def alt(V):
        J = sp.Matrix.vstack(*V)
        return J - J.T

    d_beta = alt([db(dE[i]) for i in range(3)])
    flux = rho**3 * S.det() * gi * d_beta * gi
    assert flux == E.det() * U[:3, :3]
    spatial = sp.zeros(1, 3)
    for i in range(3):
        dp = dE[i][3, 3]
        ds = dE[i][:3, :3]
        dg = sym(ds.T * S)
        dg_i = -gi * dg * gi
        df = alt(
            [
                db(d2E[i][j]) - (dp * db(dE[j]) + dE[j][3, 3] * db(dE[i])) / rho
                for j in range(3)
            ]
        )
        flux_i = (3 * dp / rho + sp.trace(S.inv() * ds)) * flux + rho**3 * S.det() * (
            dg_i * d_beta * gi + gi * df * gi + gi * d_beta * dg_i
        )
        spatial += flux_i[i, :]
    assert spatial.T == E.det() * div[:3, :]
    wrong = spatial - sum(
        (dE[i][3, 3] * flux[i, :] / rho for i in range(3)), start=sp.zeros(1, 3)
    )
    # An extra power of rho cannot be omitted even if the central values agree.
    lam = sp.Matrix([[3, -1, 2, 0]])
    theta = g[:, 3]
    delta = theta * lam + lam.T * theta.T
    assert sp.trace(inv * delta) == 0
    assert sp.trace(inv * delta * inv * Ric) == 2 * (lam * inv * Ric[:, 3])[0]
    assert (inv * delta * inv)[:3, :3] == sp.zeros(3)
    return wrong != spatial, inv[3, 3], bool(spatial != sp.zeros(1, 3))


def main():
    data = [mixed(i) for i in range(-4, 5)]
    assert min(int(a) for a, b, c in data) == 1
    assert all(c for a, b, c in data)
    assert set(sp.sign(b) for a, b, c in data) == {-1, 0, 1}
    print(
        len(data),
        "stationary jets: all four divergences and mixed variations, nonzero spatial current",
    )
    print("incorrect lapse power rejected:", sum(int(a) for a, b, c in data))
    print("inverse tt:", *(b for a, b, c in data))
    print("weak matter term zero; trace zero")


if __name__ == "__main__":
    main()
