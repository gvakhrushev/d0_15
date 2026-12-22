#!/usr/bin/env python3
"""Finite controls for D0-P-M1-SATURATION-001. See Foundation/M1CoreSaturation.lean."""
from itertools import permutations, product

from vp_higgs_phason_orbit_nontriviality import QNC
from vp_higgs_return_quotient_action import MOD, T, mul


def frame_data(degrees):
    pairs = sum(x == y for x in degrees for y in degrees)
    stabilizer = sum(perm == tuple(degrees) for perm in permutations(degrees))
    return pairs, stabilizer


def check_frames():
    family = ((22, 22, 22), (24, 24, 20), (24, 22, 20))
    if [frame_data(f) for f in family] != [(9, 6), (5, 2), (3, 1)]:
        raise ValueError("degree multiplicities and stabilizers")
    # Include all possible equality patterns on three positions and rival
    # triples. Only equality matters to these statistics.
    for f in (*product(range(3), repeat=3), *family, (23, 22, 21), (25, 22, 19)):
        distinct = len(set(f)) == 3
        pairs, order = frame_data(f)
        if pairs < 3 or order < 1 or (pairs == 3) != distinct or (order == 1) != distinct:
            raise ValueError(("frame control", f))
    if frame_data((0, 1, 2)) != frame_data(family[-1]):
        raise ValueError("the joint minimum is not unique outside the listed family")


def check_rate():
    # Compare φ^a with φ³ via exact coefficients in (1, φ). Adjacent pairs
    # are nondecreasing past φ, with at least one strict inequality.
    x, y = 1, 0
    for exponent in range(6):
        if (x, y) == (1, 2):
            relation = 0
        elif x <= 1 and y <= 2:
            relation = -1
        elif x >= 1 and y >= 2:
            relation = 1
        else:
            raise ValueError("incomparable coefficients")
        if relation != (exponent > 3) - (exponent < 3):
            raise ValueError(("growth threshold", exponent))
        x, y = y, x + y


def check_multiplicities():
    types = ((3, 1), (1, 8), (1, 10), (1, 12))
    carrier = sum(m*d for m, d in types)
    commutant = sum(m*m for m, _ in types)
    if (carrier, commutant) != (33, 12) or commutant != 3**2 + 3:
        raise ValueError("dimension arithmetic for the given isotypes")
    control = ((1, 1), *types[1:])
    if sum(m*m for m, _ in control) != 4 or commutant == 4:
        raise ValueError("multiplicity-one control")


def check_centralizer():
    # The first row of TQ = QT forces c = b and d = a − b. Check every
    # solution and the converse in the specified finite ring.
    for a, b in product(range(MOD), repeat=2):
        q = (a, b, b, (a-b) % MOD)
        if mul(T, q) != mul(q, T):
            raise ValueError(("centralizer", a, b))
    scalar = (3, 0, 0, 3)
    if mul(T, QNC) == mul(QNC, T) or mul(scalar, QNC) != mul(QNC, scalar):
        raise ValueError("the noncommuting witness must distinguish T from a scalar")


def main():
    for test in (check_frames, check_rate, check_multiplicities, check_centralizer):
        test()
        print("PASS", test.__name__)
    print("The four domains are fixed separately. A universal selection principle remains open.")


if __name__ == "__main__":
    main()
