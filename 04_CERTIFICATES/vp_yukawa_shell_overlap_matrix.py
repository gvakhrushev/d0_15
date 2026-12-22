#!/usr/bin/env python3
"""A specified path on three shells. Its nearest-neighbour matrix has rank two."""
from sympy import Matrix, eye, kronecker_product
from vp_charged_lepton_transfer_certificate import REFERENCE

SHELLS = (9, 11, 13)


def shell_overlap():
    return Matrix(3, 3, lambda i, j: int(abs(SHELLS[i] - SHELLS[j]) == 2))


def valid(m):
    return (m == m.T and m[0, 1] == m[1, 2] == 1 and m.row(0) == m.row(2)
            and m[:2, :2].det() == -1 and m.rank() == 2
            and m.charpoly().all_coeffs() == [1, 0, -2, 0])


def main():
    m = shell_overlap()
    if not valid(m) or valid(eye(3)):
        raise AssertionError("expected a rank-two path adjacency")
    for entry in (0, 246, REFERENCE):
        other = m.copy()
        other[0, 1] = other[1, 0] = entry
        if valid(other):
            raise AssertionError(f"accepted a changed shell weight {entry}")
    # Operators on different tensor factors commute. A projector acting
    # on one end of the path distinguishes the same-factor case.
    lift = kronecker_product(eye(2), m)
    for p in (eye(2), Matrix.diag(1, 0)):
        projected = kronecker_product(p, eye(3))
        if lift*projected != projected*lift:
            raise AssertionError("separate-factor commutator")
    end = Matrix.diag(1, 0, 0)
    if end*m == m*end:
        raise AssertionError("same-factor control commutes")
    print("PASS_MATRIX_RANK_TWO and characteristic polynomial x(x^2-2)")
    print("PASS_YUKAWA_SHELL_OVERLAP_MATRIX")


if __name__ == "__main__":
    main()
