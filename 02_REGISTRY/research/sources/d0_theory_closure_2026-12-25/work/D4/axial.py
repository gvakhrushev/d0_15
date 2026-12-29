"""Д4. Только пассивное ребро. Тождества для 27 строк и оценки на осях."""

from itertools import product
import sympy as sp
from two_curls import G, H, cols, rows, rank, tr, angle, rat


def kfull(t, g=G):
    t = list(t) + [sp.S.Zero]
    c = [1 / (1 + u * u) for u in t]
    s = [2 * u * b for u, b in zip(t, c)]
    h = H(g, s, c, t)
    M = h.extract(rows, cols)
    M = M.col_join(sp.eye(25)[15:21, :])
    return sp.Matrix.hstack(*M.nullspace())


def from_z(t, Z, g=G):
    s = sp.Matrix([2 * p / (1 + p * p) for p in t])
    c = sp.Matrix([1 / (1 + p * p) for p in t])
    D = sp.ones(3, 1) - c
    cZ = c.multiply_elementwise(Z)
    a = g[:3, 3] / g[3, 3]
    d = Z.multiply_elementwise(a)
    U = (
        -Z * (D.multiply_elementwise(a)).T
        - (d.multiply_elementwise(sp.Matrix(t))) * s.T / 4
        + sp.eye(3) * d.dot(D) / 2
    )
    v = sp.Matrix([0, -cZ[2], cZ[1]]) / (2 * s[0])
    ans = []
    for i in range(3):
        p = v[i] * s
        P = sp.Matrix.hstack(*[p.cross(sp.eye(3)[:, j]) for j in range(3)])
        mixed = U[:, i] - P * a
        w = [P[0, 1], P[0, 2], mixed[0], P[1, 2], mixed[1], mixed[2]]
        ans.extend(w if i else [mixed[0], mixed[1], mixed[2]])
    return sp.Matrix([*ans, *([0] * 6), *Z, -a.dot(cZ)])


def verify(t, g=G):
    v = kfull(t, g)
    assert v.cols == rank(v[21:24, :])
    for j in range(v.cols):
        k = from_z(t, v[21:24, j], g)
        assert k == v[:, j], k - v[:, j]
    return v


def verify_U():
    g0 = sp.symbols("a:3")
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % (min(i, j), max(i, j))))
    g[3, 3] = 1
    for i in range(3):
        g[i, 3] = g[3, i] = g0[i]
    s0 = [*sp.symbols("s:3"), 0]
    c0 = [*sp.symbols("c:3"), 1]
    t0 = [*sp.symbols("t:3"), 0]
    M = H(g, s0, c0, t0)
    Bi = rows[17:]
    Ly = M.extract(Bi, Bi)
    By = M.extract(Bi, [41, 42, 43])
    assert abs(Ly.det()) == 768
    z = sp.Matrix(sp.symbols("z:3"))
    d = sp.ones(3, 1) - sp.Matrix(c0[:3])
    a = sp.Matrix(g0)
    A = a.multiply_elementwise(z)
    s = sp.Matrix(s0[:3])
    U = (
        -z * a.multiply_elementwise(d).T
        - A.multiply_elementwise(sp.Matrix(t0[:3])) * s.T / 4
    )
    U += sp.eye(3) * A.dot(d) / 2
    eq = Ly * sp.Matrix([*U.T, -a.dot(z) + A.dot(d)]) + By * z
    for i in range(3):
        eq[4 * i] += g0[i] * t0[i] * s.dot(z) / 2
    for e in eq:
        assert sp.expand(e.subs({c0[i]: 1 - s0[i] * t0[i] / 2 for i in range(3)})) == 0
    for i in range(3):
        for j in range(3):
            P = sp.zeros(3)
            P[j, (j + 1) % 3] = 1
            P[(j + 1) % 3, j] = -1
            u = -P * a
            v = [P[0, 1], P[0, 2], u[0], P[1, 2], u[1], u[2]]
            assert (
                (M.extract(Bi, range(17 + 6 * i, 23 + 6 * i)) * sp.Matrix(v))
                .applyfunc(sp.expand)
                .is_zero_matrix
            )
    print("boost block: all shift coefficients, pure rotations, determinant 768")


def full():
    t = [rat(1, 3), rat(1, 5), rat(1, 7)]
    n = sp.S.Zero
    b = [verify(list(map(angle, t)))[:15, :]]
    for q in product(*[(u, -1 / u) for u in t]):
        b.append(tr(q)[:15, :15] * verify(q)[:15, :])
    J = sp.Matrix.hstack(*b)
    r = J.T.rref()[1]
    assert J.shape == (15, 9) and len(r) == 9
    print(
        "torus rank", len(r), "rows", r, "minor", J[list(r), :].det(method="domain-ge")
    )
    for t0 in [
        [t[0], t[0], t[2]],
        [t[0], n, t[2]],
        [t[0]] * 3,
        [t[0], n, n],
        [t[0], t[0], n],
    ]:
        verify(t0)
    bad = G.copy()
    bad[0, 3] = bad[3, 0] = 0
    assert verify([t[0], n, n], bad)[:3, :].is_zero_matrix
    print("wrong zero shift hides the longitudinal edge on the first axis")


x, y, z, A, B = sp.symbols("x y z A B")
g = sp.symbols("g:3")


def distinct():
    D = (x * x - y * y) * (x * x - z * z) * (y * y - z * z)
    for u in (1, 3):
        parent = sp.Matrix(
            [
                *[z * z * (x * x - y * y) * v for v in (x, y, z)],
                *[y * y * (x * x - z * z) * v for v in (x, y, z)],
            ]
        )
        cols = [parent]
        for ss in product((-1, 1), repeat=3):
            if sp.prod(ss[:u]) < 0:
                continue
            a, b, c = [s * v for s, v in zip(ss, (x, y, z))]
            cols.append(
                sp.Matrix(
                    [
                        *[y * z * (1 + c) * (a - b) * s for s in ss],
                        *[y * z * (1 + b) * (a - c) * s for s in ss],
                    ]
                )
            )
        M = sp.Matrix.hstack(*cols)

        def minor(i):
            return sp.cancel(
                M[[j for j in range(6) if i != j], :].det(method="domain-ge")
                / (16 * y**4 * z**4 * D)
            )

        if u == 1:
            assert sp.factor(minor(1) - y * (x + 1) * (x * x - z * z)) == 0
        else:
            assert (
                sp.factor(minor(1) + (x * x - z * z) * (y * y - 1) * (x * z - y)) == 0
            )
            assert (
                sp.factor(minor(5) - (x * x - y * y) * (z * z - 1) * (x * y - z)) == 0
            )
    print("plane minors for distinct cosines: 1 + 2 polynomials")


def phys(s, c, Z):
    s = sp.Matrix(s)
    c = sp.Matrix(c)
    Z = sp.Matrix(Z)
    D = sp.ones(3, 1) - c
    cZ = c.multiply_elementwise(Z)
    P = [-cZ[2] * s / (2 * s[0]), cZ[1] * s / (2 * s[0])]
    ZZ = Z.multiply_elementwise(sp.Matrix(g))
    U = (
        -Z * (D.multiply_elementwise(sp.Matrix(g))).T
        - sp.Matrix([ZZ[i] * s[i] / (2 * c[i]) for i in range(3)]) * s.T / 4
        + sp.eye(3) * ZZ.dot(D) / 2
    )
    return sp.Matrix([*P[0], *P[1], *U.T])


def eqpm():
    def ww(x, z, A, B, Z):
        return phys([A, A, B], [(1 + x) / 2, (1 + x) / 2, (1 + z) / 2], Z)

    Z = [1, -1, 0]
    m = [ww(2 * x * x - 1, 2 * z * z - 1, 2 * A * x, 2 * B * z, Z)]
    for i, j in product((1, -1), repeat=2):
        w = ww(i * x, j * z, i * A, j * B, Z)
        m.append(sp.diag(*([i * x] * 3 + [j * z] * 3 + [i * x] * 6 + [j * z] * 3)) * w)
    L = sp.Matrix.hstack(*m)
    return L.applyfunc(
        lambda e: sp.factor(sp.cancel(e).subs({A**2: 1 - x**2, B**2: 1 - z**2}))
    )


def linev(j):
    zs = (
        [[0, 1, 0], [0, 0, 1]]
        if j == 1
        else [[1, -1, 0], [0, 0, 1]]
        if j == 2
        else [[1, -1, 0], [1, 0, -1]]
    )

    def b(u):
        c = [(1 + u) / 2] * j + [sp.S.One] * (3 - j)
        s = [A] * j + [sp.S.Zero] * (3 - j)
        mm = sp.Matrix.hstack(*[phys(s, c, v) for v in zs]).applyfunc(
            lambda e: sp.factor(sp.cancel(e).subs({A**2: 1 - u**2}))
        )
        return mm

    def d(k):
        return sp.diag(
            *(
                [k if j >= 2 else 1] * 3
                + [k if j == 3 else 1] * 3
                + [k] * (3 * j)
                + [1] * (9 - 3 * j)
            )
        )

    M = sp.Matrix.hstack(b(2 * x * x - 1), -d(x) * b(x), -d(-x) * b(-x))
    return M.applyfunc(sp.factor)


def check_projection():
    # Start from (4) itself. Recompute the two rotation blocks of every column of §3.1.
    S = sp.symbols("S:3")
    scale = sp.diag(
        *(
            [S[2] * S[0] * z / S[i] for i in range(3)]
            + [S[1] * S[0] * y / S[i] for i in range(3)]
        )
    )

    def one(ss, cc):
        Z = [(cc[(i + 1) % 3] - cc[(i + 2) % 3]) / ss[i] for i in range(3)]
        return scale * phys(ss, cc, Z)[:6, :]

    k = one([2 * p * t for p, t in zip(S, (x, y, z))], [x * x, y * y, z * z])
    parent = sp.Matrix(
        [
            *[z * z * (x * x - y * y) * v for v in (x, y, z)],
            *[y * y * (x * x - z * z) * v for v in (x, y, z)],
        ]
    )
    assert (parent + 4 * x * k).applyfunc(sp.cancel).is_zero_matrix
    for ss in product((-1, 1), repeat=3):
        a, b, c = [v * t for v, t in zip(ss, (x, y, z))]
        w = one([v * t for v, t in zip(ss, S)], [(1 + t) / 2 for t in (a, b, c)])
        w = sp.diag(*([b] * 3 + [c] * 3)) * w
        ref = sp.Matrix(
            [
                *[y * z * (1 + c) * (a - b) * v for v in ss],
                *[y * z * (1 + b) * (a - c) * v for v in ss],
            ]
        )
        assert (ref + 8 * sp.prod(ss) * w).applyfunc(sp.cancel).is_zero_matrix
    print("two rotation blocks from (4): parent and eight children")


def exceptional():
    M = eqpm()
    v = [3, 5, 6, 12, 14]
    det = M[v, :].det(method="domain-ge")
    a, b, c = g
    assert (
        sp.factor(
            det + B * c * x * z**3 * (a - b) * (2 * a + b) * (x * x - z * z) / (8 * A)
        )
        == 0
    )
    print("plane with repeated cosine: exact factor x^2-z^2")
    minors = [
        ([0, 3, 7, 8], [0, 1, 2, 3], a**2 * (x - 1) ** 2 * (x + 2) ** 2 / 16),
        (
            [0, 3, 6, 8, 14],
            [0, 1, 2, 3, 4],
            3
            * a
            * x**2
            * (a - b)
            * (2 * a + b)
            * (x - 1) ** 2
            * (x + 1)
            * (2 * x + 1)
            / 64,
        ),
        (
            [0, 3, 6, 7],
            [0, 1, 2, 3],
            x**2 * (2 * a + b) * (2 * a + c) * (x - 1) ** 2 * (2 * x + 1) ** 2 / 64,
        ),
    ]
    for j, (r, v, f) in enumerate(minors, 1):
        m = linev(j)
        assert sp.factor(m.extract(r, v).det(method="domain-ge") - f) == 0
        identity = sp.eye(2)
        Z = identity if j != 2 else identity[:, 1]
        e, o = (1, (2 - x * x) / x) if j == 1 else (2 - x**-2, 1 / x)
        null = sp.Matrix.vstack(Z, (e + o) * Z / 2, (e - o) * Z / 2)
        assert (m * null).applyfunc(sp.factor).is_zero_matrix
        if j == 1:
            assert sp.cancel((e - x * o) / 2 + (1 - x * x) / 2) == 0
            assert sp.cancel((x * o - x * x * e) / 2 - (1 - x * x)) == 0
        else:
            assert (e - o).subs(x, rat(1, 2)) / 2 == -2
        print("active coordinates", j, "rank", len(r), "even", e, "odd", o)


def axis():
    # Even part about one old site. The test does not assume periodicity.
    v = [sp.S.One]
    for n in range(1, 12):
        y = [-v[0] / 2, v[0]]
        for u in v[1:]:
            y.extend([-u / 2, 2 * u - y[-1]])
        v = y
        assert v[-1] == (3 * 2**n + 2 * rat(-1, 2) ** n) / 5
    print("axis through depth", n, "last coefficient", v[-1])


if __name__ == "__main__":
    verify_U()
    full()
    distinct()
    check_projection()
    exceptional()
    axis()
