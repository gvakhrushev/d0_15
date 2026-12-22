#!/usr/bin/env python3
"""D0-PMNS-SEAM-TOPOLOGY-001. Test the old window and its identification with 1σ."""
from vp_pmns_delta0_nufit import DELTA0, JUNO, LEGACY, NUFIT, VALUES, compare


def distance(x, datum):
    center, width = datum
    return abs(x-center)/width


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled")
    # Replay the original calculation, retaining its tolerances and all controls.
    legacy = (JUNO[0], LEGACY[1], LEGACY[2])
    residuals = [distance(x, datum) for x, datum in zip(VALUES, legacy)]
    assert all(x < 1 for x in residuals)
    print("Historical ratios to project tolerances (12,13,23)", residuals)
    fixed_12 = distance(1/3 - 2*DELTA0, legacy[0])
    fixed_23 = distance(1/2 + DELTA0**2/2, legacy[2])
    assert fixed_12 > 2.5 and fixed_23 > 2.5
    alternative = 1/3 - DELTA0/4
    assert all(distance(alternative, datum) < 1 for datum in JUNO)
    print("Different degree and coefficient also fit the two JUNO intervals", alternative)

    # Test the stronger claim against the quoted errors, using identical central values.
    table = NUFIT["6.0 IC19 without SK"]
    _, reactor, atmospheric = compare(VALUES, table)
    assert (table[1][0], table[2][0]) == (legacy[1][0], legacy[2][0])
    assert not reactor and atmospheric, "recheck the original 1σ claim against Table 1"
    ratio = (VALUES[1]-table[1][0])/table[1][2]
    assert 1.09 < ratio < 1.10
    print(f"REJECTED all three inside 1σ. Reactor displacement / upper error = {ratio:.6f}")
    print("PASS_PMNS_SEAM_TOPOLOGY arithmetic only. Coefficient choice and CP phase remain open.")


if __name__ == "__main__":
    main()
