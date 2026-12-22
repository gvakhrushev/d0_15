#!/usr/bin/env python3
"""Distinguish growth from the extra ratio condition in Book 03."""
from golden_arithmetic import F, positive, powphi
from vp_canonical_refinement_scale import refinement
from vp_inductive_spectral_triple_isometric_leg import check


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Test strict increase separately from the ratio assumption.")
    golden = [powphi(n) for n in range(5)]
    binary = [(2**n, 0) for n in range(5)]
    for seq in (golden, binary):
        check(all(positive((c-a, d-b)) for (a,b),(c,d) in zip(seq, seq[1:])), "growth")
    check(positive((F(17, 10), -1)), "first-step difference must exceed 3/10")
    print("PASS_TWO_ADMISSIBLE_SCALES")
    print("PASS_SCALES_DISTINCT  Both increase and their first steps differ.")
    inputs = {"base", "Perron ratio"}
    check(refinement(golden, inputs) and not refinement(binary, inputs), "step ratio")
    for tag, assumed in [
        ("PHI_N_WITHOUT_SOURCE", {"base"}),
        ("EXTERNAL_SPECTRAL_DIM", inputs | {"external spectral dimension"}),
        ("DIRAC_FIT_NS", inputs | {"fit to n_s"}),
    ]:
        check(not refinement(golden, assumed), tag)
        print(f"FAIL_{tag}_REJECTED")
    print("PASS_VNEXT_CANONICAL_DIRAC_SCALE_SELECTION")


if __name__ == "__main__":
    main()
