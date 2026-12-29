"""Track 24 Certificate: Coupled 4D Einstein-Friedmann Cosmology & Gilkey/Gauss-Bonnet/YM a4.

Pure Python 3 standard library verification matching:
  - D0.GRClosure.EinsteinFriedmannCosmology
  - D0.GRClosure.SpectralActionGaugeCurvature
"""
from __future__ import annotations

import math
from fractions import Fraction


def verify_friedmann_power_law() -> None:
    """Verify exact Friedmann equations, continuity, Raychaudhuri, and EOS dichotomy."""
    for name, alpha, expected_w in [
        ("radiation", Fraction(1, 2), Fraction(1, 3)),
        ("matter_dust", Fraction(2, 3), Fraction(0)),
        ("stiff", Fraction(1, 3), Fraction(1)),
        ("coasting", Fraction(1), Fraction(-1, 3)),
        ("accelerating", Fraction(2), Fraction(-2, 3)),
    ]:
        t = Fraction(3, 2)
        H = alpha / t
        dda_over_a = alpha * (alpha - 1) / (t * t)
        rho = 3 * alpha * alpha / (t * t)
        p = alpha * (2 - 3 * alpha) / (t * t)
        w = p / rho
        assert w == expected_w, f"{name}: expected w={expected_w}, got {w}"
        assert 3 * H * H == rho, f"{name}: first Friedmann failed"
        assert -(2 * dda_over_a + H * H) == p, f"{name}: second Friedmann failed"
        assert dda_over_a == -Fraction(1, 6) * (rho + 3 * p), f"{name}: acceleration failed"
        # Continuity: drho/dt = -6 alpha^2 / t^3
        drho = -6 * alpha * alpha / (t * t * t)
        assert drho + 3 * H * (rho + p) == 0, f"{name}: continuity failed"
        # Acceleration iff w < -1/3
        assert (dda_over_a > 0) == (w < Fraction(-1, 3)), f"{name}: EOS dichotomy failed"
        # Radiation era conformal flatness
        if name == "radiation":
            assert -rho + 3 * p == 0
            assert 6 * (dda_over_a + H * H) == 0
        # Matter dust cannot accelerate
        if name == "matter_dust":
            assert dda_over_a < 0


def verify_gilkey_gauss_bonnet_S4() -> None:
    """Verify exact curvature invariants, Chern-Gauss-Bonnet chi(S^4)=2, and a4(S^4)=88pi^2/45."""
    for r in [Fraction(1), Fraction(2), Fraction(3, 5)]:
        R = 12 / (r ** 2)
        Ric2 = 36 / (r ** 4)
        Riem2 = 24 / (r ** 4)
        assert Ric2 == R * R / 4, "S^4 Einstein condition failed"

        weyl2 = Riem2 - 2 * Ric2 + R * R / 3
        assert weyl2 == 0, f"Weyl^2 should vanish on S^4, got {weyl2}"

        euler = Riem2 - 4 * Ric2 + R * R
        assert euler == 24 / (r ** 4), f"Euler density mismatch: {euler}"

        # Vol(S^4_r) / pi^2 = 8 r^4 / 3
        vol_over_pi2 = Fraction(8, 3) * (r ** 4)
        chi = Fraction(1, 32) * euler * vol_over_pi2
        assert chi == 2, f"Chern-Gauss-Bonnet chi(S^4)={chi} != 2"

        # Dirac Gilkey integrand: 4(5 R^2 - 2 Ric^2 + 2 Riem^2 + 60 R E + 180 E^2) + 30(-1/2 Riem^2)
        E = -R / 4
        integrand = 4 * (5 * R**2 - 2 * Ric2 + 2 * Riem2 + 60 * R * E + 180 * E**2) - 15 * Riem2
        assert integrand == 11 * euler - 18 * weyl2
        assert integrand == 264 / (r ** 4)

        a4_over_pi2 = (vol_over_pi2 / 360) * integrand
        assert a4_over_pi2 == Fraction(88, 45), f"a4/pi^2 mismatch: {a4_over_pi2}"

    # Verify D=4 YM scale invariance vs D != 4 failure
    lam = Fraction(2)
    F2 = Fraction(3, 7)
    for D in [2, 3, 4, 5, 6]:
        scaled = (lam ** (D - 4)) * (Fraction(1, 12) * F2)
        assert (scaled == Fraction(1, 12) * F2) == (D == 4)

    # Numeric cross-check with 88 pi^2 / 45
    assert abs(88.0 * math.pi**2 / 45.0 - 16.0 * (11.0 / 360.0) * (32.0 * math.pi**2 * 2.0) / 16.0) < 1e-12


def main() -> None:
    verify_friedmann_power_law()
    verify_gilkey_gauss_bonnet_S4()
    print("Track 24 PASS: Einstein-Friedmann cosmology & Gilkey/Gauss-Bonnet/YM a4 verified.")


if __name__ == "__main__":
    main()
