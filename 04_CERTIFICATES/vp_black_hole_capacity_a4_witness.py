#!/usr/bin/env python3
"""Book 07 §07.50. Arithmetic conditional on one capacity unit per four cells."""
from fractions import Fraction as F

ABCD = 4


def capacity(boundary_cells):
    return F(boundary_cells, ABCD)


def run_certificate():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    for cells in (4, 8, 36, 359*4, 1000):
        groups = [range(i, i+ABCD) for i in range(0, cells, ABCD)]
        assert all(len(group) == 4 for group in groups)
        assert capacity(cells) == len(groups)
        assert capacity(cells) not in (F(cells, 2), F(cells, 8), F(cells*cells, 4))
        # One empty group is below a proposed saturation threshold.
        assert len(groups)-1 < capacity(cells)
    assert capacity(5) == F(5, 4)  # fractional capacity differs from full group count
    print("PASS_BLACK_HOLE_FINITE_CAPACITY_A4_WITNESS")
    print("PASS_BLACK_HOLE_ENTROPY_NEGATIVE_CONTROLS")
    print("The divisor is supplied. This check contains no entropy or horizon dynamics.")


if __name__ == "__main__":
    run_certificate()
