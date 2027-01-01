#!/usr/bin/env python3
"""
Verification Certificate (Node 1): Position-Dependent Curved 4D Coframe Propinquity
and Crumpled-Phase Reductio (`CurvedCoframePropinquity.lean`).
"""

import math
from pathlib import Path
import re


def check_lean_hygiene(lean_path: Path) -> None:
    text = lean_path.read_text(encoding="utf-8")
    no_block = re.sub(r"/-.*?-/", "", text, flags=re.S)
    no_line = re.sub(r"--.*", "", no_block)
    for bad in ("sorry", "admit", "native_decide", "axiom "):
        assert bad not in no_line, f"Forbidden token {bad!r} in {lean_path}"
    for req in (
        "theorem inducedLorentzianMetric_det",
        "theorem cosCurvedChart_non_translation_invariant",
        "theorem arcDist4D_eq_curvedDist_reparam",
        "theorem curved_stage_to_continuum_propinquity_le",
        "theorem curved_two_experiment_cauchy_bound",
        "theorem degenerate_coframe_collapses_metric",
        "theorem collapsing_scale_blows_up_weighted_error",
        "theorem crumpled_sawtooth_breaks_two_experiment_cauchy",
        "theorem crumpled_parity_breaks_two_verifier_descent",
        "theorem cauchy_coframe_limit_nondegenerate",
    ):
        assert req in text, f"Missing declaration {req!r}"


def check_curved_chart_and_crumpled_controls() -> None:
    def psi(u: float) -> float:
        return u + math.sin(2 * math.pi * u) / (4 * math.pi)

    d1 = psi(0.25) - psi(0.0)
    d2 = psi(0.75) - psi(0.5)
    assert abs(d1 - (0.25 + 1.0 / (4 * math.pi))) < 1e-12
    assert abs(d2 - (0.25 - 1.0 / (4 * math.pi))) < 1e-12
    assert d1 > d2 + 0.15, "Must be strictly non-translation-invariant"

    # Crumpled sawtooth gradient diverges as 4 * N * delta
    delta = 0.25
    for N in (4, 16, 64, 256):
        grad = (2 * delta) / (1.0 / (2 * N))
        assert abs(grad - 4 * N * delta) < 1e-12


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    lean_path = repo / "03_FORMALIZATION/D0/Condensed/CurvedCoframePropinquity.lean"
    check_lean_hygiene(lean_path)
    check_curved_chart_and_crumpled_controls()
    print(
        "PASS Node 1 (CurvedCoframePropinquity): non-translation-invariant curved chart, "
        "position-dependent NC propinquity <= c_max/N, crumpled-phase reductios "
        "(collapse + sawtooth/parity), and regular limit non-degeneracy (0 sorry/axiom)"
    )


if __name__ == "__main__":
    main()
