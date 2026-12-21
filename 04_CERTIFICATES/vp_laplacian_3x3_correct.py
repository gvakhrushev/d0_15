#!/usr/bin/env python3
"""D0-LAPLACIAN-SPECTRUM-FIX-001. Book 02 §02.18.4.

Compute the polynomials of both operators directly. The assignment of
an eigenvalue to a cosmological observable needs additional dynamics.
"""
from fractions import Fraction as F
from math import isqrt


def transition(parts):
    return [[F(n, sum(parts)-m) if i != j else F(0)
             for j, n in enumerate(parts)] for i, m in enumerate(parts)]


def charpoly(matrix):
    """Monic cubic, in descending order."""
    (a, b, c), (d, e, f), (g, h, i) = matrix
    minors = a*e - b*d + a*i - c*g + e*i - f*h
    det = a*(e*i - f*h) - b*(d*i - f*g) + c*(d*h - e*g)
    return 1, -a-e-i, minors, -det


def golden_remainder(coeffs):
    """Constant and linear coefficients modulo x²+x−1."""
    a = b = 0
    for coeff in coeffs:
        a, b = b + coeff, a - b
    return a, b


def verify(matrix):
    if any(sum(row) != 1 or min(row) < 0 for row in matrix):
        raise ValueError("invalid transition probabilities")
    laplacian = [[(i == j) - x for j, x in enumerate(row)] for i, row in enumerate(matrix)]
    p, q = charpoly(matrix), charpoly(laplacian)
    # (x−1)(x²+x+t) and x(x²−3x+2+t).
    t = -p[-1]
    if t != F(39, 160) or p != (1, 0, t-1, -t) or q != (1, -3, 2+t, 0):
        raise ValueError(f"unexpected characteristic polynomials {p}, {q}")
    if 1-4*t != 9-4*(2+t) or 1-4*t != F(1, 40):
        raise ValueError("wrong common discriminant")
    # x²+x−1 is irreducible over Q since 2² < 5 < 3².
    for poly in p, q:
        if golden_remainder(poly) == (0, 0):
            raise ValueError("unexpected golden factor")
    # Bound sqrt(10) on both sides by integer square root. All endpoints
    # must give the same eight decimal places for the two Laplacian roots.
    scale = 10**10
    floor = isqrt(10*scale**2)
    for n in floor, floor + 1:
        offset = F(n, 40*scale)
        roots = (F(3, 2)-offset, F(3, 2)+offset)
        if tuple(round(r * 10**8) for r in roots) != (142094306, 157905694):
            raise ValueError("rounding bound")
        if not all(abs(1-r) < 1 for r in roots):
            raise ValueError("transport magnitude")
    return p, q


if __name__ == "__main__":
    p, q = verify(transition((9, 11, 13)))
    print("PASS_M_ROW_STOCHASTIC")
    print("PASS_M_SPECTRUM", p, "roots 1 and -1/2 ± √10/40")
    print("PASS_S_DE_WINDOW_IS_I_MINUS_M", q, "roots 0, 1.42094306, 1.57905694 (rounded)")
    print("PASS_PHI_INV_IS_DIFFERENT_OPERATOR", golden_remainder(p), golden_remainder(q))
    print("PASS_LAPLACIAN_3X3_CORRECT")
