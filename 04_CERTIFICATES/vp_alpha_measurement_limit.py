#!/usr/bin/env python3
"""D0-ALPHA-MEASUREMENT-LIMIT-001. Historical bracketing and a separate future test."""
from decimal import Decimal as D
from vp_seam_holonomy_alpha import CODATA_2018, CODATA_2022, holonomy_alpha_inv

# Preserve the published nine-decimal centre and the original fixed threshold.
CENTRE = D("137.035999151")
REACH = D("0.000000093")


def within_reach(value):
    return abs(value - CENTRE) < REACH


def main() -> int:
    print("STRUCTURE_FIXED_BEFORE_NUMBER: fixed 2018 and 2022 editions, gap strictly below 93e-9.")
    earlier, later = D(str(CODATA_2018)), D(str(CODATA_2022))
    if D(f"{holonomy_alpha_inv():.9f}") != CENTRE:
        raise ValueError("proposed formula no longer gives the registered centre")
    if not (earlier < CENTRE < later and later - earlier == REACH):
        raise ValueError("historical bracket changed")
    if not (within_reach(earlier) and within_reach(later)):
        raise ValueError("historical comparison failed")
    print(f"PASS_BRACKETED_WITHIN_BAND gaps {CENTRE-earlier} and {later-CENTRE}")
    for sign in (-1, 1):
        if (not within_reach(CENTRE + sign * (REACH - D('1e-9')))
                or within_reach(CENTRE + sign * REACH) or within_reach(CENTRE + sign * D('5e-7'))):
            raise ValueError("incorrect strict boundary")
    print("FAIL_OUTSIDE_BAND_WOULD_BE_DEAD both edges and both outside controls rejected")
    print("Future value untested. The inter-edition shift is a proposed tolerance, not an uncertainty.")
    print("PASS_ALPHA_MEASUREMENT_LIMIT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
