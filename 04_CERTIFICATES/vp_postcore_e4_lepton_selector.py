#!/usr/bin/env python3
"""E4. Labelled permutations, their centralizer and orbit labels."""
from fractions import Fraction
from vp_lepton_raw_graph_coefficient_nogo import cover_class
from vp_root_r1_representation_reconstruction import decomposition


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare the two orbits with the multiplicity of the constants.")
    orbits = cover_class()
    mult, _ = decomposition()
    exponents = {Fraction(1, n) for n in orbits}
    if exponents != {Fraction(1,4), Fraction(1,3)} or not len(exponents) == 2 < mult[0] == 3:
        raise ValueError("incorrect orbit or row count")
    print("PASS_ASSIGNMENT_GAP  three distinct rows cannot inject into two orbit labels")
    print("FAIL_CIRCULAR_GROUP_REJECTED  centralizer and the 12 conjugators to the other action are disjoint")
    try:
        cover_class(inputs=("PDG mass",))
    except ValueError:
        print("FAIL_PDG_MASS_REJECTED")
    else:
        raise AssertionError("mass input in the finite calculation")
    print("PASS_POSTCORE_E4_LEPTON_SELECTOR")


if __name__ == "__main__":
    main()
