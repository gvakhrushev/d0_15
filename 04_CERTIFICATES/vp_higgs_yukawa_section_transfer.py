#!/usr/bin/env python3
"""Check the rational example and distinguish image and gauge tests."""
from sympy import Matrix, diag, eye, zeros

from vp_higgs_scalar_projector_constructive import check, commutes, single_scale


def main():
    Y = Matrix([2, 1])/2
    block = Matrix.vstack(Matrix.hstack(zeros(1), Y.T), Matrix.hstack(Y, zeros(2)))
    check(block.shape == (3, 3) and block == block.T, "paired adjoints")
    damaged = block.copy()
    damaged[0, 2] = 0
    check(damaged != damaged.T, "broken pairing")
    check(Y != zeros(2, 1) and eye(2)*Y == Y and diag(1, 0)*Y != Y, "support test")
    line = Y*Y.T/(Y.T*Y)[0]
    check(line.rank() == 1 and line.T == line*line == line and line*Y == Y, "line projection")
    check(not commutes(line) and commutes(eye(2)), "gauge test")
    check(single_scale(Y, zeros(2, 1)) and not single_scale(Y, Y), "second scale")
    print("PASS_HIGGS_YUKAWA_SECTION_TRANSFER gauge and image tests distinguished")


if __name__ == "__main__":
    main()
