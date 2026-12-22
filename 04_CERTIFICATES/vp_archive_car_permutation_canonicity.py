#!/usr/bin/env python3
"""All role permutations on the ordered exterior basis of the four-mode CAR."""

from itertools import combinations, permutations

from vp_archive_car_relations import (
    FOCK_DIM, ROLES, construct_annihilation_matrix, is_identity_matrix,
    mat_mul, transpose,
)


def exterior_matrix(permutation, signed=True):
    matrix = [[0] * FOCK_DIM for _ in range(FOCK_DIM)]
    for state in range(FOCK_DIM):
        image = [permutation[r] for r in ROLES if (state >> r) & 1]
        # Reordering an exterior product contributes one sign per inversion.
        inversions = sum(i > j for i, j in combinations(image, 2))
        row = 0
        for i in image:
            row |= 1 << i
        matrix[row][state] = -1 if signed and inversions % 2 else 1
    return matrix


def intertwines(permutation, signed=True):
    u = exterior_matrix(permutation, signed)
    if not is_identity_matrix(mat_mul(transpose(u), u)):
        return False
    for r in ROLES:
        c = construct_annihilation_matrix(r)
        d = construct_annihilation_matrix(permutation[r])
        for left, right in ((c, d), (transpose(c), transpose(d))):
            if mat_mul(u, left) != mat_mul(right, u):
                return False
    return True


def main():
    perms = list(permutations(ROLES))
    if len(perms) != 24 or not all(intertwines(p) for p in perms):
        raise AssertionError("a signed permutation failed to intertwine the CAR matrices")
    if intertwines((0, 0, 1, 1)):
        raise AssertionError("a many-to-one map passed as an isometry")
    if intertwines((1, 0, 2, 3), signed=False):
        raise AssertionError("unsigned transposition escaped the sign control")
    print("PASS_CAR_PERMUTATION_CANONICITY permutations=24 operators=8 states=16")


if __name__ == "__main__":
    main()
