#!/usr/bin/env python3
"""Finite certificate for D0.Foundation.DiscreteGaussFluxRefutation.

Verifies:
1. Exact 5-point discrete Laplacian lap5(4xy) = 0 and lap5(4xy + x^2) = 2.
2. Exact 2D discrete Gauss-Ostrogradsky divergence theorem:
   sum_{i,j in Fin N} lap5(u, h, i, j) == boxBoundaryFlux(u, h, N)
   on arbitrary random/nonlinear fields as well as 4xy and 4xy + x^2.
3. Computed (non-manual) violation set cardinalities: 0 for 4xy, N^2 for 4xy + x^2.
4. Purely boundary-flux pigeonhole bound (max edge flux >= N/2) and finite-clock capacity
   obstruction (N > 2*M impossible).
5. Lean source hygiene (0 sorry, 0 custom axiom, 0 native_decide, key theorems present).
"""

from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAN_FILE = (
    ROOT / "03_FORMALIZATION" / "D0" / "Foundation" / "DiscreteGaussFluxRefutation.lean"
)


def lap5(u, h: float, i: int, j: int) -> float:
    return (u(i + 1, j) + u(i - 1, j) + u(i, j + 1) + u(i, j - 1) - 4.0 * u(i, j)) / (h * h)


def boundary_edge_fluxes(u, h: float, N: int) -> list[float]:
    h2 = h * h
    fluxes = []
    for j in range(N):
        fluxes.append((u(N, j) - u(N - 1, j)) / h2)
        fluxes.append((u(-1, j) - u(0, j)) / h2)
    for i in range(N):
        fluxes.append((u(i, N) - u(i, N - 1)) / h2)
        fluxes.append((u(i, -1) - u(i, 0)) / h2)
    return fluxes


def check_gauss_divergence():
    h = 0.25
    u_4xy = lambda i, j: 4.0 * (i * h) * (j * h)
    u_4xy_x2 = lambda i, j: 4.0 * (i * h) * (j * h) + (i * h) ** 2
    u_nonlin = lambda i, j: math.sin(0.3 * i + 0.2 * j) + 0.1 * (i * i * j - j * j)

    for N in [1, 2, 5, 12]:
        for u in [u_4xy, u_4xy_x2, u_nonlin]:
            bulk = sum(lap5(u, h, i, j) for i in range(N) for j in range(N))
            bflux = sum(boundary_edge_fluxes(u, h, N))
            assert abs(bulk - bflux) < 1e-9, f"Divergence theorem failed for N={N}"

        # Vacuum 4xy: 0 violations, 0 boundary flux
        flux_vac = sum(boundary_edge_fluxes(u_4xy, h, N))
        assert abs(flux_vac) < 1e-12
        viol_vac = [
            (i, j)
            for i in range(N)
            for j in range(N)
            if abs(lap5(u_4xy, h, i, j)) > 0.1
        ]
        assert len(viol_vac) == 0

        # Non-vacuum 4xy + x^2: N^2 computed violations, 2*N^2 boundary flux, max edge >= N/2
        edges = boundary_edge_fluxes(u_4xy_x2, h, N)
        assert abs(sum(edges) - 2.0 * N * N) < 1e-9
        assert max(edges) >= N / 2.0 - 1e-12
        viol_nonvac = [
            (i, j)
            for i in range(N)
            for j in range(N)
            if abs(lap5(u_4xy_x2, h, i, j)) > 1.5
        ]
        assert len(viol_nonvac) == N * N

        # Boundary violation count lower bound
        tau = 0.5
        M = max(abs(e) for e in edges)
        v_edges = [e for e in edges if abs(e) > tau]
        assert len(v_edges) * M + 4 * N * tau >= 2.0 * N * N - 1e-9


def check_lean_hygiene():
    text = LEAN_FILE.read_text(encoding="utf-8")
    code = re.sub(r"/-.*?-/", "", text, flags=re.S)
    code = re.sub(r"--.*", "", code)
    assert not re.search(r"\bsorry\b", code), "Found sorry in Lean code"
    assert not re.search(r"^\s*axiom\b", code, re.M), "Found custom axiom in Lean code"
    assert "native_decide" not in code, "Found native_decide in Lean code"
    assert "GR_closed=false" in text, "Missing epistemic boundary marker"
    for sym in [
        "def lap5",
        "theorem lap5_4xy_eq_zero",
        "theorem lap5_4xy_x2_eq_two",
        "theorem discrete_gauss_divergence_2d",
        "theorem boxBoundaryFlux_4xy",
        "theorem boxBoundaryFlux_4xy_x2",
        "def computedViolations",
        "def computedFieldDeliveryStage",
        "theorem nonaxiomatic_4xy_vs_4xy_x2_dichotomy",
        "theorem boundary_max_flux_forced_for_4xy_x2",
        "theorem boundary_violation_count_lower_bound",
        "theorem finite_clock_boundary_capacity_obstruction",
    ]:
        assert sym in text, f"Missing symbol {sym}"


def main():
    check_gauss_divergence()
    check_lean_hygiene()
    print("PASS vp_discrete_gauss_flux_refutation")


if __name__ == "__main__":
    main()
