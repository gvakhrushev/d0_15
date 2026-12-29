"""Д9. Полиномы двух переходов, граница буста, пять решёток и старые знаки."""

from itertools import combinations, permutations, product
from math import isqrt

import sympy as s

from check_range import markers, old


def stretch():
    x = s.symbols("x0:4")
    z = [u**4 for u in x]
    for i, j, m in permutations(range(4), 3):

        def defect(a, b):
            return (a**2 - 1) * (b + 1)

        child = (x[j] ** 2 + 1) * (x[m] - 1) * (x[m] ** 2 + 1)
        rhs = (z[i] ** 4 - 1) * child * defect(x[j], x[m])
        rhs += (z[i] ** 2 + 1) * ((1 - z[m]) * defect(z[i], z[j]) + 2 * defect(z[i], z[m]))
        assert s.expand(4 * (z[i] ** 4 - 1) - rhs) == 0
    # The first two layers alone admit the following alias.
    for q in ((s.I + 1) / s.sqrt(2), (-1 + s.I) / s.sqrt(2)):
        root = [q, -1, -1, -1]
        for level in (root, [s.expand(u**4) for u in root]):
            assert all(s.expand(defect(a, b)) == 0 for a, b in permutations(level, 2))
        assert s.expand(q**4) == -1
    print("f: all 24 two-restriction identities exact; one-restriction alias survives")


def boosts():
    # Non-principal coordinates of the boost have different Euclidean lengths.
    # The intermediate rotation mixes axes with unequal spatial eigenvalues.
    form = s.diag(4, -1, -9, -16)
    D = s.diag(2, 1, 3, 4)
    u = s.eye(4)[:, 0]
    R = s.eye(4)
    R[1:3, 1:3] = s.Matrix([[3, -4], [4, 3]]) / 5
    B = s.eye(4)
    B[:2, :2] = s.Matrix([[5, 3], [3, 5]]) / 4
    A = D.inv() * B * R * D
    assert A.T * form * A == form and A.det() == 1

    def norm2(a):
        return (a.T * a).trace()

    g, b = norm2(A) / 4, norm2(A.inv()) / 4
    assert g != b and min(g, b) > 1
    v = (s.eye(4) - u * u.T) * A * u
    assert (form - 4 * s.eye(4)) * v == 4 * (A.inv().T - A) * u
    assert (u.dot(A * u)) ** 2 - 1 == -v.dot(form * v) / 4 == s.Rational(9, 16)
    assert norm2(A.inv().T - A) == 4 * (g + b - 2)
    print(f"W: unequal directed edge factors {g}, {b}; boost excess 9/16")


def masks():
    # At each level at least one phase is -1. Refinement by four disjoins
    # these nonempty sets of coordinates over all levels.
    masks = {frozenset(c) for r in range(1, 5) for c in combinations(range(4), r)}
    paths = [(m,) for m in masks]
    counts = []
    for _ in range(5):
        counts.append(len(paths))
        paths = [p + (m,) for p, m in product(paths, masks) if m.isdisjoint(frozenset().union(*p))]
    assert counts == [15, 50, 60, 24, 0]
    print(f"possible disjoint nonempty masks at depths 1..5: {counts}")


def record(mode, n, start):
    m = n**6

    def field(x):
        odd = (x[0] // 2 + start) % 2
        c = 2 if (mode == "scale" and odd) else 1
        a = -1 if (mode == "turn" and odd) else 1
        values = [0] * 74
        for i, sign in enumerate([1, a, a, 1]):
            values[5 * i] = sign * c * m
        values[64] = values[65] = m // c
        return tuple(values)

    T = n**12 * isqrt(n)
    rows = old.issued_differences(n, field, markers, widths=(m, T))
    assert len(rows) == 74
    peak = max(abs(v) for row in rows for v in row)
    assert peak == 0
    print(f"{mode}, n={n}, parity={start}: 148 original integer differences = 0")


if __name__ == "__main__":
    stretch()
    boosts()
    masks()
    for args in product(("scale", "turn"), (4**3, 4**7), range(2)):
        record(*args)
