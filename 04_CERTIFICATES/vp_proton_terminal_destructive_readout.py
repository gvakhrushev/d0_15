#!/usr/bin/env python3
"""D0-PROTON-001. Exact terminal subtraction and a conditional MeV comparison."""

from fractions import Fraction as F
from math import sqrt


def terminal(v13):
    v9, v11 = 9, 11
    gap = 2 * v9 * (v9 + v11) * v11
    return F(gap, v13) + F(gap, v13 * (v9 + v11) * v11)


def nucleon_inputs():
    """Book 02 §02.11 shifts and Book 03 calibration, all taken as inputs."""
    delta0 = (sqrt(5) - 2) / 2
    core = float(2640 + F(1, 72) + F(1, 1710720) + F(2, 3)) + delta0
    energy = 38 * 0.5109989506917533
    return core, delta0, energy


def main():
    if terminal(13) != 306 or abs(terminal(12) - 306) <= 1:
        raise AssertionError("exact terminal subtraction or divisor control failed")
    core, _, energy = nucleon_inputs()
    if abs(core - 2640.7985901288725) > 2e-11:
        raise AssertionError("Book 02 sum outside tolerance of archived core")
    lambda_p = core - float(terminal(13))
    mp = energy * sqrt(lambda_p)
    if abs(lambda_p - 2334.7985901288725) > 2e-11 or abs(mp - 938.2710491516433) > 1e-6:
        raise AssertionError("proton formula differs from archived comparison")
    relative = mp / 938.27208816 - 1
    if abs(relative) >= 1e-5:
        raise AssertionError("outside the frozen benchmark window")
    print(f"Subtraction 306, lambda_p={lambda_p:.13f}, m_p={mp:.9f} MeV, relative={relative:.3g}")
    print("PASS_PROTON_TERMINAL_DESTRUCTIVE_READOUT")


if __name__ == "__main__":
    main()
