#!/usr/bin/env python3
"""Finite statements of D0.Claims.Signature31Split.signature_31_split."""
from sympy import Matrix, eye, ones


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    zones = [0]*9 + [1]*11 + [2]*13
    adjacency = Matrix(33, 33, lambda i, j: int(zones[i] != zones[j]))
    indicators = Matrix(33, 3, lambda i, j: int(zones[i] == j))
    hollow = ones(3) - eye(3)
    assert adjacency == indicators * hollow * indicators.T
    assert hollow.det() == 2 and adjacency.rank() == 3
    print("PASS_ADJACENCY_RANK  rank=3")

    T = Matrix([[0, 1], [1, -1]])
    assert (T.trace(), T.det()) == (-1, -1)
    assert T**2 + T == eye(2)
    f = lambda x: x*x + x - 1
    assert f(0) < 0 < f(1) and f(-1) < 0 < f(-2)
    assert T * Matrix([[1, 1], [1, 0]]) == eye(2)
    print("PASS_TORAL_ROOTS  one contracting, one expanding, invertible")

    # A separate counterexample to the area implication in §06.36A.
    shear = Matrix([[1, 1], [0, 1]])
    J = Matrix([[0, 1], [-1, 0]])
    assert shear.T * J * shear == J
    assert shear.T * shear != eye(2) and (shear.T * shear)[0, 1] != 0
    print("PASS_AREA_CONTROL  symplectic shear changes lengths and angles")
    print("PASS_SIGNATURE_31_SPLIT  no spacetime metric selected by these identities")


if __name__ == "__main__":
    main()
