#!/usr/bin/env python3
"""Book 07 §§07.28–29. The simple phase cycle at level n has N = n + 2
vertices. The seam C = L_fine B - B L_coarse has squared norm two at
the first step and four thereafter. Compute the four-factor operator
independently of its Gram formula and test the parallel-edge alternative.
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path
from cert_runtime import output_path

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


ROOT = Path(__file__).resolve().parents[1]
NO_GO = output_path(__file__, "NO_GO_ARCHIVE_SEAM_CURVATURE_ACTION.md")
STATUS = "PASS_ARCHIVE_SEAM_CURVATURE_ACTION"
TOL = 1.0e-10


def archive_fibers(n: int) -> int:
    return n + 2


def cycle_laplacian(size: int) -> np.ndarray:
    if size < 2:
        raise ValueError("the phase archive starts with two vertices")
    lap = np.zeros((size, size), dtype=float)
    for i in range(size):
        neighbours = {(i - 1) % size, (i + 1) % size}
        lap[i, i] = len(neighbours)
        lap[i, list(neighbours)] = -1
    return lap


def complete_graph_laplacian(size: int) -> np.ndarray:
    return size * np.eye(size, dtype=float) - np.ones((size, size), dtype=float)


def projection_vector(n: int, mode: str) -> list[int]:
    target = archive_fibers(n)
    source = archive_fibers(n + 1)
    if mode == "phase":
        return [x % target for x in range(source)]
    if mode == "non_phase":
        return [x if x < target else target // 2 for x in range(source)]
    if mode in {"random_surjective", "random_lift"}:
        rng = random.Random((421 if mode == "random_lift" else 1729) + n)
        values = list(range(target)) + [rng.randrange(target)]
        rng.shuffle(values)
        return values
    raise ValueError(f"unknown projection mode: {mode}")


def lift_matrix(projection: list[int], target: int) -> np.ndarray:
    lift = np.zeros((len(projection), target), dtype=float)
    for source_index, target_index in enumerate(projection):
        lift[source_index, target_index] = 1.0
    return lift


def seam_commutator(
    source_laplacian: np.ndarray,
    target_laplacian: np.ndarray,
    lift: np.ndarray,
) -> np.ndarray:
    return np.dot(source_laplacian, lift) - np.dot(lift, target_laplacian)


def support_entries(matrix: np.ndarray) -> list[list[int]]:
    return np.argwhere(np.abs(matrix) > TOL).astype(int).tolist()


def expected_seam_support(n: int) -> list[list[int]]:
    target = archive_fibers(n)
    source = archive_fibers(n + 1)
    if target == 2:
        return [[1, 0], [1, 1]]
    return [[0, 0], [0, target - 1], [source - 1, 0], [source - 1, 1]]


def matrix_summary(matrix: np.ndarray, support_limit: int = 16) -> dict[str, object]:
    density = float(np.sum(matrix * matrix))
    support = support_entries(matrix)
    return {
        "rank": int(np.linalg.matrix_rank(matrix, tol=TOL)),
        "hs_density": density,
        "frobenius_norm": math.sqrt(density),
        "support": support[:support_limit],
        "support_truncated": len(support) > support_limit,
        "support_size": len(support),
        "trace_square": density,
    }


def canonical_row(n: int) -> dict[str, object]:
    target_size = archive_fibers(n)
    source_size = archive_fibers(n + 1)
    target_laplacian = cycle_laplacian(target_size)
    source_laplacian = cycle_laplacian(source_size)
    lift = lift_matrix(projection_vector(n, "phase"), target_size)
    commutator = seam_commutator(source_laplacian, target_laplacian, lift)
    summary = matrix_summary(commutator)
    expected_support = expected_seam_support(n)
    return {
        "n": n,
        "target_fibers": target_size,
        "source_fibers": source_size,
        "expected_seam_support": expected_support,
        "canonical": summary,
        "lift_pairing": float(np.sum(commutator * lift)),
        "canonical_support_exact": summary["support"] == expected_support,
        "canonical_values": [float(commutator[i, j]) for i, j in expected_support],
    }


def four_density(side: int, multiplicity: int = 1) -> int:
    """Build both full Laplacians first. Small integer inputs give exact products."""
    def twice(a):
        eye = np.eye(len(a), dtype=np.int64)
        return np.kron(a, eye) + np.kron(eye, a)

    b = lift_matrix(projection_vector(side-2, "phase"), side).astype(np.int64)
    v = np.kron(np.kron(b, b), np.kron(b, b))
    coarse = cycle_laplacian(side).astype(np.int64) * multiplicity
    fine = cycle_laplacian(side+1).astype(np.int64)
    c = seam_commutator(twice(twice(fine)), twice(twice(coarse)), v)
    return int(np.sum(c*c))


def negative_row(n: int) -> dict[str, object]:
    target_size = archive_fibers(n)
    source_size = archive_fibers(n + 1)
    target_laplacian = cycle_laplacian(target_size)
    source_laplacian = cycle_laplacian(source_size)

    negatives: dict[str, dict[str, object]] = {}
    for mode in ("random_lift", "non_phase"):
        lift = lift_matrix(projection_vector(n, mode), target_size)
        negatives[mode] = matrix_summary(seam_commutator(source_laplacian, target_laplacian, lift))

    phase_lift = lift_matrix(projection_vector(n, "phase"), target_size)
    negatives["nonlocal_laplacian"] = matrix_summary(
        seam_commutator(complete_graph_laplacian(source_size), target_laplacian, phase_lift)
    )
    # Construct an actual intertwiner on the lift image by a left inverse.
    left_inverse = np.linalg.solve(np.dot(phase_lift.T, phase_lift), phase_lift.T)
    artificial = np.dot(np.dot(phase_lift, target_laplacian), left_inverse)
    negatives["pullback_only_operator"] = matrix_summary(
        seam_commutator(artificial, target_laplacian, phase_lift)
    )
    return negatives


def write_no_go(payload: dict[str, object]) -> None:
    NO_GO.write_text(
        "\n".join(
            [
                "# NO-GO: archive seam curvature/action cert",
                "",
                "Generated by `04_CERTIFICATES/vp_archive_seam_curvature_action.py`.",
                "",
                "The seam commutator failed the rank, support, density, action,",
                "or negative-control checks.",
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
    if "Generated by `04_CERTIFICATES/vp_archive_seam_curvature_action.py`." in text:
        NO_GO.unlink()


def main() -> int:
    base = canonical_row(0)
    product = {n: four_density(n) for n in (2, 3, 4)}
    levels = [1, 2, 3, 5, 8, 13, 21, 34]
    rows = [canonical_row(n) for n in levels]
    negatives = {str(n): negative_row(n) for n in levels}

    densities = [row["canonical"]["hs_density"] for row in rows]
    ranks = [row["canonical"]["rank"] for row in rows]
    support_sizes = [row["canonical"]["support_size"] for row in rows]
    prefix = []
    total = 0
    for n in range(max(levels) + 1):
        total += canonical_row(n)["canonical"]["hs_density"]
        prefix.append(total)

    random_support_fails = all(
        negatives[str(n)]["random_lift"]["support"] != expected_seam_support(n) for n in levels
    )
    non_phase_support_fails = all(
        negatives[str(n)]["non_phase"]["support"] != expected_seam_support(n) for n in levels
    )
    nonlocal_support_fails = all(
        negatives[str(n)]["nonlocal_laplacian"]["support"] != expected_seam_support(n)
        for n in levels
    )
    pullback_only_fails = all(
        negatives[str(n)]["pullback_only_operator"]["rank"] != 2
        and negatives[str(n)]["pullback_only_operator"]["hs_density"] == 0.0
        for n in levels
    )

    checks = {
        "canonical_rank_two": all(rank == 2 for rank in ranks),
        "canonical_support_size_four": all(size == 4 for size in support_sizes),
        "canonical_support_exact": all(row["canonical_support_exact"] for row in rows),
        "canonical_hs_density_four": all(abs(density - 4.0) <= TOL for density in densities),
        "simple_base": base["canonical_support_exact"] and base["canonical"]["rank"] == 1
        and base["canonical_values"] == [-1, 1] and base["lift_pairing"] == 1,
        "phase_lift_pairing": all(row["lift_pairing"] == -2 for row in rows),
        "archive_action_prefix": all(v == 2 + 4*n for n, v in enumerate(prefix)),
        "simple_product_base": product[2] == 324,
        "parallel_edges_change_density": four_density(2, 2) == 864 != product[2],
        "four_factor_seam_has_different_norm": all(
            product[n] == 16*(n+1)**2*(n+4) for n in (3, 4)
        ),
        "negative_random_lift_fails": random_support_fails,
        "negative_non_phase_projection_fails": non_phase_support_fails,
        "negative_nonlocal_laplacian_fails": nonlocal_support_fails,
        "negative_pullback_only_operator_fails": pullback_only_fails,
        "negative_wrong_squared_norm_3_fails": all(abs(v - 3.0) > TOL for v in densities),
        "negative_wrong_squared_norm_5_fails": all(abs(v - 5.0) > TOL for v in densities),
    }

    payload = {
        "status": STATUS if all(checks.values()) else "FAIL_ARCHIVE_SEAM_CURVATURE_ACTION",
        "operator_source": "archive_phase_canonical_laplacian",
        "rg_operator_source": "archive_laplacian_rg_flow",
        "curvature_source": "seam_commutator_density",
        "commutator": "C_n = L_{n+1} B_n - B_n L_n",
        "density": "trace(C_n^T C_n) = sum_ij C_n(i,j)^2",
        "levels": levels,
        "base": base,
        "four_factor_by_side": product,
        "rows": rows,
        "negative_controls": negatives,
        "summary": {
            "ranks": ranks,
            "densities": densities,
            "support_sizes": support_sizes,
            "archive_action_prefix": prefix,
        },
        "checks": checks,
    }

    print("operator_source: archive_phase_canonical_laplacian")
    print("rg_operator_source: archive_laplacian_rg_flow")
    print("curvature_source: seam_commutator_density")
    print("commutator: C_n = L_{n+1} B_n - B_n L_n")

    if all(checks.values()):
        cleanup_stale_no_go()
        print(STATUS)
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0

    write_no_go(payload)
    print("FAIL_ARCHIVE_SEAM_CURVATURE_ACTION")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
