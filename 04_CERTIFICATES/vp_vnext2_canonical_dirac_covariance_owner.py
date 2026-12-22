#!/usr/bin/env python3
"""Conditional ratio identities. The choice of the scale on scene histories is open."""
from golden_arithmetic import F, mul, powphi
from vp_canonical_refinement_scale import perron_ratios
from vp_inductive_spectral_triple_isometric_leg import check


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Assume the specific scale lambda0 * phi^N.")
    for base in (F(37, 10), 1, 100, F(1, 4), F(73, 10)):
        seq = [mul((base, 0), powphi(n)) for n in range(9)]
        check(perron_ratios(seq), "step ratio")
        for n in range(4):
            composed = seq[n]
            for k in range(1, 5):
                composed = mul(composed, powphi(1))
                check(composed == seq[n+k] == mul(seq[n], powphi(k)), "composition")
    print("PASS_COCYCLE_CONSTANT_PHI")
    print("PASS_BASE_INDEPENDENT")
    print("PASS_COCYCLE_COMPOSITION")
    for n in range(1, 5):
        power = powphi(0)
        for k in range(1, 4):
            power = mul(power, powphi(n))
            check(power == powphi(k*n), "powers on the same diagonal basis")
    print("PASS_OPERATOR_POWER  Scalar power identity only.")
    check(not perron_ratios([(1, 0), (2, 0)]), "binary scale mismatch")
    print("FAIL_TWO_LADDER_REJECTED")
    print("PASS_VNEXT2_CANONICAL_DIRAC_COVARIANCE_OWNER  Conditional. Scene selection remains open.")


if __name__ == "__main__":
    main()
