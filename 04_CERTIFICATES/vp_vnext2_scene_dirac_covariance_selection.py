#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import check, counts, edges, rows


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    from golden_arithmetic import mul, powphi
    from vp_canonical_refinement_scale import perron_ratios

    for rule in (True, False):
        t = sum(map(len, rows(rule)))
        check(t*t != t*len(edges) + len(edges)**2, "raw depth ratio confused with phi")
    for base in (1, 2, 33):
        seq = [mul((base, 0), powphi(n)) for n in range(6)]
        check(perron_ratios(seq), "base dependence")
        seq[-1] = mul((2, 0), seq[-2])
        check(not perron_ratios(seq), "violated recurrence")
    print("PASS_CONDITIONAL_RATIO  The stipulated recurrence cancels the base.")
    print("FAIL_FORCED_WITHOUT_RULE_REJECTED  Neither raw path-count ratio is phi.")
    print("MISSING_ARTIFACT  Justify the scale law of the physical operator.")
    print("PASS_VNEXT2_SCENE_DIRAC_COVARIANCE_SELECTION")


if __name__ == "__main__":
    main()
