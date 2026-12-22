#!/usr/bin/env python3
"""Finite separation and an open matching rule for Book 04 §04.8."""
from fractions import Fraction as F

from golden_arithmetic import value, powphi
from vp_charged_lepton_transfer_certificate import RATIOS, REFERENCE, TABLE, check_table
from vp_lepton_indirect_coefficient_owner import check_statuses


def main():
    check_statuses()
    row = check_table(TABLE.read_text(encoding="utf-8"))
    phi = value(powphi(1))
    comparisons = (phi, phi**2, 2*phi, phi+1, 3, 4)
    gap = min(abs(float(RATIOS[1])-x) for x in comparisons)
    if gap <= 1e-3 or REFERENCE in row:
        raise AssertionError("small list or ratio comparison")
    root = float(REFERENCE)**0.25
    if not 0.08 < abs(float(RATIOS[1])-root) < 0.1:
        raise AssertionError("incorrect fourth-root comparison")
    # Holding the exponents and depth fixed does not fix the coefficients.
    # A depth of 12^12 makes all powers integral.
    powers = [12**int(12*p) for p in row if (12*p).denominator == 1]
    if powers != [1, 12**3, 12**4]:
        raise AssertionError("unexpected depth scaling")
    flat = (F(1),)*3
    def transfer(coefficients):
        return [r*x for r, x in zip(coefficients, powers)]
    if transfer(flat) == transfer(RATIOS):
        raise AssertionError("lost dependence on coefficient choice")
    print("The finite comparisons do not determine the origin of the decimals.")
    print("PASS_LEPTON_PUISEUX_DECIMAL_SECTION")


if __name__ == "__main__":
    main()
