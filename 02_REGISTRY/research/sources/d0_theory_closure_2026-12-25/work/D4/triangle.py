"""Exact controls for TRIANGLE_RU via the original compact matrix of C2."""

from cycles import compact, sch, sp, Wsplit, pairs, wedge


def control(G, theta):
    s = sp.Matrix([2 * r / (1 + r * r) for r in theta])
    d = sp.diag(*[1 / (1 + r * r) for r in theta])
    P = sp.eye(4) - d
    x = [2 * d[i, i] - 1 for i in range(4)]
    a = sp.Matrix(theta) / 2
    M = compact(G, s, list(d.diagonal()), theta)
    W, _, _ = sch(G, s, list(d.diagonal()), theta)
    H = G.inv()
    p = H * s
    q = s.dot(p)
    v = H * P * s
    w = P * p - v
    V = sp.Matrix.vstack(s.T, s.T * d).nullspace()
    U = sp.Matrix.hstack(*V)
    R = G * sp.diag(*x) - sp.diag(*x) * G
    N = sp.Matrix.hstack(*s.T.nullspace())
    GN = N.T * G * N
    b2 = -sp.trace((GN.inv() * N.T * R * N) ** 2) / 2
    QT = 3 * d * G * d + 4 * G * (d * d - d) - b2 * G
    QT = (QT + QT.T) / 2

    for z in sp.eye(4).columnspace():
        A0 = (M[:16, 41:] * z).reshape(4, 4)
        B = wedge(d * z, p) - s.dot(z) * (d * H - H * d)
        assert B == A0.T * H - H * A0
        assert (M[:16, 17:41] * W * z).reshape(4, 4).T * H - H * (
            M[:16, 17:41] * W * z
        ).reshape(4, 4) == -B

    for z in V:
        Arow = (M[:16, 17:41] * W * z + M[:16, 41:] * z).reshape(4, 4)
        Mz = (
            q * sp.diag(*[a[i] * z[i] for i in range(4)])
            - p * (P * z).T
            - P * z * p.T
            + w * z.T
            + z * w.T
        )
        assert -H * Arow == Mz
    r = M[:41, :41]
    reduced = r.gauss_jordan_solve(-M[:41, 41:] * U)[0]
    Q = U.T * M[41:, :41] * reduced
    assert Q == (U.T * QT * U) / 4
    e = sp.eye(4)[:, 3]
    angles = W * e
    for n, (i, j) in enumerate(pairs):
        if j < 3:
            assert 4 * angles[18 + n] == G[3, 3] * H[i, j] * (x[j] - x[i])
    return len(V)


def rotating():
    b = sp.symbols("b")
    H = sp.diag(-sp.eye(3) + b * sp.ones(3), 1)
    G = H.inv().applyfunc(sp.factor)
    z = sp.eye(4)[:, 3]
    c, S = sp.symbols("c S")
    a = sp.sqrt(3) / 2
    x = sp.Matrix([c, -c / 2 - a * S, -c / 2 + a * S, 1])
    s = sp.Matrix([S, -S / 2 + a * c, -S / 2 - a * c, 0])
    d = [(1 + v) / 2 for v in x]
    t = sp.Matrix([si / (1 + xi) for si, xi in zip(s, x)])
    V = Wsplit(G, x, s, t, z)
    M = compact(G, s, d, t)
    invec = sp.Matrix([0] * 17 + [w[i, j] for w in V for i, j in pairs] + list(z))
    r = M * invec

    assert all(sp.cancel(ri) == 0 for ri in r[:44, :])
    residual = sp.factor(sp.cancel(r[44]).subs(S**2, 1 - c**2))
    assert sp.cancel(residual - 3 * (3 * b**2 + 6 * b - 2) / (8 * (3 * b - 1))) == 0
    print("All phases, C2 residual at 45:", residual)
    print("Two roots, both give an admissible H:", sp.solve(residual, b))

    def direction(y):
        return sp.Matrix([y[j] - y[i] for i, j in pairs if j < 3])

    w = direction(x)
    new = direction(x.applyfunc(lambda t: 2 * t**2 - 1))
    cross = w[0] * new[1] - w[1] * new[0]
    prod = (x[1] - x[0]) * (x[2] - x[0]) * (x[2] - x[1])
    assert sp.expand(cross - 2 * prod) == 0
    assert direction(-x) == -w
    print("Old vs child passive angle: minor =", sp.factor(cross))
    assert cross.subs({c: sp.Rational(3, 5), S: sp.Rational(4, 5)}) != 0


if __name__ == "__main__":
    count = 0
    for G in [
        sp.Matrix([[-3, 1, -1, 1], [1, -4, 1, -1], [-1, 1, -4, 2], [1, -1, 2, 1]]),
        sp.Matrix([[2, 0, 1, 3], [0, -2, 0, 0], [1, 0, -1, 1], [3, 0, 1, 1]]),
        sp.diag(-2, -3, -5, 2),
    ]:
        assert G[3, 3] > 0 and (-G.inv()[:3, :3]).is_positive_definite
        for theta in [
            ["1/3", "2/5", "1/7", 0],
            ["1/2", 0, "-1/3", 0],
            ["3/5", "3/5", "3/5", 0],
            [0, 0, "2/9", 0],
        ]:
            count += control(G, list(map(sp.Rational, theta)))
    print(
        "Noether, M_z, reduced bilinear form and passive angle: 12 metrics/phases,",
        count,
        "transverse basis vectors",
    )
    rotating()
