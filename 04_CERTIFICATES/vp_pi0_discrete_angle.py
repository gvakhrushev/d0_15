#!/usr/bin/env python3
"""Book 04 §04.6.π. A specified ratio and step determine the angle."""

from fractions import Fraction as F
from math import pi

from golden_arithmetic import mul, powphi, scale, value

DELTA0 = scale(F(1, 2), powphi(-3))
PI0 = scale(F(6, 5), powphi(2))


def balance(step, angle):
    return mul(mul(step, angle), powphi(1))


def main():
    target = (F(3, 5), 0)
    if balance(DELTA0, PI0) != target:
        raise AssertionError("Wrong angular balance")
    half = scale(F(1, 2), PI0)
    if balance(DELTA0, half) == target or balance(scale(2, DELTA0), half) != target:
        raise AssertionError("Doubling the step should halve the required angle")
    if mul(scale(2, PI0), (2, -1)) != (F(12, 5), 0):
        raise AssertionError("Wrong value for 2*pi0*(2-phi)")
    if abs(2*pi*value((2, -1)) - 2.4) <= 1e-6:
        raise AssertionError("Using ordinary pi did not change the numerical angle")
    print("PASS_PI0_DISCRETE_ANGLE", value(PI0))


if __name__ == "__main__":
    main()
