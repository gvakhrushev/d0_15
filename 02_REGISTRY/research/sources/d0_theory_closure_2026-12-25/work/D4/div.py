"""Д4. Две части символа и примеры для условия на три дивергенции."""

from itertools import combinations, product

import sympy as sp
from two_curls import G, H, rank, rat


def flatten(m):
    return sp.Matrix([m[i, j] for i, j in combinations(range(4), 2)])


def skew(x):
    a, b, c = x
    return sp.Matrix([[0, -c, b], [c, 0, -a], [-b, a, 0]])


def restriction():
    u, v, w = sp.symbols("u v w")
    g = sp.diag(-1, u, v, w)
    a, b, d, e, f, last = sp.symbols("a b d e f l")
    L = sp.Matrix([[a, d, e], [d, b, f], [e, f, last]])
    V = sp.Matrix.vstack(*[flatten(sp.diag(0, skew(L[:, i]))) for i in range(3)])
    mat = H(g, [1, 0, 0, 0], [1] * 4, [0] * 4)
    assert sp.expand(mat[:17, 23:41] * V).is_zero_matrix
    expr = sp.expand((V.T * mat[23:41, 23:41] * V)[0])
    assert sp.expand(expr + 4 * sp.trace(L.adjugate() * g[1:, 1:])) == 0
    det = sp.factor(sp.hessian(expr, [a, b, last, d, e, f]).det())
    assert det == -65536 * (u * v * w) ** 2
    print("compressed quadratic form", expr)
    print("Hessian determinant", det)
    # Null normal to the hyperplane when the transverse block degenerates.
    g2 = sp.diag(0, -1, -1, 0)
    g2[0, 3] = g2[3, 0] = 1
    assert g2.det() != 0 and g2.inv()[0, 0] == 0
    mat = H(g2, [1, 0, 0, 0], [1] * 4, [0] * 4)
    bad = sp.hessian((V.T * mat[23:41, 23:41] * V)[0], [a, b, last, d, e, f])
    assert rank(bad) == 4
    print("null frequency control rank", rank(bad), "/ 6")


def flux(g, s):
    b = g.inv()
    A = sp.Matrix(4, 4, sp.symbols("x:16"))
    v = (sp.trace(A) * b - A * b - b * A.T) * sp.Matrix(s)
    return sp.Matrix(v[:3, :]).jacobian(list(A)).row_join(sp.zeros(3, 29))


def adapted():
    # Upper triangular spatial block. Last column has no spatial components.
    keep = [(i, j) for i in range(3) for j in range(i, 3)] + [(3, j) for j in range(4)]
    a = sp.zeros(16, len(keep))
    for r, (i, j) in enumerate(keep):
        a[4 * i + j, r] = 1
    return sp.diag(a, sp.eye(29))


def finite(g):
    tx = sp.symbols("t:3")
    xi = sp.Matrix([*tx, 0])
    u = sp.Matrix(sp.symbols("z:4"))
    proj = flux(g, xi)
    p = sp.Matrix(list(u * xi.T) + [0] * 29)
    assert sp.simplify(proj * p + (xi.T * g.inv() * xi)[0] * u[:3, :]).is_zero_matrix
    print(
        "flux on pure gradients, transverse factor", sp.factor((xi.T * g.inv() * xi)[0])
    )
    ad = adapted()
    for t in ((1, 2, -3), (1, 0, 0), (1, 1, 1)):
        s = [*t, 0]
        m = H(g, s, [1] * 4, [0] * 4)
        q = flux(g, s)
        # When one condition disappears there is an extra amplitude.
        r = [rank(m.col_join(q[:i, :]) * ad) for i in range(4)]
        assert r == [35, 36, 37, 38]
        for i in range(3):
            assert (
                rank(
                    m.col_join(q.extract([j for j in range(3) if j != i], range(45)))
                    * ad
                )
                == 37
            )
        print("low", t, "ranks for 0..3 observations", r)
    for t0 in ((rat(1, 3), rat(1, 5), rat(-1, 7)), (rat(1, 2), 0, 0), (rat(2, 5),) * 3):
        t = list(map(sp.sympify, t0)) + [sp.S.Zero]
        c = [1 / (1 + a * a) for a in t]
        s = [2 * a * b for a, b in zip(t, c)]
        m = H(g, s, c, t)
        known = sp.zeros(22, 45)
        for i in range(6):
            for j in range(1, 4):
                known[(j - 1) * 6 + i, 17 + i] = -s[j]
                known[(j - 1) * 6 + i, 17 + 6 * j + i] = s[0]
        known[18:, 41:] = sp.eye(4)
        m = m.col_join(known).col_join(flux(g, s)) * ad
        V = sp.Matrix.hstack(*m.nullspace())
        assert V.cols == 1 and (ad * V)[12:16, :].rank() == 1
        p = sp.zeros(45, 1)
        p[12:16, :] = sp.Matrix(s)
        assert rank((ad * V).row_join(p)) == 1
        print("high", tuple(t0), "with C2 outputs, nullity", V.cols)
    # At pi the whole gradient in the quotient is invisible to this row.
    assert flux(g, [0] * 4).is_zero_matrix
    print(
        "parity: single-level row zero, maximal depth to reach regular nodes", parity()
    )


def parity():
    def depth(point):
        if not any(i == 1 for i in point):
            return 0
        nxt = [[0, 1] if a == 0 else [2] for a in point]
        return 1 + max(depth(q) for q in product(*nxt))

    vals = [depth(p) for p in product(range(3), repeat=3) if any(p)]
    assert max(vals) == 3
    return max(vals)


def examples():
    a = sp.symbols("a", positive=True)
    n = sp.eye(4)[:, 3]
    w = sp.Matrix([*sp.symbols("r:3"), 0])
    time = sp.eye(4) + n * w.T
    scale = sp.diag(a, 1, 1, 1)
    b = G.inv()

    def act(X):
        q = X.inv()
        return sp.simplify((X.det() * q * b * q.T)[:3, :3])

    assert act(time) == b[:3, :3]
    assert sp.cancel(act(scale)[0, 0] - b[0, 0] / a) == 0
    print("flat examples: time shifts leave J fixed; scaling changes J00 by 1/a")
    # Weighted fourth power of a slab term with mesh h=u^3.
    z, c = sp.symbols("z c", positive=True)
    q = sp.real_root(2, 3)
    norm4 = z**3 * ((1 - 1 / (1 + c * q * z)) / (2 * z**3)) ** 4
    test = sp.limit(z**5 * norm4, z, 0)
    assert sp.simplify(test - (c * q / 2) ** 4) == 0
    print("unnormalized divergent slab, power h^(-5/3), leading constant / J00^4", test)


if __name__ == "__main__":
    restriction()
    finite(G)
    examples()
