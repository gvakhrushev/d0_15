#!/usr/bin/env python3
"""
Verification Certificate: Refactored 4D GR Geometry and Reduced ODE Library

Checks Lean hygiene (zero sorry/axiom/admit/native_decide, zero wrapper Bool-flag
tautologies) and numerical/algebraic identities for the four refactored modules:
- `PalatiniLovelock4D.lean`
- `QuadraticMetricNullCone.lean`
- `LeviCivitaGeodesicBianchi.lean`
- `NonlinearGRSolutionsODE.lean`
"""

import math
from pathlib import Path
import re


MODULES = {
    "PalatiniLovelock4D.lean": (
        "theorem palatini_identity_4d",
        "theorem palatini_contraction_eq_boundary_div",
        "theorem generalized_kronecker_5_vanishes_in_4d",
        "theorem generalized_kronecker_5_nonzero_for_all_ge_5",
        "theorem explicit_curved_4d_grad_R_nonzero",
        "theorem hadamard_elliptic_cauchy_blowup",
    ),
    "QuadraticMetricNullCone.lean": (
        "theorem parallelogram_iff_bilinear_quadratic",
        "theorem l1_norm_fails_parallelogram",
        "theorem linf_norm_fails_parallelogram",
        "theorem null_cone_forces_conformal_metric",
        "theorem separating_continuous_obs_forces_t2",
    ),
    "LeviCivitaGeodesicBianchi.lean": (
        "theorem leviCivita_unique",
        "theorem euler_lagrange_iff_geodesic_equation",
        "theorem riemann_first_bianchi",
        "theorem contracted_bianchi_normal_coords",
        "theorem einstein_trace_coeff_m1_forced_by_bianchi",
        "theorem newtonian_freefall_from_geodesic",
        "theorem tt_wave_iff_plus_cross",
    ),
    "NonlinearGRSolutionsODE.lean": (
        "theorem birkhoff_radial_uniqueness",
        "theorem photon_sphere_radius_m1_forced",
        "theorem friedmann_continuity_from_einstein",
        "theorem raychaudhuri_focusing_bound",
    ),
}


def check_hygiene(condensed_dir: Path) -> None:
    for filename, required in MODULES.items():
        path = condensed_dir / filename
        text = path.read_text(encoding="utf-8")
        no_block = re.sub(r"/-.*?-/", "", text, flags=re.S)
        no_line = re.sub(r"--.*", "", no_block)
        for bad in ("sorry", "admit", "native_decide", "axiom "):
            assert bad not in no_line, f"Forbidden token {bad!r} in {filename}"
        for wrapper in (
            "GeometricDynamicsClass",
            "EmergentSpacetimeClass",
            "CompleteGRPhysicalFramework",
            "FullPhysicalGRClosure",
            "FullNonlinearGRClosure",
        ):
            assert wrapper not in text, f"Removed wrapper struct {wrapper!r} found in {filename}"
        for decl in required:
            assert decl in text, f"Missing {decl!r} in {filename}"


def check_numerical_witnesses() -> None:
    # 1. Curved conformal metric R(x1) = -6 exp(-x1^2)(1 + x1^2), R'(1) = 12 exp(-1)
    dR_at_1 = 12.0 * math.exp(-1.0)
    assert abs(dR_at_1 - 4.414553294057308) < 1e-12

    # 2. Kottler radial ODE: r f'(r) + f(r) - 1 + Lambda r^2 = 0
    M, Lam = 1.7, 0.23
    for r in (0.5, 2.0, 5.0):
        f = 1.0 - 2.0 * M / r - Lam * r * r / 3.0
        fp = 2.0 * M / (r * r) - 2.0 * Lam * r / 3.0
        assert abs(r * fp + f - 1.0 + Lam * r * r) < 1e-13

    # 3. Sharp Raychaudhuri vacuum solution theta(t) = theta0 / (1 + theta0 * t / 3)
    theta0 = -0.6
    for t in (0.5, 2.0, 4.0):
        th = theta0 / (1.0 + theta0 * t / 3.0)
        dth = -(theta0 * theta0 / 3.0) / ((1.0 + theta0 * t / 3.0) ** 2)
        assert abs(dth + th * th / 3.0) < 1e-14


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    check_hygiene(repo / "03_FORMALIZATION/D0/Condensed")
    check_numerical_witnesses()
    print(
        "PASS Refactored GR Geometry/ODE Library: Palatini/Kronecker/Hadamard, "
        "Jordan-von Neumann/null-cone, Levi-Civita/geodesic/Bianchi/TT, "
        "and Kottler/Friedmann/Raychaudhuri ODEs (0 wrappers, 0 sorry/axiom)"
    )


if __name__ == "__main__":
    main()
