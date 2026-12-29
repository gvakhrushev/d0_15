#!/usr/bin/env python3
"""
Track 27 Certificate: 4D Reissner-Nordstrom Thermodynamics (First Law, Smarr, Extremal,
Cosmic Censorship) & Top Yukawa Pendleton-Ross / One- & Two-Loop QCD Asymptotic Freedom.

Mirrors the exact algebra and negative controls in:
  - D0.GRClosure.RNdSThermodynamicsExtremal
  - D0.GRClosure.TwoLoopSMBetaInvariants

Pure Python 3 standard library; strict `python3 -B -W error` clean.
"""

from __future__ import annotations

import math


def check_rn_thermodynamics() -> None:
    for M, Q in [(1.0, 0.0), (1.0, 0.6), (2.5, 1.5), (3.0, -2.0)]:
        assert Q * Q < M * M
        delta = math.sqrt(M * M - Q * Q)
        r_plus = M + delta
        r_minus = M - delta
        assert abs(r_minus + r_plus - 2.0 * M) < 1e-12
        assert abs(r_minus * r_plus - Q * Q) < 1e-12

        f_plus = 1.0 - 2.0 * M / r_plus + Q * Q / (r_plus * r_plus)
        assert abs(f_plus) < 1e-12

        S = math.pi * r_plus * r_plus
        T = delta / (2.0 * math.pi * r_plus * r_plus)
        Phi = Q / r_plus

        # Exact Smarr formula: 2 T S + Phi Q = M
        assert abs(2.0 * T * S + Phi * Q - M) < 1e-12

        # Negative control: missing charge term breaks Smarr when Q != 0
        if Q != 0.0:
            assert abs(2.0 * T * S - M) > 1e-6

        # First Law finite-difference check: dM = T dS + Phi dQ
        eps = 1e-7
        rp_dM = (M + eps) + math.sqrt((M + eps) ** 2 - Q * Q)
        rm_dM = (M - eps) + math.sqrt((M - eps) ** 2 - Q * Q)
        dS_dM = math.pi * (rp_dM**2 - rm_dM**2) / (2.0 * eps)
        assert abs(T * dS_dM - 1.0) < 1e-8

        rp_dQ = M + math.sqrt(M * M - (Q + eps) ** 2)
        rm_dQ = M + math.sqrt(M * M - (Q - eps) ** 2)
        dS_dQ = math.pi * (rp_dQ**2 - rm_dQ**2) / (2.0 * eps)
        assert abs(T * dS_dQ + Phi) < 1e-8

    # Extremal limit Q = M
    M = 2.0
    f_ext = 1.0 - 2.0 * M / M + M * M / (M * M)
    fp_ext = 2.0 * M / (M * M) - 2.0 * M * M / (M**3)
    assert abs(f_ext) < 1e-15 and abs(fp_ext) < 1e-15

    # Negative control: naked singularity Q^2 > M^2 => f(r) > 0 for all r > 0
    M, Q = 1.0, 1.5
    assert Q * Q > M * M
    for r in (0.05, 0.2, 1.0, 2.0, 10.0):
        assert 1.0 - 2.0 * M / r + Q * Q / (r * r) > 0.0


def check_top_qcd_rg() -> None:
    def beta_yt(yt: float, g3: float) -> float:
        return (yt / (16.0 * math.pi * math.pi)) * (4.5 * yt * yt - 8.0 * g3 * g3)

    for g3 in (0.8, 1.2, 1.5):
        yt_pr = (4.0 / 3.0) * g3
        assert abs(beta_yt(yt_pr, g3)) < 1e-14
        assert beta_yt(yt_pr * 0.9, g3) < 0.0
        assert beta_yt(yt_pr * 1.1, g3) > 0.0

    # Pure-QCD asymptotic freedom ODE check
    g3sq0 = 1.4
    c = 7.0 * g3sq0 / (8.0 * math.pi * math.pi)
    g3sq_run = lambda t: g3sq0 / (1.0 + c * t)
    t = 10.0
    eps = 1e-7
    fd = (g3sq_run(t + eps) - g3sq_run(t - eps)) / (2.0 * eps)
    rhs = -(7.0 / (8.0 * math.pi * math.pi)) * g3sq_run(t) ** 2
    assert abs(fd - rhs) < 1e-9
    assert g3sq_run(1000.0) > 0.0 and g3sq_run(1000.0) < g3sq_run(10.0)

    # Negative control 1: two-loop SM QCD beta < 0 everywhere (no Banks-Zaks FP)
    for g3 in (0.1, 0.5, 1.0, 2.0, 5.0):
        b2 = (
            -7.0 * (g3**3) / (16.0 * math.pi * math.pi)
            - 26.0 * (g3**5) / ((16.0 * math.pi * math.pi) ** 2)
        )
        assert b2 < 0.0

    # Negative control 2: wrong-sign b3 = +7 Landau pole denominator zero
    t_star = 8.0 * math.pi * math.pi / (7.0 * g3sq0)
    assert abs(1.0 - c * t_star) < 1e-14


def main() -> int:
    check_rn_thermodynamics()
    check_top_qcd_rg()
    print(
        "PASS vp_track27_rn_thermo_qcd_rg: RN Smarr 2TS+PhiQ=M, First Law dM=TdS+Phi dQ, "
        "extremal T=0, naked singularity no-horizon, Pendleton-Ross yt^2=(16/9)g3^2, "
        "QCD asymptotic freedom ODE, two-loop no-Banks-Zaks & controls."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
