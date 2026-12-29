"""Exact checks for FOUR_CLEAN_RU.md. Python 3, SymPy 1.14."""

from sympy import (
    Matrix,
    Rational as R,
    eye,
    zeros,
    diag,
    symbols,
    factor,
    resultant,
    expand,
)


r = eye(4).columnspace()


def wedge(a, b):
    return a * b.T - b * a.T


def coefficient(G, C, s, a, z):
    X = G * C * z
    H = C * G - G * C
    P = [
        wedge(r[i], X) - z[i] * H + a[i] * wedge(z[i] * s - s.dot(z) * r[i], G[:, i])
        for i in range(4)
    ]
    return P


def lower_first(G, P):
    return [sum((G[i, j] * P[j] for j in range(4)), zeros(4)) for i in range(4)]


def pair(G, A, B):
    J = G.inv()
    return sum(J[i, j] * (A[i].T * J * B[j] * J).trace() for i in range(4) for j in range(4))


def answer(G, N):
    J = G.inv()
    t = Matrix(
        [sum(J[i, j] * N[i][j, k] for i in range(4) for j in range(4)) / 2 for k in range(4)]
    )
    Alt = [Matrix(4, 4, lambda j, k: (N[i][j, k] + N[j][k, i] + N[k][i, j]) / 3) for i in range(4)]
    V = [wedge(G[:, i], t) - N[i] + R(3, 2) * Alt[i] for i in range(4)]
    return V, t, Alt


def exact_identities():
    E = Matrix([[1, 0, 1, 2], [1, 1, 0, -1], [0, 1, 1, 0], [1, -1, 1, 1]])
    G = E.T * diag(1, -1, -1, -1) * E
    assert G.det() != 0
    J = G.inv()
    C = diag(R(3, 5), -R(3, 5), R(5, 13), R(7, 25))
    s = Matrix([R(4, 5), -R(4, 5), R(12, 13), -R(24, 25)])
    a = Matrix([(1 - C[i, i]) / (2 * s[i]) for i in range(4)])
    z = Matrix([1, -3, -5, 2])
    X = G * C * z
    H = C * G - G * C
    N = lower_first(G, coefficient(G, C, s, a, z))
    V, t, Alt = answer(G, N)
    for i in range(4):
        for j in range(4):
            for k in range(4):
                assert V[j][k, i] + V[k][i, j] + G[i, j] * t[k] - G[i, k] * t[j] == N[i][j, k]
        F = sum(
            (
                G[i, ell] * a[ell] * wedge(z[ell] * s - s.dot(z) * r[ell], G[:, ell])
                for ell in range(4)
            ),
            zeros(4),
        )
        assert (
            2 * V[i] == 2 * wedge(G[:, i], t - X) + wedge(G * z, H.T[:, i]) + (G * z)[i] * H - 2 * F
        )
    assert pair(G, N, V) == 4 * t.dot(J * t) - pair(G, N, N) + R(3, 2) * pair(G, Alt, Alt)
    P = coefficient(G, C, s, a, z)
    for i in range(4):
        for j in range(4):
            for k in range(j):
                V0 = wedge(r[j], r[k])
                L = V0 * G
                v = sum(
                    C[h, h] * (L[i, h] * z[h] - L[h, h] * z[i])
                    + a[i] * s[h] * (L[h, i] * z[i] - L[i, i] * z[h])
                    for h in range(4)
                )
                assert v == (P[i].T * V0).trace() / 2
    print("Eq. (1)-(2), full 4D mixed and angular blocks, exact non-diagonal check")


def diagonal_pair():
    G = diag(*symbols("g1 g2 g3 g4", nonzero=True))
    u, v, S, T, x, y = symbols("u v S T x y", nonzero=True)
    C = diag(1 - 2 * u, 1 - 2 * v, 1, 1)
    s = Matrix([S, T, 0, 0])
    a = Matrix([u / S, v / T, 0, 0])
    z = G.inv() * Matrix([x * S, y * T, 0, 0])
    N = lower_first(G, coefficient(G, C, s, a, z))
    V, _, _ = answer(G, N)
    l0, l1 = S**2 / G[0, 0], T**2 / G[1, 1]
    Q = Matrix(
        [
            [-3 * l0 * C[0, 0] ** 2 + l1 * u**2, l0 * C[0, 0] * v + l1 * C[1, 1] * u],
            [l0 * C[0, 0] * v + l1 * C[1, 1] * u, -3 * l1 * C[1, 1] ** 2 + l0 * v**2],
        ]
    )
    assert expand(pair(G, N, V) + Matrix([x, y]).dot(Q * Matrix([x, y]))) == 0
    print("Sec. 6, diagonal two-axis Schur formula, symbolic")


def poles():
    d, b, f, x, y, q, p, X, Y = symbols("d b f x y q p X Y")
    D = Matrix([[d, b], [b, f]])
    a = Matrix([d, f])
    M = a * a.T - 2 * D.multiply_elementwise(D)
    assert factor(M.det() - 4 * b * b * D.det()) == 0
    H = Matrix([[1 / d, -b / (d * f - 2 * b**2)], [-b / (d * f - 2 * b**2), 1 / f]])
    det = factor((H - D.inv()).det())
    print("Sec. 6.1, determinant of the rank-one correction", det)
    assert factor(
        det * (d * f) * (d * f - 2 * b * b) ** 2 * D.det() / (b**4 * (d * f - 4 * b * b))
    ).is_number
    n = Matrix([x, 1])
    P = Matrix([p, q])
    V = Matrix([X, Y])
    u = Matrix([-p * (M * n)[0], q * (M * n)[1]])
    W = a.dot(n) * D - 2 * D * diag(*n) * D
    R0 = resultant(n.dot(M * n), (diag(*n) * u).dot(W * V), x)
    assert factor(R0 + 16 * d**2 * b**4 * f**2 * D.det() ** 2 * P.dot(D * P) * V.dot(D * V)) == 0
    print("Eq. (10), symbolic, general diagonal units")


def null_residue():
    D = Matrix([[-1, R(1, 3)], [R(1, 3), -1]])
    d = Matrix([-1, -1])
    B = Matrix([[2, 1], [-1, 3]])
    K = diag(1, -R(16, 9))
    G = D.row_join(D * B).col_join((B.T * D).row_join(K + B.T * D * B))
    H = G.inv()
    s = Matrix([0, 0, R(3, 5), R(4, 5)])
    C = diag(-1, -1, R(4, 5), -R(3, 5))
    a = Matrix([0, 0, R(1, 6), 1])
    assert s.dot(H * s) == 0
    p = (H * s)[:2, :]
    w = H * s
    w[:2, 0] = zeros(2, 1)
    U = (G * C * H * s)[:2, :]
    L = Matrix([d[i] * (p.dot(U) - s.dot(C * w) / 2) - 2 * (D * p)[i] * U[i] for i in range(2)])
    P = coefficient(G, C, s, a, w)
    xi = Matrix([2, -3])
    u = Matrix([3, 4])
    z1 = Matrix.vstack(diag(*u) * xi, zeros(2, 1))
    P1 = coefficient(G, C, s, a, z1)
    mix = 0
    for i in range(2):
        N = [G[k, i] * wedge(s, G[:, i]) for k in range(4)]
        V, _, _ = answer(G, N)
        assert pair(G, lower_first(G, P), V) == L[i]
        mix += xi[i] * pair(G, lower_first(G, P1), V)
    W = xi.dot(d) * D - 2 * D * diag(*xi) * D
    assert mix == z1[:2, :].dot(W * (-D.inv() * U))
    print("Sec. 6.2, null-residue mixed and first-order tensors, exact non-diagonal check")


if __name__ == "__main__":
    exact_identities()
    diagonal_pair()
    poles()
    null_residue()


def regular_residue():
    # Basis r1,r2,w,n, w=r3-r4, n=r3+r4, C_11=C_12=0.
    G0 = Matrix(
        [
            [-1, R(1, 3), R(1, 7), 2],
            [R(1, 3), -1, -R(2, 21), -1],
            [R(1, 7), -R(2, 21), R(5, 49), 1],
            [2, -1, 1, -100],
        ]
    )
    B = Matrix.hstack(r[0], r[1], r[2] - r[3], r[2] + r[3])
    G = B.inv().T * G0 * B.inv()
    H = G.inv()
    s = Matrix([0, 0, R(4, 5), R(4, 5)])
    c = R(3, 5)
    C = diag(-1, -1, c, c)
    a = Matrix([0, 0, R(1, 4), R(1, 4)])
    w = r[2] - r[3]
    q = s.dot(H * s)
    assert q < 0
    Hs = H - (H * s) * (H * s).T / q
    v = Hs[:, 0]
    assert v == -r[0] - R(3, 7) * r[1] + w
    E = G * v
    beta = G * w
    P = coefficient(G, C, s, a, w)
    N = [-G[k, 0] * wedge(E, G[:, 0]) for k in range(4)]
    V, _, _ = answer(G, N)
    assert pair(G, lower_first(G, P), V) == -(1 + c) * beta[0] / 2
    print("Sec. 6.1, regular non-diagonal polarization at C_11=C_12=0")


if __name__ == "__main__":
    regular_residue()
