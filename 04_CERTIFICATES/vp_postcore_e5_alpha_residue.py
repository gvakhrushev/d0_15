#!/usr/bin/env python3
"""E5 compares a unit coefficient with a target. A positive trace realization is open."""
from vp_root_r5_alpha_log_cesaro import MU2, check, reject, unit_coefficient


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare before fitting a normalization.")
    x = unit_coefficient()
    check(abs(x-0.6926956404) < 1e-8 and abs(x-float(MU2)) > 1, "unit comparison")
    check(float(MU2) == 2457.6, "target")
    print("PASS_INTERNAL_NE_EXTERNAL", x, float(MU2))
    scale = float(MU2)/x
    check(abs(scale*x - float(MU2)) < 1e-10, "calibrated control")
    reject(normalization=scale)
    reject(trace="generalized")
    print("FAIL_TRACE_CHOSEN_REJECTED")
    print("FAIL_INTERNAL_MU2_REJECTED")
    print("PASS_POSTCORE_E5_ALPHA_RESIDUE")


if __name__ == "__main__":
    main()
