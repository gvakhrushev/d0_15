"""Д4. Знак при одной замкнутости V. Две сетки и все знаковые группы."""

from itertools import product, combinations

import sympy as sp

from critical import arms, resonance
from planes import twice
from levels import (
    G,
    H,
    cols,
    rows,
    moments,
    check,
    axis,
    rat,
    record,
    diag,
    zero,
    C,
    s,
    t,
    law,
    test,
    eye,
    alt,
)
from two_curls import tr


def node(tan):
    ta = list(tan) + [sp.S.Zero]
    c = [1 / (1 + x * x) for x in ta]
    ss = [2 * x * y for x, y in zip(ta, c)]
    h = H(G, ss, c, ta)[:, cols]
    V, L = moments(h, c)
    k = sp.Matrix(ss[:3])
    cc = sp.diag(*c[:3])
    w = k.cross(cc * k)
    mat = h[rows, :].col_join(k.hat() * V).col_join(w.T * (L + 2 * cc * V))
    v = sp.Matrix.hstack(*mat.nullspace())
    assert v.shape == (25, 1)
    return v


def full():
    t0 = [rat(1, 3), rat(1, 5), rat(1, 7)]
    blocks = [node([twice(x) for x in t0])]
    for signs in product((1, -1), repeat=3):
        u = [x if flag == 1 else -1 / x for x, flag in zip(t0, signs)]
        blocks.append(sp.diag(tr(u), sp.eye(4)) * node(u))
    Y = sp.Matrix.hstack(*blocks)
    rr = list(Y.T.to_DM().rref()[1])
    assert len(rr) == 9
    p = 1000003
    m = Y[rr, :].applyfunc(lambda q: int(q.p) * pow(int(q.q), -1, p) % p)
    det = m.det(method="domain-ge") % p
    assert det
    print("torus", Y.shape, "rows", rr, "nonzero determinant mod", p, det)


def characters():
    counts = {}
    # For all possible cosets of the sign group, active coordinates only.
    for f in (2, 3):
        signs = list(product((-1, 1), repeat=f))
        for n in (1, 2, 4):
            counts[f, n] = 0
            for b in combinations(signs, n):
                m = sp.Matrix(
                    [[1, *x, *(a * c for a, c in combinations(x, 2))] for x in b]
                )
                assert m.rank() == n
                counts[f, n] += 1
    print("sign sets spanned by 1, eps_i and eps_i eps_j", counts)
    big = sp.Matrix([[1, *x, *(a * c for a, c in combinations(x, 2))] for x in signs])
    assert big.rank() == 7
    assert big.T * sp.Matrix([sp.prod(x) for x in signs]) == sp.zeros(7, 1)
    print("all eight without the first test", big.shape, "rank", big.rank())
    # At beta=0 the boost transfer is independent of the other amplitudes, modulo I.
    A = sp.Matrix(3, 3, lambda i, j: sp.Symbol("a%d%d" % (min(i, j), max(i, j))))
    b = sp.Matrix(sp.symbols("b:3"))
    w = s.cross(C * s)
    g, W, z = record(A, zero, alt(s), b, w)
    U = sp.Matrix.hstack(*[(u * g)[:3, 3] for u in W[:3]])
    check(U + alt(s) * A - z[3] * eye / 4)
    g, W, z = record(diag, zero, sp.zeros(3), -C * w / 4, w)
    V, L, _ = test(g, W, z)
    check(s.cross(V).subs(law))
    check(
        sp.Matrix([w.dot(L + 2 * C * V - diag * C * (7 * C - 4 * eye) * w / 4)]).subs(
            law
        )
    )
    print("boost elimination and C (7 C - 4) at beta=0 OK")


def line(f, x):
    ss = [sp.S.One] * f + [sp.S.Zero] * (4 - f)
    u = [(1 + x) / 2] * f + [sp.S.One] * (4 - f)
    ta = [1 - x] * f + [sp.S.Zero] * (4 - f)
    h = H(G, ss, u, ta)[:, cols]
    m = h[rows, :].col_join(sp.Matrix(ss[:3]).hat() * moments(h, u)[0])
    v = sp.Matrix.hstack(*m.nullspace()).applyfunc(sp.cancel)
    R = sp.diag(
        *([x] * 3 + [x if f > 1 else 1] * 6 + [x if f > 2 else 1] * 6 + [1] * 10)
    )
    return v, R * v, m


def lines():
    x = sp.Symbol("x")
    for f in (1, 2, 3):
        v, r, m = line(f, x)
        check((m * v).applyfunc(sp.cancel))
        b = m.subs(x, rat(1, 3))
        i, j = list(b.T.rref()[1]), list(b.rref()[1])
        assert len(i) == 22 and len(j) == 22 and v.shape == (25, 3)
        assert v[[k for k in range(25) if k not in j], :] == sp.eye(3)
        print("line", f, i, j, sp.factor(m.extract(i, j).det(method="domain-ge")))
        M = v.subs(x, 2 * x * x - 1).row_join(r).row_join(r.subs(x, -x))
        if f == 1:
            assert M.subs(x, rat(1, 3)).rank() == 5
            print("axis, transfer rank without energy", 5, "of", 9)
            continue
        rr = 9 if f == 2 else 8
        numer = []
        for a in (rat(1, 3), rat(1, 2)):
            b = M.subs(x, a)
            i, j = list(b.T.rref()[1]), list(b.rref()[1])
            assert len(i) == rr
            if f == 2 and a == rat(1, 2):
                i[-1] = 16
            p, q = sp.fraction(sp.cancel(M.extract(i, j).det(method="domain-ge")))
            numer.append(p)
            print("joint", f, rr, i, j, sp.factor(p), "/", sp.factor(q))
        d = sp.factor(sp.gcd(*numer))
        target = (
            x**3 * (x * x - 1)
            if f == 2
            else x**2 * (x - 1) ** 3 * (x + 1) ** 2 * (2 * x * x - 1)
        )
        assert not sp.cancel(d / target).has(x)
        print("gcd", d)


if __name__ == "__main__":
    full()
    characters()
    arms()
    lines()
    for f in (2, 3):
        resonance(f)
    axis()
