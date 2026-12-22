#!/usr/bin/env python3
"""D0-GRAV-002. Numerical consequences of the proposed depth and electron calibration.

Reference and standard uncertainty from the 2022 CODATA adjustment:
https://physics.nist.gov/cuu/Constants/Table/allascii.txt
The historical 0.1% tolerance is a coarse regression test. The reference
uncertainty is reported separately. No uncertainty model for D0 is supplied.
"""
import math

from vp_phi99_depth_forcing import V9, V11, V13

H = 6.62607015e-34
C = 299792458.0
ME = 9.1093837139e-31
HBAR = H / (2 * math.pi)
G_REF = 6.67430e-11
U_REF = 0.00015e-11
phi = (1 + math.sqrt(5)) / 2
delta0 = (math.sqrt(5) - 2) / 2
Omega8 = 8


def prediction(exponent):
    depth = Omega8 * phi**exponent * (1 + delta0/V13)
    ell0 = H / (38 * ME * C)
    ell_p = ell0 / depth
    return depth, ell_p, C**3 * ell_p**2 / HBAR


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    exponent = V9*V11
    assert exponent == 99
    depth, ell_p, g = prediction(exponent)
    rel = g/G_REF - 1
    offset = (g-G_REF)/U_REF
    assert math.isclose(depth, 3.95177101284556e21, rel_tol=1e-13)
    assert math.isclose(g, 6.67003130982696e-11, rel_tol=1e-13)
    print(f"PASS_PHI99_DEPTH  D_L={depth:.12g}, ell_P={ell_p:.12g} m")
    assert abs(rel) < 1e-3
    print(f"PASS_COARSE_TOLERANCE  G={g:.12g}, relative error={rel:.6%}")
    assert -28.46 < offset < -28.45
    print(f"OUTSIDE_REFERENCE_UNCERTAINTY  (G-G_ref)/u_ref={offset:.6f}")
    cutoff = ell_p/delta0**6
    threshold = delta0**12
    assert math.isclose((ell_p/cutoff)**2, threshold, rel_tol=1e-14)
    assert (ell_p/(2*cutoff))**2 < threshold < (ell_p/(cutoff/2))**2
    print(f"PASS_CUT_THRESHOLD  I12={threshold:.12g}, L_cut={cutoff:.12g} m")
    for change in (-1, 1):
        other = prediction(exponent + change)[2]
        assert math.isclose(other/g, phi**(-2*change), rel_tol=1e-13)
        assert abs(other/G_REF - 1) > 0.3
    print("PASS_SINGLE_SECTION_GRAVITY_COMPLETION  arithmetic and comparison only")


if __name__ == "__main__":
    main()
