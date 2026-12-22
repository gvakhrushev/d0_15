#!/usr/bin/env python3
"""Book 08 §§08.12, 08.47. Exact polynomial and conditional derivative tests."""
from fractions import Fraction as F


def sde_poly(lam):
    return 160 * lam * lam - 480 * lam + 359


def derivative_ratio(values, tangent):
    # At one point on a differentiable diagonal family of positive contractions.
    denominator = sum(tangent)
    if not denominator:
        return None
    return 2 * sum(v*d for v, d in zip(values, tangent)) / denominator


def main():
    if (sde_poly(0), sde_poly(1), sde_poly(F(3, 2))) != (359, 39, -1):
        raise AssertionError("the S_DE polynomial changed")
    # Eigenvalues of the two-mode chart are 3/2 ± sqrt(1/160 - eta^2).
    if F(1, 16)*F(1, 10) != F(10, 40**2):
        raise AssertionError("wrong half gap")
    # The same F can have very different derivative ratios. F itself cannot
    # select a tangent. A zero denominator does not imply a zero numerator.
    f = (F(1, 4), F(3, 4))
    results = [derivative_ratio(f, tangent) for tangent in ((1, 0), (0, 1), (1, -1))]
    if results != [F(1, 2), F(3, 2), None]:
        raise AssertionError("failed tangent or singular-denominator control")
    print("PASS_SDE_POLYNOMIAL_AND_DERIVATIVE_CONTROLS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
