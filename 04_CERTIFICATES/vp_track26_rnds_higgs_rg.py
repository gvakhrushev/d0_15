#!/usr/bin/env python3
"""Track 26. Finite tests of charged radial profiles and a scalar quartic.

Research draft. The inputs include the radial source and the beta polynomial.
The two selected zeros need not exhaust the positive roots. A sign of the
polynomial alone establishes no global stability result.
"""

from __future__ import annotations

import math
from fractions import Fraction

if not __debug__:
    raise SystemExit("Track 26 needs assertions enabled. Run without -O.")

from golden_arithmetic import add, mul, positive, scale, to_surd
from vp_track23_einstein_maxwell_spectral_a4 import check_source
from vp_track25_kottler_sm_rg import profile


def check_sources() -> None:
    check_source("ReissnerNordstromDeSitterHorizons.lean", (
        "deriv_rndsA_eq", "deriv2_rndsA_eq", "deriv_rndsB_eq",
        "rnds_einstein_maxwell_lambda_eq", "rnds_scalarCurv_eq_four_lambda",
        "rnds_kretschmann_exact", "rnds_strictly_curved", "rnds_asymptotically_dS",
        "rnds_kretschmann_pos_iff", "rnds_kretschmann_tendsto",
        "lukewarm_radii_order_iff", "lukewarm_threshold_double_root",
        "lukewarm_horizons_equal_temperature", "rnds_nonzero_charge_violates_kottler",
        "rnds_nonzero_lambda_violates_rn",
    ))
    check_source("HiggsQuarticStabilityRG.lean", (
        "higgs_potential_ssb_mass_exact", "higgs_top_zero_beta_exact",
        "higgs_top_beta_sign_dichotomy", "pure_scalar_rg_ode_exact",
        "pure_scalar_landau_pole_denom_zero", "negative_quartic_unbounded_below",
        "pure_top_destabilizes_quartic",
    ))


def charged_profile(M: Fraction, Q: Fraction, lam: Fraction, r: Fraction):
    A, dA, ddA = profile(M, lam, r)
    return A + Q**2/r**2, dA - 2*Q**2/r**3, ddA + 6*Q**2/r**4


def check_rnds(M: Fraction, Q: Fraction, lam: Fraction, r: Fraction) -> None:
    A, dA, ddA = charged_profile(M, Q, lam, r)
    if not A:
        raise ValueError("singular reciprocal")
    B, dB = 1/A, -dA/A**2
    # Evaluate the mixed Ricci entries of Track 22 separately, including dB.
    common = ddA/A - dA**2/(2*A**2) - dA*dB/(2*A*B)
    Rtt = -(common + 2*dA/(r*A))/(2*B)
    Rrr = -(common - 2*dB/(r*B))/(2*B)
    Rth = (1 - 1/B)/r**2 + (dB/B - dA/A)/(2*r*B)
    scalar = Rtt + Rrr + 2*Rth
    Gtt, Grr, Gth = (x - scalar/2 for x in (Rtt, Rrr, Rth))
    stress = Q**2/r**4
    assert (Gtt + lam, Grr + lam, Gth + lam) == (-stress, -stress, stress)
    assert Gtt == (A - 1)/r**2 + dA/r and Gth == ddA/2 + dA/r
    assert scalar == 4*lam == -(Gtt + Grr + 2*Gth)
    assert (Gtt + lam != 0) == (Q != 0)
    assert (scalar != 0) == (lam != 0)

    k1 = -common/(2*B)
    k2 = -dA/(2*r*A*B)
    k3 = dB/(2*r*B**2)
    k4 = (1 - 1/B)/r**2
    assert k1 == -ddA/2 and k2 == k3 == -dA/(2*r)
    curvature = 4*(k1**2 + 2*k2**2 + 2*k3**2 + k4**2)
    excess = curvature - Fraction(8, 3)*lam**2
    assert excess == 48*M**2/r**6 - 96*M*Q**2/r**7 + 56*Q**4/r**8
    assert excess*r**8 == 48*(M*r - Q**2)**2 + 8*Q**4
    assert (curvature > 0) == bool(M or Q or lam)


def check_lukewarm_rnds() -> None:
    # For H=6/25 all three positive roots are rational. The smaller root
    # from 1-M/r = -H*r has a different absolute derivative.
    M, H, delta = Fraction(1), Fraction(6, 25), Fraction(1, 5)
    lam = 3*H**2
    assert delta**2 == 1 - 4*H*M > 0
    inner, lo, hi = Fraction(5, 6), (1-delta)/(2*H), (1+delta)/(2*H)
    assert 0 < inner < lo < hi
    for r, slope in ((lo, 2*H*delta), (hi, -2*H*delta)):
        A, dA, ddA = charged_profile(M, M, lam, r)
        assert 1 - M/r == H*r and A == 0
        assert dA == slope and abs(dA)/2 == H*delta
        assert charged_profile(M, -M, lam, r) == (A, dA, ddA)
        assert charged_profile(M, M/2, lam, r)[0] != 0
    A, dA, _ = charged_profile(M, M, lam, inner)
    assert A == 0 and 1 - M/inner == -H*inner and abs(dA)/2 != H*delta
    # At 4HM=1 the two selected roots coincide.
    assert charged_profile(M, M, Fraction(3, 16), 2*M)[:2] == (0, 0)
    for r, reason in ((Fraction(0), "zero radius"), (lo, "singular reciprocal")):
        try:
            check_rnds(M, M, lam, r)
        except ValueError as exc:
            assert str(exc) == reason
        else:
            raise AssertionError((r, reason))

    # Original irrational samples and tolerances.
    for M, H in [(1.0, 0.1), (0.5, 0.3), (2.0, 0.05)]:
        assert M > 0 and H > 0 and 4.0 * H * M < 1.0
        lam = 3.0 * H * H
        delta = math.sqrt(1.0 - 4.0 * H * M)
        r_minus = (1.0 - delta) / (2.0 * H)
        r_plus = (1.0 + delta) / (2.0 * H)
        assert 0.0 < r_minus < r_plus
        for r in (r_minus, r_plus):
            f = 1.0 - 2.0 * M / r + M * M / (r * r) - (lam / 3.0) * r * r
            fp = 2.0 * M / (r * r) - 2.0 * M * M / (r**3) - (2.0 * lam / 3.0) * r
            kappa = abs(fp) / 2.0
            assert abs(f) < 1e-12
            assert abs(kappa - H * delta) < 1e-12


def check_quartic() -> None:
    lam, v = Fraction(2, 5), Fraction(3, 2)

    def potential(phi):
        return lam*(phi**2 - v**2)**2

    for x in (-2*v, -v, -v/2, Fraction(0), v/2, v, 2*v):
        assert potential(x) >= 0 and (potential(x) == 0) == (abs(x) == v)
    # Five-point differences recover both derivatives of a quartic exactly.
    h = v/5
    for x in (-v, v):
        a, b, c, d, e = (potential(x + j*h) for j in range(-2, 3))
        assert (a - 8*b + 8*d - e)/(12*h) == 0
        assert (-a + 16*b - 30*c + 16*d - e)/(12*h**2) == 8*lam*v**2 > 0

    # Check the original witness and the construction in phi² for varying bounds.
    negative = Fraction(-1, 20)
    assert negative*1000**4 + 100*1000**2 < -10**9
    for quad in (-100, 0, 100):
        for bound in (-10**9, 0, 10):
            u = max(1, 3*abs(quad)/(-negative), 3*abs(bound)/(-negative))
            assert negative*u**2 + quad*u < bound


def check_beta_and_pole() -> None:
    # In Q(phi), evaluate 16*pi²*beta at both roots
    # and on either side of the positive root.
    rho = (Fraction(-1, 2), Fraction(1, 2))
    assert to_surd(rho) == (Fraction(-1, 4), Fraction(1, 4))
    other = (Fraction(0), Fraction(-1, 2))
    for y in map(Fraction, ("0.5", "1", "1.5", "-1", "0")):
        def numerator(lam):
            return add(add(scale(24, mul(lam, lam)), scale(12*y**2, lam)), (-6*y**4, 0))

        assert numerator(scale(y**2, other)) == (0, 0)
        if y == 1:
            # Positivity can recur on the negative side of the other root.
            assert positive(numerator((Fraction(-1), 0)))
        assert positive(scale(-1, numerator((0, 0)))) == (y != 0)
        for factor in map(Fraction, ("0.9", "1", "1.1")):
            value = numerator(scale(factor*y**2, rho))
            assert positive(value) == (y != 0 and factor > 1)
            assert positive(scale(-1, value)) == (y != 0 and factor < 1)
            assert (value == (0, 0)) == (not y or factor == 1)

    # In u=t/pi² the ODE is dL/du = 3 L²/2. The reciprocal is affine.
    initial = Fraction(13, 100)
    pole = 2/(3*initial)
    assert 1 - 3*initial*pole/2 == 0
    for u in (Fraction(0), pole/2, pole*Fraction(99, 100), pole*Fraction(101, 100)):
        denom = 1 - 3*initial*u/2
        assert denom != 0
        run = initial/denom
        assert 1/run == 1/initial - 3*u/2
        assert (run > 0) == (u < pole)
        assert initial*(3*initial/2)/denom**2 == 24*run**2/16


def check_higgs_quartic_and_rg() -> None:
    rho_star = (math.sqrt(5.0) - 1.0) / 4.0

    def beta_ht(lam: float, yt: float) -> float:
        return (24.0 * lam * lam + 12.0 * lam * yt * yt - 6.0 * yt**4) / (
            16.0 * math.pi * math.pi
        )

    for yt in (0.5, 1.0, 1.5):
        lam_star = rho_star * yt * yt
        assert abs(beta_ht(lam_star, yt)) < 1e-14
        assert beta_ht(lam_star * 1.1, yt) > 0.0
        assert beta_ht(lam_star * 0.9, yt) < 0.0
        # Negative control: pure top Yukawa strictly drives beta < 0
        assert beta_ht(0.0, yt) < 0.0

    # Pure-scalar Landau pole trajectory ODE check (finite difference)
    lam0 = 0.13
    t = 5.0
    eps = 1e-7
    c = 3.0 * lam0 / (2.0 * math.pi * math.pi)

    def lam_run(x):
        return lam0 / (1.0 - c * x)

    fd = (lam_run(t + eps) - lam_run(t - eps)) / (2.0 * eps)
    rhs = beta_ht(lam_run(t), 0.0)
    assert abs(fd - rhs) < 1e-9

    # Floating-point check at the assigned zero of the denominator.
    t_L = 2.0 * math.pi * math.pi / (3.0 * lam0)
    assert abs(1.0 - c * t_L) < 1e-14


def main() -> int:
    check_sources()
    for M, Q, lam, r in [
        (Fraction(1), Fraction(1, 2), Fraction(1, 12), Fraction(3)),
        (Fraction(2), Fraction(1), Fraction(-1, 5), Fraction(5)),
        (Fraction(3, 2), Fraction(0), Fraction(1, 10), Fraction(4)),
        (Fraction(0), Fraction(1), Fraction(3, 16), Fraction(2)),
        (Fraction(1), Fraction(-1), Fraction(0), Fraction(3)),
        (Fraction(0), Fraction(0), Fraction(0), Fraction(1)),
    ]:
        check_rnds(M, Q, lam, r)
    check_lukewarm_rnds()
    check_quartic()
    check_beta_and_pole()
    check_higgs_quartic_and_rg()
    print("PASS Track 26 finite checks of the charged profile, selected roots, quartic and flow.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
