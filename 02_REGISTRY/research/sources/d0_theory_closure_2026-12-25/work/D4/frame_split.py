"""Д4. Полный линейный символ при смене рамки и знаки в (1) FRAME_SPLIT."""

from itertools import product

import sympy as sp

from levels import H, ns


def full():
    # Verify the cancellation after centering the active fields. The tangent
    # times a centered pure difference is evaluated before taking a parity limit.
    g = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g%d%d" % (min(i, j), max(i, j))))
    s = [*sp.symbols("p:3"), sp.S.Zero]
    C = [*sp.symbols("x:3"), sp.S.One]
    tangents = [2 * (1 - x) / a for x, a in zip(C[:3], s)] + [sp.S.Zero]
    L = sp.Matrix.hstack(*[sp.Matrix([*(B * g), 0]) for B in ns["skew"]])
    U = sp.Matrix.vstack(*[-v * sp.eye(6) for v in s], sp.zeros(4, 6))
    sym = H(g, s, C, tangents)
    assert (sym * L.col_join(U)).applyfunc(sp.expand).is_zero_matrix
    assert not (sym * L.col_join(-U)).applyfunc(sp.expand).is_zero_matrix
    z = sp.symbols("z", nonzero=True)
    assert sp.cancel((1 + 1 / z) * (z - 1) / 2 - (z - 1 / z) / 2) == 0
    assert sp.cancel(2 * (1 - (2 + z + 1 / z) / 4) - (z - 1) * (1 / z - 1) / 2) == 0
    print("45 x 6 gauge columns: all phases, arbitrary g; plus sign rejected")


def gram(Q, z, sign=1):
    s = [sp.expand((a - a.conjugate()) / (2 * sp.I)) for a in z]
    M = [(1 + a) / 2 for a in z]
    P = sum(2 - a - a.conjugate() for a in z)
    R = []
    for e in sp.eye(3).columnspace():
        V = e.hat() * Q
        a = []
        for i, j, k in [(0, 1, 2), (1, 2, 0), (2, 0, 1)]:
            a.extend(M[k] * (s[i] * V[:, j] - s[j] * V[:, i]))
        R.append(sp.Matrix(a))
    D = sp.Matrix.hstack(*R)
    # The full Frobenius norm of hat(e) is sqrt(2)|e|.
    return (D.H * D / 2 + sign * P**2 * sp.eye(3)).applyfunc(sp.expand), P


def split():
    a = (sp.Integer(3) + 4 * sp.I) / 5
    count = 0
    for Q in (sp.eye(3), sp.Matrix([[2, 0, 3], [0, 3, -1], [0, 1, 2]])):
        for zs in product([sp.S.One, -sp.S.One, a, a.conjugate(), sp.I], repeat=3):
            if all(x == 1 for x in zs):
                continue
            G, P = gram(Q, zs)
            # Here P^2 alone always gives a positive floor.
            assert P > 0
            assert G.is_symmetric()
            assert (G - P**2 * sp.eye(3)).is_positive_semidefinite
            if all(abs(x) == 1 and x.is_real for x in zs):
                assert G == P**2 * sp.eye(3)
            count += 1
    k = (a, sp.S.One, sp.S.One)
    bad, P = gram(sp.eye(3), k, -1)
    assert P == sp.Rational(4, 5) and bad * sp.eye(3)[:, 0] == sp.zeros(3, 1)
    actual = gram(sp.eye(3), k)[0]
    assert actual[0, 0] == sp.Rational(32, 25)
    print(
        count,
        "rational phase triples incl. parity; wrong sign singular at cos=3/5, correct 32/25",
    )
    s = sp.Matrix(sp.symbols("s:3"))
    r = sp.Matrix(sp.symbols("r:3"))
    D = s.hat() * r.hat().T
    assert sp.expand(sp.trace(D.T * D) - s.dot(s) * r.dot(r) - s.dot(r) ** 2) == 0
    print("long part: |s|^2 |r|^2 + (s.r)^2 at the identity")


if __name__ == "__main__":
    full()
    split()
