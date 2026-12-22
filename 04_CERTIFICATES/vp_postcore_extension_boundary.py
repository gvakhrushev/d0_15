#!/usr/bin/env python3
"""Reproduce the five comparisons and count actual entries in the extension table."""
from golden_arithmetic import F, positive, powphi
from vp_postcore_extension_semantic_dependence import verify
from vp_root_r5_alpha_log_cesaro import MU2, check, reject, unit_coefficient


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check each claim on its own inputs.")
    nc = {a*a + b*b + 3 for a,b in [(2,1), (3,0)]}
    check(nc == {8, 12}, "neutral-current counts")
    print("PASS_E1", sorted(nc))
    c, d = powphi(3)
    check(positive((19-c, -d)), "minimum successor")
    print("PASS_E2  phi^3 < 19")
    check(positive((2, -1)), "coordinate comparison")
    print("PASS_E3  phi-1 < 1")
    check(F(1,4) < F(1,3), "orbit exponents")
    print("PASS_E4  1/4 < 1/3")
    coeff = unit_coefficient()
    check(float(MU2) - coeff > 1, "unit coefficient")
    print("PASS_E5  Unit coefficient below the supplied target.")
    check(verify("post_core_extension_dependence") == 2, "edge count")
    print("PASS_EDGES")
    check(len(nc) != 1, "false unique outcome")
    print("FAIL_UNIQUE_SURVIVOR_REJECTED  The two tested signatures have different counts.")
    reject(normalization=float(MU2)/coeff)
    print("FAIL_INTERNAL_RESIDUE_MU2_REJECTED")
    print("PASS_POSTCORE_EXTENSION_BOUNDARY")


if __name__ == "__main__":
    main()
