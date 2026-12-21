#!/usr/bin/env python3
"""D0-DELTA-ALPHA-SEAM-CLOSED-001. Distinguish the algebraic gap from a data residual."""

from fractions import Fraction as F

from golden_arithmetic import add, positive, powphi, scale, value
from vp_delta_alpha_exact import signed_difference


def main():
    gap = scale(-1, signed_difference())
    # Isolate the magnitude within one unit of the last displayed decimal.
    def above(x, y):
        return positive(add(x, scale(-1, y)))

    if not above(gap, (F(41521, 10**8), 0)) or not above((F(41522, 10**8), 0), gap):
        raise AssertionError("Magnitude outside the displayed interval")
    if not above(powphi(-16), gap) or not above(gap, (F(371, 10**6) + F(1, 10**5), 0)):
        raise AssertionError("Wrong scale or confusion with the rounded data residual")
    print("PASS_DELTA_ALPHA_SEAM_CLOSED", value(gap))


if __name__ == "__main__":
    main()
