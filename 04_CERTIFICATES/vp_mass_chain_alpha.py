#!/usr/bin/env python3
"""D0-MASS-CHAIN-001. Conditional cycle and moment identities in Q(phi)."""

from fractions import Fraction as F

from golden_arithmetic import add, mul, powphi, scale, value
from vp_pi0_discrete_angle import DELTA0, PI0, balance


def main():
    if balance(DELTA0, PI0) != (F(3, 5), 0):
        raise AssertionError("The specified balance must hold")
    mass, time = scale(2, PI0), scale(F(5, 12), powphi(-2))
    if mass != scale(F(12, 5), powphi(2)) or mul(mass, time) != (1, 0):
        raise AssertionError("Wrong full-cycle scales")
    mu2 = scale(2048, mul(PI0, powphi(-2)))
    if mu2 != (F(12288, 5), 0) or mu2 != scale(1024, mul(mass, powphi(-2))):
        raise AssertionError("The two normalizations must agree")

    def inverse_alpha(cycle, rank):
        return add(scale(1024, mul(cycle, powphi(-8))), scale(F(1, rank), powphi(-3)))

    expected = (F(159739, 5), F(-294902, 15))
    if inverse_alpha(mass, 3) != expected:
        raise AssertionError("Wrong algebraic inverse coupling")
    if expected in (inverse_alpha(PI0, 3), inverse_alpha(mass, 2)):
        raise AssertionError("Changing the cycle or rank should change the result")
    if balance(scale(F(1, 2), powphi(-2)), PI0) == (F(3, 5), 0):
        raise AssertionError("Wrong step retained the balance")
    print("PASS_MASS_QUANTUM", value(mass), value(time))
    print("PASS_ALPHA_MASS_STITCH", value(mu2), value(expected))


if __name__ == "__main__":
    main()
