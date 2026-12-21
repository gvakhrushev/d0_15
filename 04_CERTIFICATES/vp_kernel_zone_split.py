#!/usr/bin/env python3
"""D0-KERNEL-ZONE-SPLIT-001. Adjacency rank and a basis of its kernel over Q."""

from sympy import Matrix, eye, zeros

SIZES = (9, 11, 13)
N = sum(SIZES)
ZONE = [z for z, size in enumerate(SIZES) for _ in range(size)]
A = Matrix(N, N, lambda i, j: int(ZONE[i] != ZONE[j]))
SUMS = Matrix(3, N, lambda z, j: int(z == ZONE[j]))


def main():
    if N != 33 or sum(A) != 2*359 or A.rank() != 3 or SUMS.rank() != 3:
        raise ArithmeticError("wrong size or rank")
    basis = eye(N)
    differences = []
    for z in range(3):
        base = ZONE.index(z)
        block = [basis[:, base] - basis[:, i] for i in range(N) if ZONE[i] == z and i != base]
        if len(block) != (8, 10, 12)[z]:
            raise ArithmeticError("wrong zone size")
        differences.extend(block)
    d = Matrix.hstack(*differences)
    if d.rank() != 30 or A*d != zeros(N, 30) or SUMS*d != zeros(3, 30):
        raise ArithmeticError("differences must span both kernels")
    d[:, 0] = d[:, 1]
    if d.rank() != 29 or A*d != zeros(N, 30):
        raise ArithmeticError("kernel membership alone does not prove independence")
    print("PASS_KERNEL_ZONE_SPLIT rank 3, common kernel basis 8 + 10 + 12")


if __name__ == "__main__":
    main()
