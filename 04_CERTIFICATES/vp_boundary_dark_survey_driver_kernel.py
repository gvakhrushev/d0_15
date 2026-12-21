#!/usr/bin/env python3
"""Book 08 §08.7.1. Evaluate an assumed attenuation law on a unit window."""
import json
import math

phi = (1+math.sqrt(5))/2
delta_0 = (math.sqrt(5)-2)/2
LAMBDA_B_ACT = 0.012763468417239953  # input


def A(c):
    if c <= 0:
        raise ValueError("Positive scale required")
    return 1/(1+delta_0/c)


def run_vp_boundary_dark_survey_driver_kernel():
    terminal = LAMBDA_B_ACT*A(13)
    chi = -math.log(A(phi))
    values = [math.exp(-chi*w) for w in (0, .5, 1)]
    if not (0 < terminal < LAMBDA_B_ACT and 1 == values[0] > values[1] > values[2] > 0
            and abs(values[1]**2-A(phi)) < 1e-15
            and abs(values[2]-A(phi)) < 1e-15
            and abs(terminal-0.012648624753253252) < 1e-15):
        raise AssertionError("Attenuation or terminal value changed")
    return {"status": "PASS_BOUNDARY_DARK_SURVEY_DRIVER_KERNEL", "delta0": delta_0, "phi": phi,
            "lambda_B_active": LAMBDA_B_ACT, "lambda_B_terminal": terminal, "A_phi": A(phi),
            "chi_B": chi, "K_at_0_half_1": values}


if __name__ == "__main__":
    print(json.dumps(run_vp_boundary_dark_survey_driver_kernel(), indent=2))
