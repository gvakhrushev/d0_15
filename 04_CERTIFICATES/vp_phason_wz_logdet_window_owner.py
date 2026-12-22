#!/usr/bin/env python3
"""Distinguish the two exact graph scales from the derivative of an unspecified loop."""
import math

from vp_logdet_window_scale_owner import LOWER, UPPER, main as check_spectrum
from vp_sde_feedback_reduction import main as check_tangents


def main():
    if check_spectrum() or check_tangents():
        raise AssertionError("Invalid inputs")
    values = [sum(math.exp(-u*float(x)) for x in (LOWER, UPPER))
              for u in (0., .1, 1., 3., 10.)]
    if values[0] != 2 or not all(a > b > 0 for a, b in zip(values, values[1:])):
        raise AssertionError("Incorrect two-level heat sum")
    print("SKIP_PHYSICAL_LOGDET_TO_WINDOW_MAP_REQUIRED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
