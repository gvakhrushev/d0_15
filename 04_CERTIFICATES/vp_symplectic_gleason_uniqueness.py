#!/usr/bin/env python3
"""Book 01 §01.17.1a. What the quarter-turn determines in the quadratic class."""
from sympy import Matrix, Poly, symbols


def check(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def main():
    x, y, a, b, c = symbols("x y a b c")
    z = Matrix([x, y])
    turn = Matrix([[0, -1], [1, 0]])
    shear = Matrix([[1, 1], [0, 1]])
    check((turn.det(), turn**2), (1, -Matrix.eye(2)))
    check(shear.det(), 1)

    def q(v):
        u, w = v
        return a * u**2 + b * u * w + c * w**2

    gap = Poly(q(turn * z) - q(z), x, y)
    check([gap.coeff_monomial(t) for t in (x**2, x*y, y**2)], [c-a, -2*b, a-c])
    check(gap.as_expr().subs({a: 1, b: 0, c: 1}), 0)
    check(gap.eval((1, 0)).subs({a: 1, b: 0, c: 0}), -1)
    check(gap.eval((1, 1)).subs({a: 1, b: 1, c: 1}), -2)
    # Equal determinant alone does not give the same invariant form.
    v = Matrix([0, 1])
    check(((shear*v).dot(shear*v), v.dot(v)), (2, 1))
    # Without the quadratic hypothesis a quarter-turn admits other responses.
    fourth = lambda u: sum(t**4 for t in u)
    check(fourth(turn*z), fourth(z))
    check(fourth(2*v), 16 * fourth(v))
    print("PASS_SYMPLECTIC_GLEASON_UNIQUENESS  within quadratic forms, free scale")


if __name__ == "__main__":
    main()
