"""Exact discrete identities in HODGE_RU. Uses all orientations in Sk35."""

from itertools import combinations, permutations, product
from math import prod

import sympy as s

axes = range(4)
pairs = tuple(combinations(axes, 2))
triples = tuple(combinations(axes, 3))
unit = s.eye(4)
star = s.Matrix([[s.LeviCivita(*ij, *kl) for kl in pairs] for ij in pairs])


def wedge2(matrix):
    return s.Matrix([[matrix.extract(ij, kl).det() for kl in pairs] for ij in pairs])


def paths():
    # q^p for the beginning of a loop. The test edge is based at zero.
    q = s.symbols("q0:4", nonzero=True)
    D = [x - 1 / x for x in q]
    edge = s.zeros(4, 6)
    shifts = {(i, j): s.zeros(4, 1) for i, j in permutations(axes, 2)}
    for (i, j), (a, b) in product(permutations(axes, 2), product((-1, 1), repeat=2)):
        weight = a * b
        p = s.zeros(4, 1)
        for idx, sign in ((i, a), (j, b), (i, -a), (j, -b)):
            endpoint = p + sign * unit[:, idx]
            start = p if sign > 0 else endpoint
            phase = prod(q[k] ** int(-start[k]) for k in axes)
            edge[idx, pairs.index(tuple(sorted([i, j])))] += (
                (1 if i < j else -1) * weight * sign * phase
            )
            left = prod(q[k] ** int(p[k]) for k in axes)
            right = prod(q[k] ** int(endpoint[k]) for k in axes)
            shifts[i, j][idx] += weight * sign * (left + right) / 2
            p = endpoint
        assert p.is_zero_matrix
    for i, j in permutations(axes, 2):
        theory = (
            (2 + q[j] + 1 / q[j]) * D[i] * unit[:, j] - (2 + q[i] + 1 / q[i]) * D[j] * unit[:, i]
        ) / 2
        assert (shifts[i, j] - theory).applyfunc(s.expand).is_zero_matrix
    for k, (i, j) in product(axes, pairs):
        theory = 2 * (1 + q[k]) * (int(k == i) * D[j] - int(k == j) * D[i])
        assert s.expand(edge[k, pairs.index((i, j))] - theory) == 0
    # Complementary pair of columns in each of the six angular probes.
    E = s.Matrix([[2, 1, 0, 3], [1, 1, -1, 0], [3, -2, 1, 1], [2, 4, 1, 0]])
    assert E.det()
    assert E.det() * wedge2(E.inv()) == star * wedge2(E).T * star
    print(
        "48 loops: 24 angular and 12 ordered shift stencils, Laurent identities; complementary minors exact"
    )


def exterior():
    v = s.Matrix(s.symbols("v:4"))
    # d on 2-forms and stack d, d*. All variables commute.
    op = s.zeros(4, 6)
    for pos, ijk in enumerate(triples):
        for slot, k in enumerate(ijk):
            pair = tuple(idx for idx in ijk if idx != k)
            op[pos, pairs.index(pair)] = (-1) ** slot * v[k]
    lap = s.Matrix.vstack(op, op * star)
    assert (lap.T * lap - v.dot(v) * s.eye(6)).applyfunc(s.expand).is_zero_matrix
    lorentz = star * s.diag(*[-1 if i == 0 else 1 for i, j in pairs])
    assert lorentz**2 == -s.eye(6)
    null = op.subs({v[0]: 1, v[1]: 1, v[2]: 0, v[3]: 0})
    assert s.Matrix.vstack(null, null * star).rank() == 6
    assert s.Matrix.vstack(null, null * lorentz).rank() == 4
    # Left multiplication by a quaternion before dividing by its norm.
    a, b, c, d = v
    rot = s.Matrix([[a, -b, -c, -d], [b, a, -d, c], [c, d, a, -b], [d, -c, b, a]])
    B = wedge2(rot)
    assert rot.T * rot == v.dot(v) * unit
    assert (B * star - star * B).applyfunc(s.expand).is_zero_matrix
    print("Hodge on areas: Laplacian symbol exact; at (1,1,0,0) Euclidean rank 6, Lorentz rank 4")


def torsion():
    # d(E^i wedge E^j) at the coframe, independent dE^i variables.
    cols = s.symbols("t:24")

    def T(index, i, j):
        return cols[6 * index + pairs.index((i, j))]

    def term(i, j, ijk):
        return sum(
            (-1) ** pos * T(i, *(x for x in ijk if x != j)) for pos, k in enumerate(ijk) if k == j
        )

    rows = [term(i, j, ijk) - term(j, i, ijk) for (i, j), ijk in product(pairs, triples)]
    coefficient = s.Matrix(rows).jacobian(cols)
    det = coefficient.det()
    assert abs(det) == 16
    dl = s.Matrix(s.symbols("l:4"))
    y = s.Matrix([sum(dl[i] - int(i == j) * dl[j] for j in axes) for i in axes])
    assert y == 3 * dl
    print("d(E wedge E) -> dE: 24x24 |det|=16; contracted shift coefficient=3")


def hidden():
    # Nonzero one-level mode killed by P_+. Its restrictions are constant.
    for signs in product((-1, 1), repeat=4):
        if signs == (1, 1, 1, 1):
            continue
        assert prod(1 + a for a in signs) == 0 and tuple(a**4 for a in signs) == (1,) * 4
    x = s.Symbol("x")
    z = s.Matrix(s.symbols("z:4"))
    projected = s.Matrix(s.symbols("p:4"))
    norm = s.expand((z + x * projected).dot(z + x * projected))
    assert s.diff(norm, x, 3) == 0
    # Positive conformal factor does not bound adjacent ratios or longitudinal drift.
    for j in (1, 4, 9, 16):
        h = s.Rational(1, 4**j)
        m = s.diag(h, h, h, h)
        assert (m.T * m).trace() ** 2 == 16 * m.det()
        assert m.inv()[0, 0] == 4**j
    print(
        "15 parity modes erased by averaging; conformal steps allow inverse norm 4^16 before using rows"
    )


if __name__ == "__main__":
    paths()
    exterior()
    torsion()
    hidden()
