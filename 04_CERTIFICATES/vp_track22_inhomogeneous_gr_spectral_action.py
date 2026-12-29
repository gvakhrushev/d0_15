#!/usr/bin/env python3
"""
Track 22 Certificate (`vp_track22_inhomogeneous_gr_spectral_action.py`):
Verifies both Track 22A (`D0.GRClosure.InhomogeneousLorentzianBianchi`: spatially inhomogeneous
static spherically symmetric 4D Lorentzian geometry, Schwarzschild vacuum & Kretschmann scalar
`48 M^2 / r^6`, radial differential Bianchi / TOV identity, and inhomogeneous `c = -1/2` control)
and Track 22B (`D0.GRClosure.CurvedSpectralAction`: almost-commutative curved 4D product
`S^4_r x F_16` Seeley-DeWitt `a0` / `a2` expansion, Chamseddine-Connes spectral action
decomposition, and sharp flat-limit Higgs-vs-gravity separation).

Pure Python 3 stdlib; strict `python3 -B -W error` clean.
"""

from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INH_LEAN = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure" / "InhomogeneousLorentzianBianchi.lean"
CSA_LEAN = ROOT / "03_FORMALIZATION" / "D0" / "GRClosure" / "CurvedSpectralAction.lean"


def strip_lean_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--.*", "", text)
    return text


def check_lean_modules() -> None:
    for path in (INH_LEAN, CSA_LEAN):
        assert path.is_file(), f"Missing Lean module: {path}"
        nc = strip_lean_comments(path.read_text(encoding="utf-8"))
        assert not re.search(r"\bsorry\b", nc), f"Found sorry in {path}"
        assert not re.search(r"^\s*axiom\b", nc, flags=re.M), f"Found custom axiom in {path}"

    inh_text = INH_LEAN.read_text(encoding="utf-8")
    for sym in [
        "theorem inhomogeneous_radial_bianchi_zero",
        "theorem schwarzschild_vacuum_einstein_zero",
        "theorem schwarzschild_kretschmann_exact",
        "theorem schwarzschild_nonzero_mass_curved",
        "theorem minkowski_kretschmann_zero",
        "theorem schwarzschild_asymptotically_flat",
        "theorem unique_einstein_coeff_from_inhomogeneous",
    ]:
        assert sym in inh_text, f"Missing `{sym}` in InhomogeneousLorentzianBianchi.lean"

    csa_text = CSA_LEAN.read_text(encoding="utf-8")
    for sym in [
        "theorem dirac_S4_seeley_dewitt_a0",
        "theorem product_S4_F16_seeley_dewitt_a2",
        "theorem spectralAction_decomposition",
        "theorem flat_limit_higgs_vs_gravity_separation",
    ]:
        assert sym in csa_text, f"Missing `{sym}` in CurvedSpectralAction.lean"


def check_inhomogeneous_lorentzian_gr() -> None:
    # 1. Schwarzschild vacuum Einstein = 0 and Kretschmann K(r) = 48 M^2 / r^6 > 0
    for M in (0.5, 1.0, 2.3):
        for r in (6.0, 10.0, 50.0):
            A = 1.0 - 2.0 * M / r
            B = 1.0 / A
            A1 = 2.0 * M / (r ** 2)
            A2 = -4.0 * M / (r ** 3)
            B1 = -A1 / (A ** 2)
            G_tt = (1.0 / r ** 2) * (1.0 / B - 1.0) - B1 / (r * B ** 2)
            G_rr = (1.0 / r ** 2) * (1.0 / B - 1.0) + A1 / (r * A * B)
            G_thth = (1.0 / (2.0 * B)) * (
                A2 / A - (A1 ** 2) / (2.0 * A ** 2) - (A1 * B1) / (2.0 * A * B)
                + A1 / (r * A) - B1 / (r * B)
            )
            assert abs(G_tt) < 1e-13
            assert abs(G_rr) < 1e-13
            assert abs(G_thth) < 1e-13

            K1 = -(1.0 / (2.0 * B)) * (A2 / A - (A1 ** 2) / (2.0 * A ** 2) - (A1 * B1) / (2.0 * A * B))
            K2 = -A1 / (2.0 * r * A * B)
            K3 = B1 / (2.0 * r * B ** 2)
            K4 = (1.0 / r ** 2) * (1.0 - 1.0 / B)
            K = 4.0 * (K1 ** 2 + 2.0 * K2 ** 2 + 2.0 * K3 ** 2 + K4 ** 2)
            expected_K = 48.0 * (M ** 2) / (r ** 6)
            assert abs(K - expected_K) < 1e-12 * expected_K
            assert K > 0.0

    # 2. General non-vacuum inhomogeneous radial Bianchi / TOV check
    # Profile: A(r) = 1 + 0.3 * r^2, B(r) = 1 + 0.5 * r^2
    for r in (0.7, 1.5, 3.2):
        A = 1.0 + 0.3 * r ** 2
        A1 = 0.6 * r
        A2 = 0.6
        B = 1.0 + 0.5 * r ** 2
        B1 = 1.0 * r

        def G_rr_fn(x: float) -> float:
            ax = 1.0 + 0.3 * x ** 2
            ax1 = 0.6 * x
            bx = 1.0 + 0.5 * x ** 2
            return (1.0 / x ** 2) * (1.0 / bx - 1.0) + ax1 / (x * ax * bx)

        G_tt = (1.0 / r ** 2) * (1.0 / B - 1.0) - B1 / (r * B ** 2)
        G_rr = G_rr_fn(r)
        G_thth = (1.0 / (2.0 * B)) * (
            A2 / A - (A1 ** 2) / (2.0 * A ** 2) - (A1 * B1) / (2.0 * A * B)
            + A1 / (r * A) - B1 / (r * B)
        )
        h = 1e-6
        dG_rr = (G_rr_fn(r + h) - G_rr_fn(r - h)) / (2.0 * h)
        cov_div = dG_rr + (A1 / (2.0 * A)) * (G_rr - G_tt) + (2.0 / r) * (G_rr - G_thth)
        assert abs(cov_div) < 1e-9

    # 3. Sharp inhomogeneous negative control: A(r) = 1, B(r) = 1 + r^2 at r = 1 -> R'(1) = -3
    def R_inh(x: float) -> float:
        return 2.0 * (3.0 + x ** 2) / ((1.0 + x ** 2) ** 2)

    h = 1e-6
    dR_1 = (R_inh(1.0 + h) - R_inh(1.0 - h)) / (2.0 * h)
    assert abs(dR_1 - (-3.0)) < 1e-9
    for c in (-1.0, -0.25, 0.0, 0.5):
        assert abs((c + 0.5) * (-3.0)) > 0.5


def check_curved_spectral_action() -> None:
    # Numerical cross-check of S^4_r x F_16 heat trace against exact Seeley-DeWitt a0, a2
    mu = [0.2 * (j + 1) for j in range(16)]
    tr_df2 = sum(m * m for m in mu)
    assert tr_df2 > 0.0

    r = 1.5
    vol = (8.0 * math.pi ** 2 / 3.0) * (r ** 4)
    R_s4 = 12.0 / (r ** 2)
    a0_s4 = 4.0 * vol
    a2_s4 = -(1.0 / 3.0) * R_s4 * vol
    a0_tot = 16.0 * a0_s4
    a2_tot = 16.0 * a2_s4 - a0_s4 * tr_df2

    # Evaluate exact product heat trace at small t = 1e-4
    t = 1e-4
    s = t / (r ** 2)
    z_s4 = (4.0 / 3.0) * sum((n ** 3 - n) * math.exp(-s * n * n) for n in range(1, 2000))
    z_f16 = sum(math.exp(-t * m * m) for m in mu)
    z_tot = z_s4 * z_f16
    est_a2 = ((4.0 * math.pi * t) ** 2 * z_tot - a0_tot) / t
    rel_err = abs(est_a2 - a2_tot) / abs(a2_tot)
    assert rel_err < 1e-3, f"Seeley-DeWitt a2 relative error too large: {rel_err}"

    # Verify Chamseddine-Connes spectral action decomposition & flat-limit separation
    Lam, f4, f2 = 2.5, 1.2, 0.8
    act = f4 * (Lam ** 4) * a0_tot + f2 * (Lam ** 2) * a2_tot
    decomp = (
        (64.0 * f4 * Lam ** 4) * vol
        - ((16.0 / 3.0) * f2 * Lam ** 2) * R_s4 * vol
        - (4.0 * f2 * Lam ** 2 * tr_df2) * vol
    )
    assert abs(act - decomp) < 1e-9 * abs(act)

    # Flat-limit separation: r -> inf
    r_large = 1e5
    vol_large = (8.0 * math.pi ** 2 / 3.0) * (r_large ** 4)
    a0_large = 4.0 * vol_large
    a2_large = -(1.0 / 3.0) * (12.0 / r_large ** 2) * vol_large
    dens_pure_grav = (16.0 * a2_large) / vol_large
    dens_with_df = (16.0 * a2_large - a0_large * tr_df2) / vol_large
    assert abs(dens_pure_grav) < 1e-7
    assert abs(dens_with_df - (-4.0 * tr_df2)) < 1e-7
    assert dens_with_df < 0.0


def main() -> int:
    check_lean_modules()
    check_inhomogeneous_lorentzian_gr()
    check_curved_spectral_action()
    print(
        "PASS vp_track22_inhomogeneous_gr_spectral_action: "
        "inhomogeneous 4D Lorentzian radial Bianchi/TOV, Schwarzschild vacuum & Kretschmann 48M^2/r^6, "
        "c=-1/2 negative control, and S^4_r x F_16 spectral action Seeley-DeWitt a2 verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
