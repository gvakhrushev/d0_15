"""Д4. Критическая степень матрицы орбит. Символы, перенос и резонансы."""

from itertools import product, combinations
import sympy as sp
from levels import (
    G,
    H,
    cols,
    rows,
    rat,
    moments,
    zero,
    s,
    t,
    C,
    law,
    diag,
    test,
    record,
    check,
)
from two_curls import tr
from planes import add, twice


def profiles():
    def orient(v):
        b = next(k for k in v if k)
        return tuple(i if b > 0 else -i for i in v)

    lines = sorted({orient(v) for v in product([-1, 0, 1], repeat=3) if any(v)})
    normals = set()
    no = 0
    for a, b in combinations(lines, 2):
        n = sp.Matrix(a).cross(sp.Matrix(b))
        out = {}
        for i in range(3):
            for j in (-1, 1):
                p = (j * a[i], j * b[i])
                out[p] = out.get(p, 0) + j * n[i]
        if not any(out.values()):
            no += 1
            continue
        assert 0 not in n
        normals.add(orient(n))
    assert (len(lines), no, len(normals)) == (13, 54, 16)
    for f in (1, 2, 3):
        nlines = [a for a in lines if sum(abs(j) for j in a) == f]
        v = {abs(sum(i * j for i, j in zip(n, a))) for n in normals for a in nlines}
        assert max(v) == f + 1
        print("nonzero coordinate count", f, "absolute pairings", sorted(v))
    assert sorted(sum(abs(j) for j in n) for n in normals) == [3] * 4 + [4] * 12
    # Direct cofactor polarization for column vectors.
    a, b, u, v = [sp.Matrix(sp.symbols(j + ":3")) for j in "abuv"]
    P = u * a.T
    Q = v * b.T
    check((P + Q).cofactor_matrix() - u.cross(v) * a.cross(b).T)
    print("78 pairs, 54 zero, 24 remaining, 16 planes; cofactor OK")


def transfer():
    x, y, z = sp.symbols("x y z")
    d = sp.Symbol("d")
    # Coarse minus downsampled child in the j component, after factoring sin(k_j).
    assert sp.expand((y * y - z * z) - (x + y) * (y - z) - (y - z) * (z - x)) == 0
    assert sp.expand((x * x - z * z) - (x + y) * (x - z) - (y - z) * (z - x)) == 0
    # Product rule on the coarse stencil. Arbitrary scalar multiplier.
    m, a, b, c = sp.symbols("m a b c")
    assert (
        sp.expand(
            m * (a - b) / 2 - (c * a - d * b) / 2 - ((m - c) * a - (m - d) * b) / 2
        )
        == 0
    )
    # This cannot be a divided gradient on a single mesh.
    assert (y * y - z * z).subs({y: sp.S.Half, z: 1}) != (x * x - z * z).subs(
        {x: 0, z: 1}
    )
    print("double step, common potential, coefficient transfer OK")


def rank_at_pair():
    Z = sp.Matrix(sp.symbols("u:3"))
    g, W, z = record(diag, zero, sp.zeros(3), -C * Z / 2, Z)
    V, L, _ = test(g, W, z)
    # The extra term vanishes on contraction with s x Cs.
    T = (
        L
        + 2 * C * V
        - diag * C * (3 * C / 2 - sp.eye(3)) * Z
        + C * s * t.dot(diag * Z) / 4
    )
    check(T.subs(law))
    print("rotations removed: diagonal coefficient C (3 C / 2 - 1)")


def newbasis(t0):
    t1 = list(t0) + [sp.S.Zero]
    c = [1 / (1 + x * x) for x in t1]
    s = [2 * x * y for x, y in zip(t1, c)]
    h = H(G, s, c, t1)[:, cols]
    V, L = moments(h, c)
    sv = sp.Matrix(s[:3])
    C = sp.diag(*c[:3])
    w = sv.cross(C * sv)
    m = h[rows, :].col_join(w.T * (L + 2 * C * V))
    b = sp.Matrix.hstack(*m.nullspace())
    assert b.cols == 3
    return b


def newtest(name, q, signs):
    p = newbasis([twice(x) for x in q])
    cols = [p]
    for flags in signs:
        v = [a if not flag else -1 / a for a, flag in zip(q, flags)]
        b = newbasis(v)
        cols.append(sp.diag(tr(v), sp.eye(4)) * b)
    T = sp.Matrix.hstack(*cols)
    i = list(T.T.rref()[1])
    assert len(i) == T.cols
    print(name, len(i), T.cols, i, "full rank")
    return T


def arms():
    p, q = rat(1, 3), rat(1, 5)
    newtest(
        "111",
        [add(p, q), p, q],
        [(i ^ j, i, j) for i, j in product(range(2), repeat=2)],
    )
    newtest(
        "211",
        [p, q, add(twice(p), q)],
        [(i, j, j) for i, j in product(range(2), repeat=2)],
    )
    p = rat(1, 4)
    u = [sp.S.Zero, p, twice(p), add(p, twice(p))]
    for v in [(1, 1, 2), (1, 1, 3), (1, 2, 0)]:
        newtest(str(v), [u[i] for i in v], [(0, 0, 0), tuple(i % 2 for i in v)])


def resonance(f):
    x = -sp.S.Half
    ss = [sp.S.One] * f + [sp.S.Zero] * (4 - f)
    u = [(1 + x) / 2] * f + [sp.S.One] * (4 - f)
    ta = [1 - x] * f + [sp.S.Zero] * (4 - f)
    h = H(G, ss, u, ta).extract(rows, cols)
    v = sp.Matrix.hstack(*h.nullspace())
    assert v.shape == (25, 5)
    R = sp.diag(*([x] * 9 + [x if f == 3 else 1] * 6 + [1] * 10))
    M = v.row_join(R * v)
    i = list(M.T.rref()[1])
    assert len(i) == 10
    m = M[i, :].det()
    assert m != 0
    print("period three", f, "rows", i, "minor", m)


if __name__ == "__main__":
    profiles()
    transfer()
    rank_at_pair()
    arms()
    resonance(2)
    resonance(3)
