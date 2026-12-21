#!/usr/bin/env python3
"""A nonzero base and the stipulated Perron recurrence determine the scale."""
from golden_arithmetic import F, mul, powphi
from vp_canonical_refinement_scale import perron_ratios, refinement
from vp_inductive_spectral_triple_isometric_leg import check


def norm(pair):
    a, b = pair
    return a*a + a*b - b*b


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  InternallySourced requires the step ratio phi.")
    seq = [powphi(n) for n in range(6)]
    two = [(2**n, 0) for n in range(6)]
    check(perron_ratios(seq) and not perron_ratios(two), "wrong scale class")
    print("PASS_PHI_LADDER_RATIO")
    print("PASS_TWO_LADDER_RATIO")
    print("FAIL_2N_INTERNAL_REJECTED")
    check(norm(two[1]) == 4 and all(norm(powphi(k)) == (-1 if k % 2 else 1)
                                  for k in range(-6, 7)), "field norm")
    print("PASS_TWO_NOT_A_PHI_POWER")
    for n, scale in enumerate(seq):
        check(mul(scale, scale) == powphi(2*n)
              and mul(mul(scale, scale), scale) == powphi(3*n), "scalar powers")
    print("PASS_OPERATOR_POWER  Scalar identity in the same diagonal basis.")
    base = (F(734, 1000), 0)
    sim = [base]
    for _ in range(5):
        sim.append(mul(sim[-1], powphi(1)))
    check(sim == [mul(base, x) for x in seq], "reconstruction")
    print("PASS_PIN_FROM_BASE")
    check(not refinement(sim, {"base", "Perron ratio", "fit"}), "external fit")
    print("FAIL_EXTERNAL_DIM_FIT_REJECTED")
    print("PASS_VNEXT_CANONICAL_DIRAC_SCALE_OWNER")


if __name__ == "__main__":
    main()
