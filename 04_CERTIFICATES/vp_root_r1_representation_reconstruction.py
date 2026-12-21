#!/usr/bin/env python3
"""R1. Decompose the permutation module and check the commutant dimension."""
from itertools import permutations

from scene_history import check
from vp_raw_self_reading_actual_aut_group import invariants


def decomposition():
    sizes, _, orbits, _ = invariants()
    # The constants of each part are three copies of the trivial representation.
    # The standard summands have dimension n_i-1 and act on separate factors.
    mult = (len(sizes),) + (1,) * len(sizes)
    dims = (1,) + tuple(n-1 for n in sizes)
    check(mult == (3, 1, 1, 1) and dims == (1, 8, 10, 12), "wrong multiplicities")
    check(sum(m*d for m,d in zip(mult,dims)) == sum(sizes) == 33, "carrier")
    check(sum(m*m for m in mult) == orbits == 12 and mult[0]**2 == 9, "commutant")
    return mult, dims


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Start with the three degree blocks and their pair action.")
    mult, dims = decomposition()
    print("PASS_CARRIER", mult, dims)
    names = set(permutations(range(mult[0])))
    check(len(names) == 6 and {(0, 1, 2), (1, 0, 2)} <= names, "label orders")
    print("PASS_COMMUTANT  Rank permits six label orders before any physical constraints.")
    try:
        invariants(extra_roles=("external field table",))
    except ValueError:
        print("FAIL_EXTERNAL_SM_TABLE_REJECTED")
    else:
        raise AssertionError("imported roles accepted as graph input")
    print("PASS_ROOT_R1_REPRESENTATION_RECONSTRUCTION")


if __name__ == "__main__":
    main()
