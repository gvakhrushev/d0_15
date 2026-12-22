#!/usr/bin/env python3
"""The integral basis change in Book 01, §01.14."""

from sympy import Matrix, eye, symbols, zeros

T = Matrix([[0, 1], [1, -1]])
C = Matrix([[0, -1], [1, 0]])
M = Matrix([[1, 1], [1, 0]])


def require(test, reason):
    if not test:
        raise ValueError(reason)


def conjugate(c):
    require(abs(c.det()) == 1, "basis is not unimodular")
    return c * T * c.inv()


def main():
    x = symbols("x")
    require(C.det() == 1 and conjugate(C) == -M, "signed conjugacy")
    require(T.trace() == T.det() == -1, "trace or determinant")
    require(T.charpoly(x).as_expr() == x**2 + x - 1, "characteristic polynomial")
    require(T**2 + T - eye(2) == zeros(2), "quadratic relation")
    require(T**44 != eye(2), "return modulus mistaken for a period")
    require(conjugate(eye(2)) != -M, "unused basis")
    try:
        conjugate(2*C)
    except ValueError:
        pass
    else:
        raise AssertionError("rational similarity accepted as integral")
    print("PASS_TORAL_INTEGRAL_CONJUGACY")


if __name__ == "__main__":
    main()
