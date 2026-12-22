#!/usr/bin/env python3
"""Check the ratio on its domain and distinguish two role assignments."""
from fractions import Fraction as F


def w_D0(p, rho):
    if not rho:
        raise ValueError("Zero denominator")
    return p / rho


def main():
    for p, rho in [(F(-3, 4), F(1)), (F(1), F(2)), (F(2), F(1))]:
        if w_D0(p, rho)*rho != p:
            raise AssertionError("Wrong ratio")
    if w_D0(F(1), F(2)) == w_D0(F(2), F(1)):
        raise AssertionError("The total does not determine the ratio")
    try:
        w_D0(F(1), 0)
    except ValueError:
        print("PASS_PHASON_PRESSURE_EOS")
        return 0
    raise AssertionError("Accepted a zero denominator")


if __name__ == "__main__":
    raise SystemExit(main())
