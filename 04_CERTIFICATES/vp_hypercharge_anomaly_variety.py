#!/usr/bin/env python3
"""D0-HYPERCHARGE-ANOMALY-VARIETY-2DIM-001. Six fixed fields over Q."""

from sympy import Matrix, expand, symbols, zeros

MULT = (6, 3, 3, 2, 1, 1)
LINEAR = Matrix([MULT, (3, 0, 0, 1, 0, 0), (2, 1, 1, 0, 0, 0)])
Y = Matrix([1, -4, 2, -3, 6, 0]) / 6
BL = Matrix([1, -1, -1, -3, 3, 3]) / 3


def check(condition, reason):
    if not condition:
        raise ArithmeticError(reason)


def cubic(x):
    return expand(sum(m * q**3 for m, q in zip(MULT, x)))


def free(x):
    return (LINEAR * x).expand() == zeros(3, 1) and cubic(x) == 0


def charges(q, t, s):
    return Matrix([q, -q + t, -q - t, -3*q, 3*q + s, 3*q - s])


def main():
    q, t, s, a, b = symbols("q t s a b")
    x = charges(q, t, s)
    # Three independent parameters in a kernel of dimension three.
    check(LINEAR[:, [0, 1, 4]].det() == 3 and LINEAR.rank() == 3, "linear rank")
    check(LINEAR*x == zeros(3, 1) and x.jacobian([q, t, s]).rank() == 3, "kernel")
    check(expand(cubic(x) - 18*q*(s-t)*(s+t)) == 0, "cubic factorization")
    for row in (charges(0, t, s), charges(q, t, t), charges(q, t, -t)):
        check(free(row), "missing plane")
    check(not free(charges(1, 0, 1)), "lost cubic constraint")

    check(Matrix.hstack(Y, BL).rank() == 2, "independence")
    check((a*Y + b*BL - charges(a/6 + b/3, -a/2, a/2)).expand() == zeros(6, 1),
          "wrong singlet branch")
    check(free(a*Y + b*BL), "mixed cubic coefficients")
    other = Y.copy()
    other.row_swap(1, 2)
    check(free(other) and cubic(Y + other) != 0, "two zeros need not span zeros")
    print("PASS_VP_HYPERCHARGE_ANOMALY_VARIETY rank 3, cubic 18q(s-t)(s+t), three planes")


if __name__ == "__main__":
    main()
