#!/usr/bin/env python3
"""Finite transfer and count convention in D0.Cosmology.PhasonFlipEntropy."""
from fractions import Fraction as F
from math import isclose, sqrt


def run_certificate():
    a, b, c, d = F(3, 2), F(1, 16), F(1, 10), F(3, 2)
    trace, determinant = a+d, a*d-b*c
    coefficients = (160, -160*trace, 160*determinant)
    if coefficients != (160, -480, 359):
        raise AssertionError(coefficients)
    discriminant = trace**2 - 4*determinant
    if discriminant != F(1, 40):
        raise AssertionError(discriminant)
    lower, upper = ((float(trace) + s*sqrt(discriminant))/2 for s in (-1, 1))
    for root in (lower, upper):
        if not isclose((root - a)*(root - d), float(b*c), rel_tol=1e-12):
            raise AssertionError("characteristic equation")
    if not 0 < lower < upper or abs(lower+upper-3) > 1e-12 or abs(lower*upper-determinant) > 1e-12:
        raise AssertionError("ordered roots and Vieta identities")
    # Permuting the same two sites leaves the roots unchanged. Changing an
    # off-diagonal coupling at fixed trace need not preserve the determinant.
    if a*d-c*b != determinant or a*d-2*b*c == determinant:
        raise AssertionError("coupling control")
    print("PASS finite characteristic polynomial and real roots", lower, upper)
    print("The finite pressure proxy equals the nonnegative flip count by definition.")
    print("OPEN D0-SDE-K0-001. No gap labels, redshift map or survey statistic were computed.")


if __name__ == "__main__":
    run_certificate()
