"""Exact algebra for the weak curvature passage. No sampling of frequencies."""

from itertools import combinations, product

import sympy as s


def leibniz():
    # Arbitrary scalar values on the corners; i,j edge values at all needed points.
    b, bi, bj, bij = s.symbols("b bi bj bij")
    u, v, vi, uj = s.symbols("u v vi uj")
    dx = vi - v
    dy = uj - u
    left = (bi - b) * vi - (bj - b) * uj
    right = (bi * vi - b * v) - (bj * uj - b * u) - b * (dx - dy)
    assert s.expand(left - right) == 0
    left = u * (bij - bi) - v * (bij - bj)
    right = (dx - dy) * bij - (vi * bij - v * bj) + (uj * bij - u * bi)
    assert s.expand(left - right) == 0
    # Independently shifting components before the wedge would give a false identity.
    assert s.expand(left - (u * (bj - b) - v * (bi - b))) != 0
    print(
        "shifted exterior product: both product rules exact, premature removal of shifts rejected"
    )


def bianchi(trace):
    indices = range(4)
    coords = list(combinations(indices, 2))
    basis = [s.diag(1, -1, -1, -1)] if trace else []
    for i, j in coords:
        E = s.zeros(4)
        E[i, j], E[j, i] = 1, -1
        basis.append(E)
    basis = [M.reshape(16, 1) for M in basis]
    wedge = [a * b.T - b * a.T for a, b in combinations(basis, 2)]
    entries = len(coords) * len(wedge)
    x = s.symbols(f"x:{entries}")
    D = {}
    for n, ij in enumerate(coords):
        D[ij] = sum((x[n * len(wedge) + i] * m for i, m in enumerate(wedge)), start=s.zeros(16))
        D[ij[::-1]] = -D[ij]

    def turn(i, j, k, a, t, b):
        return D[i, j][4 * k + a, 4 * t + b]

    rows = [
        turn(i, j, k, a, t, b) + turn(j, k, i, a, t, b) + turn(k, i, j, a, t, b)
        for i, j, k in combinations(indices, 3)
        for a, t, b in product(indices, repeat=3)
    ]
    A, zero = s.linear_eq_to_matrix(rows, x)
    assert zero.is_zero_matrix and len(rows) == 256
    kernel = A.nullspace()
    assert len(kernel) == (20 if trace else 0)
    if trace:
        assert all((A * v).is_zero_matrix for v in kernel)
        assert s.Matrix.hstack(*kernel).rank() == 20
    print(f"trace={trace}, shape={A.shape}, exact nullity={len(kernel)}")


if __name__ == "__main__":
    leibniz()
    bianchi(False)
    bianchi(True)
