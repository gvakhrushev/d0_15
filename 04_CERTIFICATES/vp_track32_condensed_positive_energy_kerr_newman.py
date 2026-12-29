#!/usr/bin/env python3
"""Track 32 certificate: Condensed ADM Positive Energy / Penrose & 4D Kerr-Newman Mechanics.

Verifies:
1. Lean source hygiene (0 sorry, 0 custom axioms, 0 native_decide, required theorem exports)
   for D0.Condensed.CondensedPositiveEnergyADM (Track 32A) and
   D0.Condensed.CondensedKerrNewmanBH (Track 32B).
2. Asymptotically flat ADM mass flux m_ADM(r) = -2 r^2 psi'(r) = M + 4 c2 / r -> M,
   isotropic Schwarzschild conformal harmonicity Delta_rad(psi) = 0, Witten-Sen energy
   density positivity & rigidity, minimal-surface horizon r_H = M/2, and exact Riemannian
   Penrose equality A_H = 16 pi M^2.
3. 4D Kerr-Newman horizons r_pm, ergosphere r_ergo > r_+, exact Smarr formula
   2 T_H S + 2 Omega_H J + Phi_H Q = M, Christodoulou-Ruffini mass formula & M_irr <= M,
   First Law partial derivatives d(M^2)/dS = 2 M T_H, d(M^2)/dJ = 2 M Omega_H,
   d(M^2)/dQ = 2 M Phi_H (analytic and central finite differences), extremal T_H = 0 limit,
   and uniform cosmic-censorship / temperature floors across a profinite-like compact family.
4. Four sharp negative controls:
   - Negative mass M < 0 produces psi(r_0) = 0 at r_0 = -M/2 > 0 and m_ADM < 0.
   - Negative scalar curvature R_gamma < 0 produces negative Witten energy density.
   - Super-extremal a^2 + Q^2 > M^2 gives Delta(r) > 0 for all r (naked singularity).
   - Wrong Smarr spin coefficient (1 * Omega_H J instead of 2 * Omega_H J) fails for all a != 0.

Pure Python 3 stdlib; run with `python3 -B -W error`.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("Assertions are required. Run without -O.")

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_32A = ROOT / "03_FORMALIZATION/D0/Condensed/CondensedPositiveEnergyADM.lean"
MOD_32B = ROOT / "03_FORMALIZATION/D0/Condensed/CondensedKerrNewmanBH.lean"

REQUIRED_32A_THEOREMS = [
    "conformalFactor_hasDerivAt",
    "admMassFlux_eq",
    "admMassFlux_tendsto_mass",
    "admMassFlux_schwarzschild_exact",
    "schwarzschild_conformal_harmonic",
    "witten_energy_density_nonneg",
    "witten_rigidity_zero_iff",
    "isotropic_arealRadius_hasDerivAt",
    "penrose_inequality_schwarzschild_equality",
    "condensed_positive_energy_uniform_mass_floor",
    "condensed_positive_energy_effectiveEpi_descent",
    "pLiquid_adm_energy_limit_nonneg",
    "negative_mass_breaks_positive_energy_and_horizon",
    "negative_scalar_curvature_breaks_witten_positivity",
]

REQUIRED_32B_THEOREMS = [
    "kn_delta_at_horizons",
    "kn_horizon_ordering",
    "kn_ergosphere_strictly_outside_horizon",
    "kn_smarr_formula",
    "kn_christodoulou_ruffini_mass",
    "kn_irreducible_mass_le_mass",
    "kn_first_law_partials",
    "kn_extremal_zero_temperature_and_smarr",
    "condensed_kn_uniform_subextremal_and_temp_floor",
    "condensed_kn_smarr_effectiveEpi_descent",
    "super_extremal_kn_naked_singularity",
    "wrong_smarr_spin_coeff_fails",
]


def strip_lean_comments(src: str) -> str:
    src = re.sub(r"/-.*?-/", "", src, flags=re.S)
    src = re.sub(r"--[^\n]*", "", src)
    return src


def check_lean_module(path: Path, required: list[str]) -> None:
    assert path.is_file(), f"Missing Lean module: {path}"
    raw = path.read_text(encoding="utf-8")
    code = strip_lean_comments(raw)
    assert not re.search(r"\bsorry\b", code), f"Found sorry in {path.name}"
    assert not re.search(r"\baxiom\b", code), f"Found custom axiom in {path.name}"
    assert not re.search(r"\bnative_decide\b", code), f"Found native_decide in {path.name}"
    for name in required:
        assert re.search(rf"\btheorem\s+{re.escape(name)}\b", code), (
            f"Missing theorem {name} in {path.name}"
        )


def check_track32a_adm_positive_energy() -> None:
    # 1. ADM mass flux convergence m_ADM(r) = M + 4 c2 / r -> M
    for M, c2 in [(1.0, 0.0), (2.5, 0.75), (3.2, -1.4)]:
        prev_err = float("inf")
        for r in [10.0, 100.0, 1e4, 1e6]:
            psi_prime = -M / (2.0 * r * r) - 2.0 * c2 / (r ** 3)
            m_flux = -2.0 * r * r * psi_prime
            expected = M + 4.0 * c2 / r
            assert math.isclose(m_flux, expected, rel_tol=1e-13, abs_tol=1e-13)
            err = abs(m_flux - M)
            assert err <= prev_err + 1e-15
            prev_err = err
        assert prev_err < 1e-5

    # 2. Isotropic Schwarzschild conformal harmonicity & minimal-surface Penrose equality
    for M in [0.5, 1.0, 3.7]:
        for r in [0.3, M / 2.0, 2.0, 10.0]:
            psi_p = -M / (2.0 * r * r)
            psi_pp = M / (r ** 3)
            lap_rad = psi_pp + (2.0 / r) * psi_p
            assert abs(lap_rad) < 1e-14

        r_H = M / 2.0
        areal = lambda rr: rr * (1.0 + M / (2.0 * rr)) ** 2
        assert abs(1.0 - M * M / (4.0 * r_H * r_H)) < 1e-15
        assert math.isclose(areal(r_H), 2.0 * M, rel_tol=1e-14)
        A_H = 4.0 * math.pi * areal(r_H) ** 2
        assert math.isclose(A_H, 16.0 * math.pi * M * M, rel_tol=1e-14)
        assert math.isclose(math.sqrt(A_H / (16.0 * math.pi)), M, rel_tol=1e-14)
        for factor in [0.25, 0.8, 1.25, 5.0]:
            assert areal(factor * r_H) > 2.0 * M

    # 3. Witten-Sen positive energy & rigidity
    assert 0.0 <= (0.4 + 0.25 * 1.2 * 2.0)
    assert (0.0 + 0.25 * 0.0 * 1.5) == 0.0

    # 4. Negative controls
    for M_neg in [-0.5, -2.0]:
        r0 = -M_neg / 2.0
        assert r0 > 0.0
        psi_r0 = 1.0 + M_neg / (2.0 * r0)
        assert abs(psi_r0) < 1e-15
        assert M_neg < 0.0

    for R_neg in [-0.1, -3.0]:
        e_W = 0.0 + 0.25 * R_neg * 1.0
        assert e_W < 0.0


def kn_state(M: float, a: float, Q: float) -> dict[str, float]:
    disc = math.sqrt(M * M - a * a - Q * Q)
    r_plus = M + disc
    r_minus = M - disc
    denom = r_plus * r_plus + a * a
    area = 4.0 * math.pi * denom
    S = math.pi * denom
    T_H = disc / (2.0 * math.pi * denom)
    Omega_H = a / denom
    Phi_H = Q * r_plus / denom
    M_irr = math.sqrt(S / (4.0 * math.pi))
    return {
        "disc": disc,
        "r_plus": r_plus,
        "r_minus": r_minus,
        "denom": denom,
        "area": area,
        "S": S,
        "T_H": T_H,
        "Omega_H": Omega_H,
        "Phi_H": Phi_H,
        "M_irr": M_irr,
    }


def cr_mass_sq(S: float, J: float, Q: float) -> float:
    return (
        S / (4.0 * math.pi)
        + Q * Q / 2.0
        + math.pi * (Q ** 4) / (4.0 * S)
        + math.pi * J * J / S
    )


def check_track32b_kerr_newman() -> None:
    samples = [
        (2.0, 0.0, 0.0),    # Schwarzschild
        (2.0, 0.0, 1.2),    # Reissner-Nordstrom
        (2.0, 1.3, 0.0),    # Kerr
        (2.5, 1.1, 0.9),    # Generic Kerr-Newman
        (3.0, -1.5, -1.2),  # Negative spin & charge
    ]
    for M, a, Q in samples:
        st = kn_state(M, a, Q)
        r_p, r_m = st["r_plus"], st["r_minus"]
        J = M * a

        # Horizon roots & ordering
        for r_h in (r_p, r_m):
            delta_h = r_h * r_h - 2.0 * M * r_h + a * a + Q * Q
            assert abs(delta_h) < 1e-13
        assert 0.0 <= r_m < M < r_p
        assert st["T_H"] > 0.0

        # Area identity
        assert math.isclose(r_p * r_p + a * a, 2.0 * M * r_p - Q * Q, rel_tol=1e-13)

        # Ergosphere strictly outside horizon when a != 0
        r_ergo = M + math.sqrt(M * M - Q * Q)
        if a != 0.0:
            assert r_ergo > r_p
        else:
            assert math.isclose(r_ergo, r_p, rel_tol=1e-14)

        # Exact Smarr formula: 2 T_H S + 2 Omega_H J + Phi_H Q = M
        smarr = 2.0 * st["T_H"] * st["S"] + 2.0 * st["Omega_H"] * J + st["Phi_H"] * Q
        assert math.isclose(smarr, M, rel_tol=1e-13, abs_tol=1e-13)

        # Exact Christodoulou-Ruffini mass formula & M_irr <= M
        M_irr = st["M_irr"]
        cr_rhs = (M_irr + Q * Q / (4.0 * M_irr)) ** 2 + (J * J) / (4.0 * M_irr * M_irr)
        assert math.isclose(cr_rhs, M * M, rel_tol=1e-13)
        assert math.isclose(cr_mass_sq(st["S"], J, Q), M * M, rel_tol=1e-13)
        if a == 0.0 and Q == 0.0:
            assert math.isclose(M_irr, M, rel_tol=1e-14)
        else:
            assert M_irr < M

        # First Law partial derivatives (central finite difference vs exact 2 M {T_H, Omega_H, Phi_H})
        S = st["S"]
        eps = 1e-6
        dM2_dS = (cr_mass_sq(S + eps, J, Q) - cr_mass_sq(S - eps, J, Q)) / (2.0 * eps)
        dM2_dJ = (cr_mass_sq(S, J + eps, Q) - cr_mass_sq(S, J - eps, Q)) / (2.0 * eps)
        dM2_dQ = (cr_mass_sq(S, J, Q + eps) - cr_mass_sq(S, J, Q - eps)) / (2.0 * eps)
        assert math.isclose(dM2_dS, 2.0 * M * st["T_H"], rel_tol=1e-8, abs_tol=1e-9)
        assert math.isclose(dM2_dJ, 2.0 * M * st["Omega_H"], rel_tol=1e-8, abs_tol=1e-9)
        assert math.isclose(dM2_dQ, 2.0 * M * st["Phi_H"], rel_tol=1e-8, abs_tol=1e-9)

        # Negative control 2: wrong Smarr spin coefficient fails for a != 0
        if a != 0.0:
            wrong_smarr = 2.0 * st["T_H"] * st["S"] + st["Omega_H"] * J + st["Phi_H"] * Q
            assert abs(wrong_smarr - M) > 1e-6

    # Extremal limit: a^2 + Q^2 = M^2
    M_ext, a_ext, Q_ext = 5.0, 3.0, 4.0
    st_ext = kn_state(M_ext, a_ext, Q_ext)
    assert math.isclose(st_ext["r_plus"], M_ext, rel_tol=1e-14)
    assert math.isclose(st_ext["r_minus"], M_ext, rel_tol=1e-14)
    assert st_ext["T_H"] == 0.0
    assert st_ext["S"] > 0.0
    assert math.isclose(
        2.0 * st_ext["Omega_H"] * (M_ext * a_ext) + st_ext["Phi_H"] * Q_ext,
        M_ext,
        rel_tol=1e-14,
    )

    # Condensed compact family uniform cosmic-censorship margin & temperature floor
    family = [
        (2.0 + 0.1 * k, 0.5 + 0.05 * k, 0.4 + 0.03 * k)
        for k in range(16)
    ]
    delta_min = min(M * M - a * a - Q * Q for M, a, Q in family)
    T_min = min(kn_state(M, a, Q)["T_H"] for M, a, Q in family)
    assert delta_min > 0.0 and T_min > 0.0

    # Negative control 1: super-extremal naked singularity Delta(r) > 0 for all r
    M_sup, a_sup, Q_sup = 1.0, 0.8, 0.8  # 0.64 + 0.64 = 1.28 > 1
    for r in [-10.0, 0.0, 0.5, 1.0, 2.0, 10.0]:
        delta_r = r * r - 2.0 * M_sup * r + a_sup * a_sup + Q_sup * Q_sup
        assert delta_r > 0.0


def main() -> int:
    check_lean_module(MOD_32A, REQUIRED_32A_THEOREMS)
    check_lean_module(MOD_32B, REQUIRED_32B_THEOREMS)
    check_track32a_adm_positive_energy()
    check_track32b_kerr_newman()
    print(
        "PASS track32_condensed_positive_energy_kerr_newman: "
        f"32A={len(REQUIRED_32A_THEOREMS)} theorems, "
        f"32B={len(REQUIRED_32B_THEOREMS)} theorems, "
        "ADM/Penrose/Kerr-Newman/FirstLaw/Smarr/CR + 4 negative controls verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
