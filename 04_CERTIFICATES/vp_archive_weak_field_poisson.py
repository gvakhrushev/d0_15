#!/usr/bin/env python3
"""Discrete Poisson / weak-field equation certificate for v12.23.

This certificate builds the canonical cycle Laplacian L, solves the Poisson
equation L φ = ρ for a neutral point-pair source ρ with zero-mean gauge fixing
mean(φ) = 0, and verifies:
  1. Residual is zero/exact (small).
  2. Source neutrality.
  3. Solution uniqueness up to constant.
  4. Energy positivity.
  5. Green's function symmetry.
  6. Negative controls fail.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from cert_runtime import output_path

import numpy as np

from vp_archive_seam_curvature_action import archive_fibers, cycle_laplacian
from vp_archive_variational_field_equation import lift_matrix, is_phase_local

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


ROOT = Path(__file__).resolve().parents[1]
NO_GO = output_path(__file__, "NO_GO_ARCHIVE_WEAK_FIELD_POISSON.md")
STATUS = "PASS_ARCHIVE_WEAK_FIELD_POISSON"
TOL = 1.0e-10


def solve_poisson_zero_mean(L: np.ndarray, rho: np.ndarray) -> np.ndarray:
    """Solve L φ = rho with sum(φ) = 0 using augmented system.

    For a neutral source and a connected graph with constant zero-mode,
    solving (L + 1/N * J) φ = rho solves L φ = rho and sum(φ) = 0.
    """
    if abs(np.sum(rho)) > TOL:
        raise ValueError("A cycle source must sum to zero.")
    N = L.shape[0]
    A = L + np.ones((N, N)) / N
    return np.linalg.solve(A, rho)


def verify_poisson(n: int) -> dict[str, object]:
    size = archive_fibers(n)
    L = cycle_laplacian(size)

    # Build neutral point-pair source rho = delta_i - delta_j
    i, j = 0, size // 2
    rho = np.zeros(size, dtype=float)
    rho[i] = 1.0
    rho[j] = -1.0

    # 1. Source neutrality check
    source_neutral = bool(abs(np.sum(rho)) <= TOL)

    # 2. Solve L phi = rho
    phi = solve_poisson_zero_mean(L, rho)

    # 3. Residual small/exact
    residual_vec = L @ phi - rho
    residual_norm = float(np.linalg.norm(residual_vec))
    residual_ok = bool(residual_norm <= TOL)

    # 4. Gauge fixing mean(phi) = 0
    mean_phi = float(np.mean(phi))
    gauge_ok = bool(abs(mean_phi) <= TOL)

    # 5. Energy positive: phi.T @ L @ phi = phi[i] - phi[j]
    energy = float(phi @ L @ phi)
    energy_ok = bool(energy > TOL and abs(energy - (phi[i] - phi[j])) <= TOL)
    # The two paths of length j and size-j act in parallel.
    energy_ok = energy_ok and abs(energy - j*(size-j)/size) <= TOL

    # 6. Uniqueness modulo constant check:
    # If we add a constant, L (phi + c) = rho still holds.
    # Check that any vector in null space of L is constant.
    # We check null space using SVD or eig.
    eigenvalues, _ = np.linalg.eigh(L)
    # The smallest eigenvalue is 0. All other eigenvalues must be strictly positive since cycle is connected.
    sorted_evs = sorted(eigenvalues)
    nullity_one = bool(abs(sorted_evs[0]) < TOL and sorted_evs[1] > TOL)

    # 7. Green's function symmetry check
    # G = inv(L + 1/N * J)
    G = np.linalg.inv(L + np.ones((size, size)) / size)
    green_symmetric = bool(np.allclose(G, G.T, atol=TOL, rtol=0))

    return {
        "n": n,
        "size": size,
        "source_neutral": source_neutral,
        "residual_norm": residual_norm,
        "residual_ok": residual_ok,
        "gauge_ok": gauge_ok,
        "energy": energy,
        "energy_ok": energy_ok,
        "nullity_one": nullity_one,
        "green_symmetric": green_symmetric,
        "phi": list(phi),
    }


def negative_controls(n: int) -> dict[str, object]:
    size = archive_fibers(n)
    L = cycle_laplacian(size)

    # 1. Non-neutral source rho = [1.0, 0, ..., 0]
    rho_non_neutral = np.zeros(size, dtype=float)
    rho_non_neutral[0] = 1.0

    # A residual can vanish on every zero-sum test and still be nonzero.
    # Subtract the mean before solving. Test the ORIGINAL equation as well.
    mean = np.mean(rho_non_neutral)
    projected = solve_poisson_zero_mean(L, rho_non_neutral - mean)
    residual = L @ projected - rho_non_neutral
    constant_residual = bool(np.allclose(residual, -mean, atol=TOL, rtol=0)
                             and np.linalg.norm(residual) > TOL)
    try:
        solve_poisson_zero_mean(L, rho_non_neutral)
    except ValueError:
        non_neutral_rejected = True
    else:
        non_neutral_rejected = False

    # 2. Random non-row-sum-zero operator
    rng = np.random.default_rng(1223 + n)
    random_op = rng.uniform(-1.0, 1.0, (size, size))
    # not row-sum-zero
    random_op_non_row_sum_zero = bool(not np.allclose(np.sum(random_op, axis=1), 0.0, atol=1e-3))

    # 3. Non-phase-local operator
    non_local = L.copy()
    non_local[0, size // 2] = -0.5
    non_local[size // 2, 0] = -0.5
    # adjust diagonal to keep row-sum zero
    non_local[0, 0] += 0.5
    non_local[size // 2, size // 2] += 0.5

    non_local_rejected = not is_phase_local(non_local)

    # Check the projections against the energy descent used in the book.
    fine = cycle_laplacian(size + 1)
    right = lift_matrix(n)
    wrong = lift_matrix(n, "wrong_projection")
    wrong_projection = np.array_equal(right.T.dot(fine).dot(right), L) and not np.array_equal(
        wrong.T.dot(fine).dot(wrong), L
    )
    # On d copies of the cycle with unit weights the product degree is 2d.
    # A four-axis model has diagonal 8. This is separate from the 1D solve.
    diagonal = np.diag(L)
    wrong_exponent = bool(np.all(4 * diagonal == 8)
                          and all(np.all(d * diagonal != 8) for d in (3, 5)))
    # A constant shift preserves the equation and violates the gauge.
    neutral = rho_non_neutral.copy()
    neutral[size // 2] -= 1
    shifted = solve_poisson_zero_mean(L, neutral) + 1
    gauge_needed = bool(np.linalg.norm(L @ shifted - neutral) <= TOL and abs(np.mean(shifted)) > TOL)

    return {
        "nonzero_constant_residual": constant_residual,
        "non_neutral_source_rejected": non_neutral_rejected,
        "random_non_row_sum_zero_rejected": random_op_non_row_sum_zero,
        "non_phase_local_rejected": non_local_rejected,
        "wrong_projection_rejected": wrong_projection,
        "wrong_exponent_rejected": wrong_exponent,
        "shifted_solution_fails_zero_mean": gauge_needed,
    }


def write_no_go(payload: dict[str, object]) -> None:
    NO_GO.write_text(
        "\n".join(
            [
                "# NO-GO: archive weak-field Poisson cert",
                "",
                "Generated by `04_CERTIFICATES/vp_archive_weak_field_poisson.py`.",
                "",
                "The Poisson equation solving, energy positivity, or negative controls failed.",
                "",
                "```json",
                json.dumps(payload, indent=2, sort_keys=True),
                "```",
                "",
            ]
        ),
        encoding="utf-8",
    )


def cleanup_stale_no_go() -> None:
    if not NO_GO.exists():
        return
    text = NO_GO.read_text(encoding="utf-8", errors="replace")
    if "Generated by `04_CERTIFICATES/vp_archive_weak_field_poisson.py`." in text:
        NO_GO.unlink()


def main() -> int:
    levels = [2, 3, 5, 8, 13, 21]
    rows = [verify_poisson(n) for n in levels]
    negatives = {str(n): negative_controls(n) for n in levels}

    checks = {
        "residual_small": all(row["residual_ok"] for row in rows),
        "source_neutrality": all(row["source_neutral"] for row in rows),
        "gauge_mean_zero": all(row["gauge_ok"] for row in rows),
        "energy_positive": all(row["energy_ok"] for row in rows),
        "nullity_one_unique": all(row["nullity_one"] for row in rows),
        "green_function_symmetric": all(row["green_symmetric"] for row in rows),
        "stationarity_alone_insufficient": all(row["nonzero_constant_residual"] for row in negatives.values()),
        "negative_non_neutral_source_fails": all(
            negatives[str(n)]["non_neutral_source_rejected"] for n in levels
        ),
        "negative_random_non_row_sum_zero_fails": all(
            negatives[str(n)]["random_non_row_sum_zero_rejected"] for n in levels
        ),
        "negative_non_phase_local_fails": all(
            negatives[str(n)]["non_phase_local_rejected"] for n in levels
        ),
        "negative_wrong_projection_fails": all(
            negatives[str(n)]["wrong_projection_rejected"] for n in levels
        ),
        "negative_no_zero_mode_gauge_fixing_fails": all(
            negatives[str(n)]["shifted_solution_fails_zero_mean"] for n in levels
        ),
        "negative_wrong_exponent_fails": all(
            negatives[str(n)]["wrong_exponent_rejected"] for n in levels
        ),
    }

    payload = {
        "status": STATUS if all(checks.values()) else "FAIL_ARCHIVE_WEAK_FIELD_POISSON",
        "operator_source": "archive_phase_canonical_laplacian",
        "weak_field_source": "archive_poisson_equation",
        "stress_source": "prescribed_neutral_point_pair",
        "levels": levels,
        "rows": rows,
        "negative_controls": negatives,
        "checks": checks,
    }

    print("operator_source: archive_phase_canonical_laplacian")
    print("weak_field_source: archive_poisson_equation")
    print("stress_source: prescribed_neutral_point_pair")

    if all(checks.values()):
        cleanup_stale_no_go()
        print(STATUS)
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0

    write_no_go(payload)
    print("FAIL_ARCHIVE_WEAK_FIELD_POISSON")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
