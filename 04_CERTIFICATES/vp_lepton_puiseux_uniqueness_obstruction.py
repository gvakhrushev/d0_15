#!/usr/bin/env python3
"""D0-LEPTON-PUISEUX-UNIQUENESS-OBSTRUCTION-001.

The two matrices in D0.Matter.LeptonPuiseuxUniquenessObstruction are
distinct in fixed coordinates. Reversal of the basis conjugates them.
The result concerns matrix entries only. It leaves physical observables open.
"""

from fractions import Fraction
import sympy as sp


def companion(n, lam):
    return sp.Matrix(n, n, lambda i, j: lam if (i, j) == (n - 1, 0) else int(j == i + 1))


def has_cover(matrix, lam, x):
    n = matrix.rows
    return (matrix.charpoly(x).as_expr() == x**n - lam
            and matrix**n == lam * sp.eye(n))


def check_companions():
    lam, x = sp.symbols("lam x")
    a = companion(4, lam)
    b = sp.Matrix([[0, 0, 0, lam], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])
    c = companion(3, lam)
    for m in (a, b, c):
        if not has_cover(m, lam, x):
            raise AssertionError("incorrect cyclic companion")
    reversal = sp.eye(4)[::-1, :]
    if a[0, 1] == b[0, 1] or b != reversal * a * reversal:
        raise AssertionError("expect distinct matrices related by basis reversal")

    # A missing shift edge in the former raw-graph example made it singular.
    broken = b.copy()
    broken[2, 1] = 0
    if has_cover(broken, lam, x) or broken.det() != 0:
        raise AssertionError("broken shift must be rejected")
    return a, b, c


def main():
    a, b, c = check_companions()
    row = (0, Fraction(1, a.rows), Fraction(1, c.rows))
    if row != (0, Fraction(1, 4), Fraction(1, 3)) or b.rows != a.rows:
        raise AssertionError("unexpected exponents on the regular, C4 and R3 branches")
    print("Puiseux exponents on assigned branches", row)
    print("Two different matrices have the same cover and are permutation-conjugate.")
    print("The finite resolvent exists. A physical assignment and mass coefficients remain open.")
    print("PASS_LEPTON_PUISEUX_UNIQUENESS_OBSTRUCTION")


if __name__ == "__main__":
    main()
