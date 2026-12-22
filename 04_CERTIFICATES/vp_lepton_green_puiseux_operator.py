#!/usr/bin/env python3
"""D0-LEPTON-GREEN-PUISEUX-OPERATOR-001. Companion exponents for an assigned row."""
from fractions import Fraction as F

import sympy as sp

from vp_lepton_puiseux_uniqueness_obstruction import check_companions


def puiseux_exp(n):
    if type(n) is not int or n < 1:
        raise ValueError("a cycle length must be a positive integer")
    return F(1, n)


def exponent_row(c4, r3):
    """The first component is constant by assignment."""
    return F(0), puiseux_exp(c4), puiseux_exp(r3)


def check_resolvent(m, z, lam):
    """Inverse numerator for a companion, checked before setting lambda to one."""
    n, identity = m.rows, sp.eye(m.rows)
    d = 1 - lam*z**n
    a = identity - z*m
    numerator = sum(((z*m)**k for k in range(n)), 0*identity)
    if a.det().expand() != d or (a*numerator).expand() != d*identity:
        raise AssertionError(f"wrong polynomial resolvent at size {n}")


def verify():
    a, b, c = check_companions()
    z, lam = sp.symbols("z lam")
    for m in (a, b, c):
        check_resolvent(m, z, lam)
    row = exponent_row(a.rows, c.rows)
    if row != (F(0), F(1, 4), F(1, 3)) or row[0] == puiseux_exp(1):
        raise AssertionError("expected a constant and the assigned fourth and third roots")
    if exponent_row(5, 2) != (0, F(1, 5), F(1, 2)) or row in (exponent_row(5, 2), exponent_row(3, 4)):
        raise AssertionError("a change in cycle lengths or order should change the row")
    sample = F("206.7682830")
    if sample in row or 1/sample in row:
        raise AssertionError("external ratio substituted for a cycle exponent")
    try:
        exponent_row(sample, 3)
    except ValueError:
        return row
    raise AssertionError("accepted a mass ratio as a cycle length")


def main():
    print("Assigned exponents", verify())
    print("The inverse is rational in z. Fractional eigenvalue powers concern lambda.")
    print("PASS_LEPTON_GREEN_PUISEUX_OPERATOR")


if __name__ == "__main__":
    main()
