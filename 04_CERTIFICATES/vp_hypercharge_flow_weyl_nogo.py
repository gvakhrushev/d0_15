#!/usr/bin/env python3
"""Scope of D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001.

Check direct identifications with the three zone lines. The full edge
current problem has a different carrier and remains open.
"""

from fractions import Fraction
from itertools import permutations
from math import isqrt

import numpy as np
import sympy as sp


def quotient(sizes):
    return sp.Matrix(3, 3, lambda i, j: 0 if i == j else sizes[j])


def zone_permutations(sizes):
    return [p for p in permutations(range(3)) if all(sizes[p[i]] == sizes[i] for i in range(3))]


def main():
    sizes = (9, 11, 13)
    B = quotient(sizes)
    if B.rank() != 3 or B.rank() >= 2 + 1 + 1:
        raise AssertionError("zone dimension below the rank-four Cartan space")
    if len(zone_permutations(sizes)) != 1:
        raise AssertionError("only the identity should preserve all sizes")
    print("Three zone lines, trivial induced permutation action.")

    # Orthonormal indicators give D^(1/2) B D^(-1/2), not (B+B.T)/2.
    D = np.diag(np.sqrt(sizes))
    S = D @ np.array(B, dtype=float) @ np.linalg.inv(D)
    vals, vecs = np.linalg.eigh(S)
    if not (np.allclose(S, S.T) and np.allclose(vecs.T @ vecs, np.eye(3), atol=1e-10)
            and np.allclose(S @ vecs, vecs * vals)
            and len({round(abs(x), 3) for x in vals}) == 3):
        raise AssertionError("check the three orthogonal eigenlines of the true quotient")
    print("Distinct eigenvalues", vals, "with orthonormal eigenvectors.")

    charges = {Fraction(1, 6), Fraction(-1, 2), Fraction(-2, 3), Fraction(1, 3), 1, 0}
    if len(charges) <= len(sizes):
        raise AssertionError("six different charges cannot be values of one zone-constant function")

    x = sp.symbols("x")
    cubic = B.charpoly(x).as_poly()
    disc = int(cubic.discriminant())
    if (cubic.as_expr() != x**3 - 359*x - 2574 or not cubic.is_irreducible
            or disc != 6185264 or isqrt(disc)**2 == disc):
        raise AssertionError("expected irreducible cubic with nonsquare discriminant")
    if not np.allclose(vals**3 - 359*vals - 2574, 0, atol=1e-9):
        raise AssertionError("wrong symmetrisation")
    print("Galois group S3 acts on the roots. Zone permutations act trivially.")

    control = (11, 11, 11)
    if len(zone_permutations(control)) != 6 or quotient(control).eigenvals() != {22: 1, -11: 2}:
        raise AssertionError("equal zones should restore S3 and a repeated eigenvalue")
    print("PASS_HYPERCHARGE_FLOW_WEYL_NOGO for direct zone assignments only")


if __name__ == "__main__":
    main()
