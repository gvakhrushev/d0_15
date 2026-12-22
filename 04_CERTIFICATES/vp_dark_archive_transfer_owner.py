#!/usr/bin/env python3
"""Book 08 §08.7. Count dimensions and test an explicit minimal linear measurement."""
from fractions import Fraction as F

import numpy as np
from sympy import Matrix
from sympy.polys.matrices import DomainMatrix
from vp_connectivity_threshold_owner import ZONES, adjacency


def main():
    matrix = adjacency()
    active = DomainMatrix.from_Matrix(Matrix(matrix.tolist())).rank()
    archive = len(matrix) - active
    ratio = F(archive, active)
    if (active, archive, ratio) != (3, 30, 10):
        raise AssertionError("Wrong rank or nullity")

    def share(a, b):
        return F(a*active, a*active + b*archive)

    if (share(1, 1), share(2, 1), share(1, 2)) != (F(1, 11), F(1, 6), F(1, 21)):
        raise AssertionError("Wrong count or weighting controls")
    # Retain every site except the first in each zone. Removing any
    # further site loses the corresponding difference, hence its energy.
    unit = np.eye(len(matrix), dtype=int)
    hidden, kept = [], []
    lap = np.diag(matrix.sum(axis=1)) - matrix
    start = 0
    for width, cost in zip(ZONES, (48, 44, 40)):
        for site in range(start + 1, start + width):
            v = unit[site] - unit[start]
            if (matrix @ v).any() or v @ lap @ v != cost:
                raise AssertionError("Incorrect comparison with the zero profile")
            hidden.append(v)
            kept.append(unit[site])
        start += width
    # Identity on 30 differences proves independence in the kernel and
    # exhibits the missing information in each retained measurement.
    if not np.array_equal(np.array(kept) @ np.array(hidden).T, np.eye(archive, dtype=int)):
        raise AssertionError("Side readings fail to separate the kernel")
    if DomainMatrix.from_Matrix(Matrix(np.vstack((matrix, kept)).tolist())).rank() != len(matrix):
        raise AssertionError("Joint readout lost a direction")
    print("PASS_SPLIT_AND_RATIO", active, archive, ratio, share(1, 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
