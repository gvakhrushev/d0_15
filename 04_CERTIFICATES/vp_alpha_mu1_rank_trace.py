#!/usr/bin/env python3
"""D0-ALPHA-MU1-RANKTRACE-001. Normalized traces in a chosen finite space."""
from fractions import Fraction

from sympy import Matrix, diag, eye


def mean_return(projector):
    if not projector.is_square or projector.rows == 0 or projector**2 != projector:
        raise ValueError("expected a nonempty square idempotent")
    return projector.trace() / projector.rows


def main():
    # A non-coordinate line gives the same result as a coordinate line.
    v = Matrix([1, 2, -1])
    line = v*v.T / v.dot(v)
    for projector in (line, diag(1, 0, 0)):
        if projector.rank() != 1 or mean_return(projector) != Fraction(1, 3):
            raise ValueError("rank-one trace")
    for n in (2, 4):
        projection = diag(1, *([0]*(n - 1)))
        if mean_return(projection) != Fraction(1, n):
            raise ValueError("wrong-rank control")
    if mean_return(eye(3) - line) != Fraction(2, 3) or mean_return(eye(3)) != 1:
        raise ValueError("complement or full block")
    print("A rank-one return in dimension three gives 1/3. The full block gives 1.")
    print("PASS_ALPHA_MU1_RANK_TRACE")


if __name__ == "__main__":
    main()
