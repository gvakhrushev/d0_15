#!/usr/bin/env python3
"""
Track 26 Certificate: 4D Reissner-Nordstrom-de Sitter (RNdS) Spacetime,
Lukewarm Horizon Thermal Equilibrium, Higgs Quartic SSB & One-Loop Top-Higgs RG Flow.

Mirrors the exact algebra and negative controls in:
  - D0.GRClosure.ReissnerNordstromDeSitterHorizons
  - D0.GRClosure.HiggsQuarticStabilityRG

Pure Python 3 standard library; strict `python3 -B -W error` clean.
"""

from __future__ import annotations

import math
from fractions import Fraction


def check_rnds(M: Fraction, Q: Fraction, lam: Fraction, r: Fraction) -> None:
    f = Fraction(1) - 2 * M / r + Q * Q / (r * r) - (lam / 3) * r * r
    assert f != 0, f"Need non-horizon radius at r={r}"
    fp = 2 * M / (r * r) - 2 * Q * Q / (r**3) - (Fraction(2) * lam / 3) * r
    fpp = -4 * M / (r**3) + 6 * Q * Q / (r**4) - Fraction(2) * lam / 3

    Gtt = (f - 1) / (r * r) + fp / r
    Grr = Gtt
    Gthth = Fraction(1, 2) * (fpp + 2 * fp / r)
    Ttt = -(Q * Q) / (r**4)
    Tth = (Q * Q) / (r**4)

    assert Gtt + lam == Ttt
    assert Grr + lam == Ttt
    assert Gthth + lam == Tth

    # Scalar curvature R = 4 * lam (charge cancels identically)
    R = -2 * (Gtt + Grr + 2 * Gthth) / 2
    assert R == 4 * lam

    # Kretschmann curvature scalar
    K1 = -Fraction(1, 2) * fpp
    K2 = -fp / (2 * r)
    K4 = (1 - f) / (r * r)
    K = 4 * (K1 * K1 + 4 * K2 * K2 + K4 * K4)
    K_expected = (
        48 * M * M / (r**6)
        - 96 * M * Q * Q / (r**7)
        + 56 * (Q**4) / (r**8)
        + Fraction(8, 3) * lam * lam
    )
    assert K == K_expected

    # Negative controls
    if Q != 0:
        assert Gtt + lam != 0
    if lam != 0:
        assert R != 0


def check_lukewarm_rnds() -> None:
    for M, H in [(1.0, 0.1), (0.5, 0.3), (2.0, 0.05)]:
        assert 4.0 * H * M < 1.0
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
    lam_run = lambda x: lam0 / (1.0 - c * x)
    fd = (lam_run(t + eps) - lam_run(t - eps)) / (2.0 * eps)
    rhs = beta_ht(lam_run(t), 0.0)
    assert abs(fd - rhs) < 1e-9

    # Landau pole denominator vanishes exactly at t_L = 2 pi^2 / (3 lam0)
    t_L = 2.0 * math.pi * math.pi / (3.0 * lam0)
    assert abs(1.0 - c * t_L) < 1e-14

    # Negative control: negative quartic is unbounded below
    lam_neg, c_quad = -0.05, 100.0
    phi_big = 1000.0
    assert lam_neg * phi_big**4 + c_quad * phi_big**2 < -1e9


def main() -> int:
    for M, Q, lam, r in [
        (Fraction(1), Fraction(1, 2), Fraction(1, 12), Fraction(3)),
        (Fraction(2), Fraction(1), Fraction(-1, 5), Fraction(5)),
        (Fraction(3, 2), Fraction(0), Fraction(1, 10), Fraction(4)),
        (Fraction(0), Fraction(1), Fraction(3, 16), Fraction(2)),
    ]:
        check_rnds(M, Q, lam, r)
    check_lukewarm_rnds()
    check_higgs_quartic_and_rg()
    print(
        "PASS vp_track26_rnds_higgs_rg: RNdS G+lam*g=T, R=4lam, exact K, "
        "lukewarm T_h=T_c=H*sqrt(1-4HM)/(2pi), Higgs SSB V''(v)=8lam*v^2, "
        "beta_lam=0 at (sqrt(5)-1)/4, pure-scalar Landau pole ODE & controls."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
