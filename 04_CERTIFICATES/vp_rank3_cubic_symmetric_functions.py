#!/usr/bin/env python3
"""D0-RANK3-CUBIC-SYMMETRIC-FUNCTIONS-001. Compute the cubic from the part sizes."""
import sympy as sp


def quotient(parts):
    return sp.Matrix(3, 3, lambda i, j: 0 if i == j else parts[j])


def main():
    a, b, c, x = sp.symbols("a b c x")
    matrix = quotient((a, b, c))
    poly = matrix.charpoly(x).as_expr()
    edges = a*b + b*c + c*a
    if sp.expand(2*edges - ((a+b+c)**2 - a**2 - b**2 - c**2)) != 0:
        raise AssertionError("Failed edge count")
    if sp.expand(poly - (x**3 - edges*x - 2*a*b*c)) != 0:
        raise AssertionError("Incorrect quotient polynomial")
    disc = sp.discriminant(poly, x)
    if sp.expand(disc - (4*edges**3 - 108*(a*b*c)**2)) != 0:
        raise AssertionError("Incorrect discriminant")
    scene = {a: 9, b: 11, c: 13}
    if poly.subs(scene) != x**3 - 359*x - 2574 or disc.subs(scene) != 6185264:
        raise AssertionError("Unexpected scene coefficients or repeated root")
    # At equal sizes the negative root becomes double.
    if sp.expand(poly.subs({b: a, c: a}) - (x-2*a)*(x+a)**2) != 0:
        raise AssertionError("Equal-size control failed")
    print("PASS_RANK3_CUBIC_SYMMETRIC_FUNCTIONS", poly.subs(scene), disc.subs(scene))


if __name__ == "__main__":
    main()
