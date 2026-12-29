"""Exact cross-check of the angular conventions of FOUR_RANK_RU and FOUR_CLEAN_RU.
Build (6) RESONANCE_RU independently, then eliminate by ordinary rational matrices.
This verifies normalizations on fixed inputs, not a rank argument by sampling.
Run python3 -B check_four_symbols.py with SymPy.
"""

from itertools import combinations, product
from sympy import Matrix as M, Rational as Q, eye, diag, zeros, symbols, hessian
from check_four_torus import schur, wedge

D4 = range(4)
unit = eye(4).columnspace()
IJ = list(combinations(D4, 2))
angles = [wedge(unit[i], unit[j]) for i, j in IJ]


def symbol(G, r):
    d = diag(*[1 / (1 + Q(t) ** 2) for t in r])
    C = 2 * d - eye(4)
    s = 2 * d * M(r)
    a = M(r) / 2
    w = symbols("w:45")
    B = M(4, 4, w[:16])
    X = [sum((w[16 + 6 * i + j] * A for j, A in enumerate(angles)), zeros(4)) for i in D4]
    V = [x * G for x in X]
    psi = w[40]
    z = M(w[41:])
    cost = 0
    for i, j in product(D4, repeat=2):
        cost += (V[i] * X[j] - V[j] * X[i])[i, j]
        cost += 2 * s[i] * (B.trace() * X[j] - B * X[j] - X[j] * B.T)[i, j]
        cost += C[i, i] * (V[j][j, i] * z[i] - V[j][i, i] * z[j])
        cost += a[j] * s[i] * (V[j][i, j] * z[j] - V[j][j, j] * z[i])
    cost += (
        -s.dot(B * d * z) + (B * d).trace() * s.dot(z) + psi * s.dot((d.trace() * eye(4) - d) * z)
    )
    return hessian(cost, w), d, C, s, a


def col(X):
    return M([A[i, j] for A in X for i, j in IJ])


def mats(v):
    return [sum((v[6 * ell + j] * A for j, A in enumerate(angles)), zeros(4)) for ell in D4]


def check(G, r):
    J, D, C, s, a = symbol(G, r)
    H = G.inv()
    P = eye(4) - D
    p = H * s
    q = s.dot(p)
    w = P * p - H * P * s
    T = J[16:40, 16:40]
    response = -T.inv() * J[16:40, 41:]
    Q0 = J[41:, 16:40] * response
    _, _, R, _, p0, L, S1, pair = schur(G, s, P)
    assert 4 * Q0 == M([[pair(S1(x), S1(y)) for y in unit] for x in unit])
    for ell, z in enumerate(unit):
        X = mats(response[:, ell])
        V = [2 * G * x * G for x in X]
        tau = M([sum(H[i, j] * V[i][j, k] for i, j in product(D4, repeat=2)) for k in D4])
        Z = [
            wedge(e, G * C * z) + z[i] * R + a[i] * wedge(z[i] * s - s.dot(z) * e, G * e)
            for i, e in enumerate(unit)
        ]
        for k in D4:
            assert 2 * tau[k] == -sum(Z[j][k, j] for j in D4)
        for i, j, k in product(D4, repeat=3):
            assert V[j][k, i] + V[k][i, j] + G[i, j] * tau[k] - G[i, k] * tau[j] == sum(
                G[i, m] * Z[m][j, k] for m in D4
            )
    Zs = M.hstack(s, D * s).T.nullspace()

    def ang(b):
        return col([-H * wedge(b[:, i], s) * H / 2 for i in D4])

    for i in D4:
        for j in range(i + 1):
            b = unit[i] * unit[j].T + unit[j] * unit[i].T
            beta = M(list(H * b / 2))
            assert T * ang(b) + J[16:40, :16] * beta == zeros(24, 1)
            assert beta.dot(J[:16, 16:40] * ang(2 * G)) == 2 * ((q * H - p * p.T) * b).trace()
            for z in Zs:
                Mz = (
                    q * diag(*[a[ell] * z[ell] for ell in D4])
                    - p * (P * z).T
                    - (P * z) * p.T
                    + w * z.T
                    + z * w.T
                )
                assert (
                    beta.dot((J[:16, 41:] + J[:16, 16:40] * response) * z) == (Mz * b).trace() / 2
                )
    if q:
        A = J[:40, :40]
        piv = A.rref()[1]
        assert len(piv) == 30
        B = J.extract(piv, range(41, 45))
        Y = M.hstack(*Zs)
        V = M.hstack(*s.T.nullspace())
        W = (V.T * G * V).inv() * V.T * R * V
        U = G * (D * D - D)
        Z = 3 * D * G * D + 2 * (U + U.T) + (W * W).trace() * G / 2
        assert -4 * Y.T * B.T * A.extract(piv, piv).inv() * B * Y == Y.T * Z * Y
    if not any(r[1:]):
        v = P[0, 0]
        e = unit[0]
        assert Q0[1:, 1:] == (Q(3, 4) - v * v * (G[0, 0] * H[0, 0] - 1)) * G[1:, 1:]
        for k in range(1, 4):
            z = unit[k]
            assert (
                4 * mats(response * z)[0] * G * e
                == (1 + 2 * v) * G[0, k] * e - G[0, 0] * z - 2 * v * G[0, 0] * G[0, k] * H * e
            )
    if not any(r[2:]):
        from check_four_rank import critical

        n = (D.trace() * eye(4) - D) * s
        observed = critical(
            G.tolist(), H.tolist(), list(P.diagonal()), (a * s.T).tolist(), list(n), Q(1, 2)
        )
        expected = -M.vstack(M.hstack(4 * Q0, n), M.hstack(n.T, zeros(1))).det() / G.det()
        assert observed == expected
    print("Exact angular, metric and Schur identities", r, "q=", q, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE")
    E = M([[2, 1, 0, 1], [0, 1, -1, 1], [1, 0, 2, 1], [0, 2, 1, 1]])
    G = E.T * diag(1, -1, -1, -1) * E
    check(G, [Q(2, 3), 0, 0, 0])
    check(G, [1, -2, 0, 0])
    check(G, [Q(2, 5), Q(1, 2), -1, 3])
    check(M([[-2, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]), [Q(2, 3), 0, 0, 0])
