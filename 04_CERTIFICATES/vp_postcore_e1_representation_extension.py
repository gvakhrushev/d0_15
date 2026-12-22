#!/usr/bin/env python3
"""E1. Count even matrix units for all degree-compatible diagonal involutions."""
from fractions import Fraction as F
from itertools import permutations, product

from scene_history import check
from vp_root_r1_representation_reconstruction import decomposition
from vp_sm_hypercharge_row_owner import Yof, cubic, lin


def grading_counts():
    mult, _ = decomposition()
    rank = mult[0]
    signatures, fixed = {}, {}
    permutations3 = tuple(permutations(range(rank)))
    check((0,1,2) in permutations3 and (1,0,2) in permutations3, "coordinate changes")
    for signs in product((-1, 1), repeat=rank):
        p, q = signs.count(1), signs.count(-1)
        # E_ij commutes with diag(signs) precisely on equal-sign pairs.
        count = sum(a == b for a,b in product(signs, repeat=2)) + len(mult) - 1
        check(count == p*p + q*q + 3, "wrong matrix-unit count")
        signatures[p,q] = count
        orbit = {tuple(signs[i] for i in perm) for perm in permutations3}
        check(all(v.count(1) == p for v in orbit), "signature changed on relabelling")
        if len(orbit) == 1:
            fixed[signs] = count
        elif signs == (1,1,-1):
            check((1,-1,1) in orbit and len(orbit) == 3, "non-scalar orbit")
    check(signatures == {(0,3):12, (1,2):8, (2,1):8, (3,0):12}, "missing signature")
    check(fixed == {(-1,-1,-1):12, (1,1,1):12}, "permutation invariance at fixed degree")
    return signatures


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Fixed grading and invariant count are different conditions.")
    print("PASS_GRADINGS", grading_counts())
    print("FAIL_UNIQUENESS_CLAIMED_REJECTED  The unconstrained signatures give two counts.")
    # These equations use the five charges alone and have no grading argument.
    row = Yof(F(1,6), F(-1,2))
    check(not any(lin(row)) and cubic(row) == 0, "charge equations")
    check(cubic(dict(row, e=0)) != 0, "damaged charge row")
    print("PASS_SEPARATE_CHARGES  The charge equations alone cannot test a grading.")
    print("PASS_POSTCORE_E1_REPRESENTATION_EXTENSION")


if __name__ == "__main__":
    main()
