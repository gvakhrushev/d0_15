#!/usr/bin/env python3
"""Track 24. Finite tests of FLRW identities and curvature polynomials.

Research draft. The equations, sphere invariants, gauge coefficient and
scaling exponent are inputs. The source scan locates declarations.
Run Lean separately to check proofs.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Track 24 needs assertions enabled. Run without -O.")

import math
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GR = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure"
sys.path.insert(0, str(ROOT / "03_FORMALIZATION" / "tools"))
from check_no_sorry_in_core import strip_comments


def check_source(name: str, declarations: tuple[str, ...]) -> None:
    code = strip_comments((GR / name).read_text(encoding="utf-8"))
    assert not re.search(r"\b(?:sorry|admit|axiom)\b", code), name
    for symbol in declarations:
        assert re.search(rf"^\s*(?:theorem|lemma)\s+{re.escape(symbol)}\b", code, re.M), symbol


def check_sources() -> None:
    check_source("EinsteinFriedmannCosmology.lean", (
        "deriv_hubble", "fluidT_trace_eq", "satisfiesFriedmann_iff", "fluidT_covDiv_zero",
        "friedmann_continuity_from_bianchi", "friedmann_acceleration_eq",
        "friedmann_ricciScalar_eq_trace", "acceleration_iff_eos_lt_neg_third",
        "dust_cannot_accelerate", "flat_friedmann_unique_density",
        "powerLaw_friedmann_exact", "radiation_era_conformal_flat", "matter_era_exact",
    ))
    check_source("SpectralActionGaugeCurvature.lean", (
        "weylSqS4_zero", "eulerDensityS4_eq", "chern_gauss_bonnet_S4",
        "gilkey_dirac_integrand_polynomial",
        "gilkey_dirac_integrand_eq_euler_weyl", "S4_satisfies_einstein_inv",
        "gilkeyDiracIntegrandS4_eq", "a4S4_eq_gilkey_gauss_bonnet",
        "a4_ym_term_strictly_pos", "a4ProductWithGauge_four_sector_decomp",
        "ym_spectral_action_scale_invariant_iff_D4",
    ))


def verify_friedmann_power_law() -> None:
    """Test the supplied power-law quantities at positive time and zero cosmological constant."""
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
        assert w == 2 / (3 * alpha) - 1
        assert (dda_over_a > 0) == (alpha > 1)
        assert 6 * (dda_over_a + H * H) == rho - 3 * p
        if name == "coasting":
            assert dda_over_a == 0 and w == Fraction(-1, 3)
        # The trace can vanish with nonzero density and pressure.
        if name == "radiation":
            assert rho > 0 and p > 0
            assert -rho + 3 * p == 0
            assert 6 * (dda_over_a + H * H) == 0
        # Matter dust cannot accelerate
        if name == "matter_dust":
            assert dda_over_a < 0


def check_friedmann_hypotheses() -> None:
    # At t=0 the positive scale exp(t - t²/4) has H=1 and a''/a=1/2.
    # Positive Lambda permits acceleration at this point even with p=0.
    H, lam, rho, p = map(Fraction, (1, 2, 1, 0))
    acc = Fraction(1, 2)
    assert 3 * H**2 == rho + lam
    assert -(2 * acc + H**2) == p - lam
    assert acc == -(rho + 3 * p)/6 + lam/3 > 0
    assert 6 * (acc + H**2) == 4 * lam + rho - 3 * p
    assert 3 * H**2 != rho + Fraction(1, 10) + lam

    # For a=exp(t), rho=3+t, p=-3 and Lambda=0 both scalar equations
    # hold at t=0. A comparison at that point alone misses the derivative.
    H, acc, rho, p, drho = map(Fraction, (1, 1, 3, -3, 1))
    assert 3 * H**2 == rho and -(2 * acc + H**2) == p
    assert drho + 3 * H * (rho + p) != 0


def gilkey(riem2: Fraction, ric2: Fraction, scalar: Fraction) -> Fraction:
    E = -scalar / 4
    grav = 4 * (5 * scalar**2 - 2 * ric2 + 2 * riem2 + 60 * scalar * E + 180 * E**2)
    return grav - 15 * riem2


def verify_gilkey_gauss_bonnet_S4() -> None:
    """Evaluate the prescribed sphere polynomials and volume normalization."""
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
        assert chi == 2, f"Normalized Euler expression {chi} != 2"

        integrand = gilkey(Riem2, Ric2, R)
        assert integrand == 11 * euler - 18 * weyl2
        assert integrand == 264 / (r ** 4)

        a4_over_pi2 = (vol_over_pi2 / 360) * integrand
        assert a4_over_pi2 == Fraction(88, 45), f"a4/pi^2 mismatch: {a4_over_pi2}"

        # Omitting the spin term does not reproduce the same coefficient.
        assert (vol_over_pi2 / 360) * (integrand + 15 * Riem2) != a4_over_pi2

    # An algebraic test away from the sphere and from Ric2 = R²/4.
    # The polynomial identity survives. The Weyl term can no longer be dropped.
    riem2, ric2, scalar = map(Fraction, (7, 2, 3))
    assert ric2 != scalar**2 / 4
    euler = riem2 - 4 * ric2 + scalar**2
    weyl2 = riem2 - 2 * ric2 + scalar**2 / 3
    assert gilkey(riem2, ric2, scalar) == 11 * euler - 18 * weyl2
    assert gilkey(riem2, ric2, scalar) != 11 * euler

    sphere = 88.0 * math.pi**2 / 45.0
    normalized = 16.0 * (11.0 / 360.0) * (32.0 * math.pi**2 * 2.0) / 16.0
    assert math.isfinite(sphere) and math.isfinite(normalized)
    assert abs(sphere - normalized) < 1e-12


def check_gauge_term() -> None:
    # Divide the product and gauge input by pi² to keep all examples rational.
    r = Fraction(3, 5)
    volume = Fraction(8, 3) * r**4
    mu = (Fraction(1), Fraction(-1, 2)) + (Fraction(0),) * 14
    tr2, tr4 = sum(m**2 for m in mu), sum(m**4 for m in mu)
    a0, a2 = 4 * volume, -4 * volume / r**2
    product = 16 * Fraction(88, 45) - a2 * tr2 + a0 * tr4 / 2
    for F2 in (Fraction(3, 7), Fraction(0), Fraction(-3, 7)):
        gauge = F2 / 12
        expanded = (16 * Fraction(11, 360) * 32 * 2
                    + (12 / r**2) * volume * tr2 / 3 + 2 * volume * tr4 + gauge)
        assert expanded == product + gauge
        assert (expanded > product) == (F2 > 0)
        for lam in (Fraction(2), Fraction(1, 2), Fraction(1)):
            for dimension in (2, 3, 4, 5, 6):
                scaled = lam ** (dimension - 4) * gauge
                # Trivial scale or zero input passes in every dimension.
                assert (scaled == gauge) == (dimension == 4 or lam == 1 or F2 == 0)
    # Without the positive-scale hypothesis, an even exponent can pass too.
    assert Fraction(-1) ** (6 - 4) * Fraction(3, 7) == Fraction(3, 7)


def main() -> None:
    check_sources()
    verify_friedmann_power_law()
    check_friedmann_hypotheses()
    verify_gilkey_gauss_bonnet_S4()
    check_gauge_term()
    print("PASS Track 24 finite checks and source declarations. "
          "Tested FLRW identities, sphere polynomials and a prescribed scaling law.")


if __name__ == "__main__":
    main()
