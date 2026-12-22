#!/usr/bin/env python3
"""D0-LEPTON-CYCLIC-GENERATOR-001. Cycle order versus ramification."""

from sympy import Matrix, eye, symbols

from vp_lepton_puiseux_uniqueness_obstruction import companion, has_cover


def main():
    x, lam, z, t = symbols("x lam z t")
    for n in (3, 4):
        first, second = companion(n, lam), companion(n, lam**n)
        if not has_cover(first, lam, x) or not has_cover(second, lam**n, x):
            raise ArithmeticError("companion polynomial")
        if first == second or any(first.subs(lam, k) != second.subs(lam, k) for k in (0, 1)):
            raise ArithmeticError("distinct families must agree at both endpoints")

        cycle = first.subs(lam, 1)
        poly = cycle.charpoly(x)
        if poly.gcd(poly.diff()).degree() or (eye(n) - z*cycle).det() != 1 - z**n:
            raise ArithmeticError("simple spectrum and cycle determinant")
        basis = eye(n)
        basis[0, 1] = 2
        if (basis*cycle*basis.inv()).charpoly(x) != poly:
            raise ArithmeticError("similarity invariant")

        # Set lambda=t^n. A root of the first cover has order 1 in t and
        # a root of the second has order n, i.e. exponents 1/n and 1 in lambda.
        for family, r in ((first, 1), (second, n)):
            equation = family.charpoly(x).as_expr().subs(lam, t**n)
            if equation.subs(x, t**r) != 0 or equation.subs(x, t**(n+1-r)) == 0:
                raise ArithmeticError("wrong root order")
        print(f"n={n} same cycle at 1 and same nilpotent at 0, exponents 1/{n} and 1")

    a, b = eye(2), Matrix([[1, 1], [0, 1]])
    if a.charpoly(x) != b.charpoly(x) or (a-eye(2)).rank() == (b-eye(2)).rank():
        raise ArithmeticError("a repeated root permits distinct Jordan types")
    print("PASS D0-LEPTON-CYCLIC-GENERATOR-001. The exponent requires the family.")


if __name__ == "__main__":
    main()
