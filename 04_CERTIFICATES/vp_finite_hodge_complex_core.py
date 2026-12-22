#!/usr/bin/env python3
"""Exact boundary maps of the tetrahedron surface. Columns are oriented cells."""

from itertools import combinations

from sympy import Matrix, eye, ones, zeros

VERTICES = range(4)
EDGES = tuple(combinations(VERTICES, 2))
FACES = tuple(combinations(VERTICES, 3))


def boundaries(faces=FACES):
    d1 = zeros(len(VERTICES), len(EDGES))
    d2 = zeros(len(EDGES), len(faces))
    for c, (i, j) in enumerate(EDGES):
        d1[i, c], d1[j, c] = -1, 1
    for c, (i, j, k) in enumerate(faces):
        for edge, sign in (((j, k), 1), ((i, k), -1), ((i, j), 1)):
            d2[EDGES.index(edge), c] = sign
    return d1, d2


def require(test, description):
    if not test:
        raise ValueError(description)


def main() -> int:
    d1, d2 = boundaries()
    require((d1 * d2).is_zero_matrix, "boundary of a boundary")
    bad = Matrix(d2)
    bad[0, 0] += 1
    require(not (d1 * bad).is_zero_matrix, "corrupted face went undetected")

    lap = d1 * d1.T
    require(lap == 4 * eye(4) - ones(4), "unexpected vertex Laplacian")
    b0 = lap.cols - lap.rank()
    require(b0 == 1 and (lap * ones(4, 1)).is_zero_matrix, "constant mode")
    require(lap.eigenvals() == {0: 1, 4: 3}, "heat trace spectrum")
    print("Tetrahedron surface: b0 =", b0, " and Tr exp(-t L0) = 1 + 3 exp(-4t)")
    print("PASS_FINITE_HODGE_COMPLEX_CORE")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
