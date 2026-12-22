#!/usr/bin/env python3
"""D0-FROBENIUS-DIVISION-3D-001. Hamilton coordinates and the imaginary factor."""

from itertools import product

from sympy import Matrix, eye


def qmul(x, y):
    a1, b1, c1, d1 = x
    a2, b2, c2, d2 = y
    return (
        a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2,
        a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2,
        a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2,
        a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2,
    )


def main():
    basis = [tuple(row) for row in eye(4).tolist()]
    one, i, j, k = basis
    if any(qmul(u, one) != u or qmul(one, u) != u for u in basis):
        raise ArithmeticError("real unit")
    if any(qmul(qmul(u, v), w) != qmul(u, qmul(v, w)) for u, v, w in product(basis, repeat=3)):
        raise ArithmeticError("associativity on basis triples")
    for u, v, w in ((i, j, k), (j, k, i), (k, i, j)):
        if qmul(u, u) != (-1, 0, 0, 0) or qmul(u, v) != w or qmul(v, u) != tuple(-x for x in w):
            raise ArithmeticError("Hamilton relations")
    if Matrix([i, j, k])[:, 1:].det() != 1 or any(v[0] for v in (i, j, k)):
        raise ArithmeticError("imaginary basis")
    if Matrix([i, j, qmul(j, j)])[:, 1:].rank() != 2:
        raise ArithmeticError("a real third vector cannot replace k")
    print("PASS_FROBENIUS_DIVISION_3D integral quaternion arithmetic and rank 3")


if __name__ == "__main__":
    main()
