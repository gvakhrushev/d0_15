#!/usr/bin/env python3
"""
Track 25 Certificate: 4D Schwarzschild-de Sitter (Kottler) Horizons, Nariai Limit,
Schwarzschild Black Hole First Law & Spectral Action GUT / One-Loop SM RG Flow.

Mirrors the exact algebra and negative controls in:
  - D0.GRClosure.DeSitterBlackHoleHorizons
  - D0.GRClosure.SpectralActionRenormFlow

Pure Python 3 standard library; strict `python3 -B -W error` clean.
"""

from __future__ import annotations

import math
from fractions import Fraction


def check_kottler(M: Fraction, lam: Fraction, r: Fraction) -> None:
    f = Fraction(1) - 2 * M / r - (lam / 3) * r * r
    assert f != 0, "Need non-horizon radius"
    fp = 2 * M / (r * r) - (Fraction(2) * lam / 3) * r
    fpp = -4 * M / (r * r * r) - Fraction(2) * lam / 3

    Gtt = (f - 1) / (r * r) + fp / r
    Grr = Gtt
    Gthth = Fraction(1, 2) * (fpp + 2 * fp / r)
    assert Gtt + lam == 0, f"Gtt + lam = {Gtt + lam}"
    assert Grr + lam == 0, f"Grr + lam = {Grr + lam}"
    assert Gthth + lam == 0, f"Gthth + lam = {Gthth + lam}"

    R = -2 * (Gtt + Grr + 2 * Gthth) / 2
    assert R == 4 * lam, f"R = {R}, expected {4 * lam}"

    K1 = -Fraction(1, 2) * fpp
    K2 = -fp / (2 * r)
    K3 = K2
    K4 = (1 - f) / (r * r)
    K = 4 * (K1 * K1 + 2 * K2 * K2 + 2 * K3 * K3 + K4 * K4)
    K_expected = 48 * M * M / (r**6) + Fraction(8, 3) * lam * lam
    assert K == K_expected, f"K = {K}, expected {K_expected}"


def check_nariai_and_super_nariai() -> None:
    for M in [Fraction(1), Fraction(2), Fraction(3, 5)]:
        lam = Fraction(1, 9) / (M * M)
        rN = 3 * M
        f = Fraction(1) - 2 * M / rN - (lam / 3) * rN * rN
        fp = 2 * M / (rN * rN) - (Fraction(2) * lam / 3) * rN
        assert f == 0, f"Nariai f(rN) = {f}"
        assert fp == 0, f"Nariai f'(rN) = {fp}"

    # Super-Nariai negative control: 9 M^2 lam > 1 => f(r) < 0 for all r > 0
    M, lam = 1.0, 0.2  # 9 * 1 * 0.2 = 1.8 > 1
    assert 9 * M * M * lam > 1.0
    for r in [0.1, 0.5, 1.0, 2.0, 2.236, 3.0, 10.0, 100.0]:
        f = 1.0 - 2 * M / r - (lam / 3.0) * r * r
        assert f < 0.0, f"Expected f < 0 at r={r}, got {f}"


def check_schwarzschild_thermodynamics() -> None:
    for M in [0.5, 1.0, 2.5, 7.0]:
        rs = 2.0 * M
        area = 4.0 * math.pi * rs * rs
        entropy = area / 4.0
        kappa = 1.0 / (4.0 * M)
        temp = kappa / (2.0 * math.pi)
        dS_dM = 8.0 * math.pi * M
        assert abs(temp * dS_dM - 1.0) < 1e-12
        assert abs(2.0 * temp * entropy - M) < 1e-12


def check_spectral_action_and_rg() -> None:
    # Exact GUT Weinberg angle
    g2sq = Fraction(12, 1)
    g1sq = Fraction(3, 5) * g2sq
    sin2_w = g1sq / (g1sq + g2sq)
    assert sin2_w == Fraction(3, 8)

    # Negative control: non-unified couplings break 3/8
    g1sq_bad = Fraction(4, 5) * g2sq
    assert g1sq_bad / (g1sq_bad + g2sq) != Fraction(3, 8)

    # Exact SM one-loop beta coefficients
    b1 = Fraction(41, 10)
    b2 = Fraction(-19, 6)
    b3 = Fraction(-7, 1)
    assert b1 - b2 == Fraction(109, 15)
    assert b2 - b3 == Fraction(23, 6)
    ratio = (b1 - b2) / (b2 - b3)
    assert ratio == Fraction(218, 115)

    # RG invariant check
    a1_0, a2_0, a3_0 = Fraction(59), Fraction(29), Fraction(9)
    t_over_2pi = Fraction(7, 3)

    def S123(a1: Fraction, a2: Fraction, a3: Fraction) -> Fraction:
        return (b2 - b3) * a1 + (b3 - b1) * a2 + (b1 - b2) * a3

    assert S123(
        a1_0 + b1 * t_over_2pi,
        a2_0 + b2 * t_over_2pi,
        a3_0 + b3 * t_over_2pi,
    ) == S123(a1_0, a2_0, a3_0)

    # Negative control: perturbing b1 breaks RG invariance
    delta = Fraction(1, 10)
    diff = S123(
        a1_0 + (b1 + delta) * t_over_2pi,
        a2_0 + b2 * t_over_2pi,
        a3_0 + b3 * t_over_2pi,
    ) - S123(a1_0, a2_0, a3_0)
    assert diff == (b2 - b3) * delta * t_over_2pi and diff != 0


def main() -> int:
    for M, lam, r in [
        (Fraction(1), Fraction(1, 12), Fraction(3)),
        (Fraction(2), Fraction(-1, 5), Fraction(5)),
        (Fraction(3, 2), Fraction(0), Fraction(4)),
        (Fraction(0), Fraction(3, 4), Fraction(3)),
    ]:
        check_kottler(M, lam, r)
    check_nariai_and_super_nariai()
    check_schwarzschild_thermodynamics()
    check_spectral_action_and_rg()
    print(
        "PASS vp_track25_kottler_sm_rg: Kottler G+lam*g=0, K=48M^2/r^6+(8/3)lam^2, "
        "Nariai double root & super-Nariai no-static-region, First Law T_H*dS=dM, "
        "Smarr M=2*T_H*S, sin^2(theta_W)=3/8, SM one-loop RG ratio=218/115 & controls."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
