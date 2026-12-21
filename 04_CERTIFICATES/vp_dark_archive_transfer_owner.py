#!/usr/bin/env python3
"""Book 08 §08.7. Count dimensions and test the effect of changing weights."""
from fractions import Fraction as F

import numpy as np
from sympy import Matrix
from sympy.polys.matrices import DomainMatrix
from vp_connectivity_threshold_owner import adjacency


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
    # A difference inside one zone is invisible to A. Another linear
    # measurement on the same vector need not vanish.
    difference = np.eye(len(matrix), dtype=int)[0] - np.eye(len(matrix), dtype=int)[1]
    if (matrix @ difference).any() or difference @ difference != 2:
        raise AssertionError("Kernel and readout control failed")
    print("PASS_SPLIT_AND_RATIO", active, archive, ratio, share(1, 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
