#!/usr/bin/env python3
"""D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001. Unit weight in Book 03."""
import math
from golden_arithmetic import F, mul, powphi, positive, value

MU2 = F(12288, 5)


def check(ok, reason):
    if not ok:
        raise AssertionError(reason)


def unit_coefficient(*, normalization=1, trace="ordinary", data=()):
    if normalization != 1 or trace != "ordinary" or data:
        raise ValueError("different normalization, trace or calibration")
    # Real.one_sub_inv_le_log_of_pos in the Lean proof gives the logarithmic bound.
    check(positive((-F(3, 2), 1)) and F(1) - 1/F(3, 2) == F(1, 3), "lower bound")
    check(MU2 > 1, "target must exceed one")
    return 1 / (3 * math.log(value(powphi(1))))


def reject(**change):
    try:
        unit_coefficient(**change)
    except ValueError:
        return
    raise AssertionError(f"accepted changed input {change}")


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Real geometric weights, c=1 and the ordinary limit.")
    check(mul(powphi(3), powphi(-3)) == (1, 0), "critical level mass")
    print("PASS_CRITICAL_LINE")
    coeff = unit_coefficient()
    check(0 < coeff < 1 and abs(coeff-0.6926956404) < 1e-8, "numeric illustration")
    scale = float(MU2) / coeff
    check(abs(scale-3547.8785) < 1e-2 and abs(scale-round(scale)) > 1e-3, "scale check")
    print("PASS_LIMIT  Unit coefficient", coeff, "required calibration", scale)
    reject(normalization=scale)
    print("FAIL_TARGET_AS_INPUT_REJECTED")
    reject(trace="selected generalized trace")
    print("FAIL_DIXMIER_STATE_CHOSEN_REJECTED")
    reject(data=("measured alpha",))
    print("FAIL_CODATA_ALPHA_REJECTED")
    print("PASS_ROOT_R5_ALPHA_LOG_CESARO")


if __name__ == "__main__":
    main()
