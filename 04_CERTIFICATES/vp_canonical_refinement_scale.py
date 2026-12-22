#!/usr/bin/env python3
"""Exact ratio for Lambda(N) = phi^N. Keep raw counts and fitted normalizations separate."""
from golden_arithmetic import F, mul, powphi, positive, value
from vp_inductive_spectral_triple_isometric_leg import check, levels


def perron_ratios(scales):
    return (len(scales) >= 2 and all(x != (0, 0) for x in scales)
            and all(mul(x, powphi(1)) == y for x, y in zip(scales, scales[1:])))


def refinement(scales, inputs):
    return inputs == {"base", "Perron ratio"} and perron_ratios(scales)


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Test the prescribed Perron scale.")
    inputs = {"base", "Perron ratio"}
    seq = [powphi(n) for n in range(6)]
    check(refinement(seq, inputs), "Perron recurrence")
    print("PASS_RATIO_PHI  Exact geometric sequence.")
    counts = [len(x + y) for x, y in levels(5)]
    ratios = [F(y, x) for x, y in zip(counts, counts[1:])]
    check(counts == [2, 3, 5, 8, 13, 21] and len(set(ratios)) > 1, "word counts")
    check(not perron_ratios([(x, 0) for x in counts]), "rational ratios conflated with phi")
    check(abs(ratios[3] - value(powphi(1))) < 0.02, "finite approximation")
    check(positive((ratios[3] + F(1, 50), -1)), "upper bound")
    print("PASS_WORD_RATIOS_VARY", *ratios)
    for tag, scales, assumptions in [
        ("ARBITRARY_PHI_POWER", [powphi(3 * n) for n in range(6)], inputs),
        ("IMPORTED_LENGTH", seq, inputs | {"Planck length"}),
        ("FITTED_DIMENSION", seq, inputs | {"fitted continuum dimension"}),
        ("ZERO_BASE", [(0, 0)] * 6, inputs),
    ]:
        check(not refinement(scales, assumptions), tag)
        print(f"FAIL_{tag}_REJECTED")
    print("PASS_CANONICAL_REFINEMENT_SCALE")


if __name__ == "__main__":
    main()
