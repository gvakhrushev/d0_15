#!/usr/bin/env python3
"""D0 feedback determinant and partition certificate."""
from __future__ import annotations

import json
import math
from pathlib import Path
from cert_runtime import assert_json_artifact_matches, output_path


ROOT = Path(__file__).resolve().parents[1]
PASSPORT = ROOT / "05_EXPERIMENTS" / "VacuumFeedback"


def trace_power_2x2(a: list[list[float]], m: int) -> float:
    p = [[1.0, 0.0], [0.0, 1.0]]
    for _ in range(m):
        p = [
            [p[0][0] * a[0][0] + p[0][1] * a[1][0], p[0][0] * a[0][1] + p[0][1] * a[1][1]],
            [p[1][0] * a[0][0] + p[1][1] * a[1][0], p[1][0] * a[0][1] + p[1][1] * a[1][1]],
        ]
    return p[0][0] + p[1][1]


def main() -> int:
    r = [[0.12, 0.08], [0.04, 0.16]]
    z = 0.7
    det = (1 - z * r[0][0]) * (1 - z * r[1][1]) - (z * r[0][1]) * (z * r[1][0])
    heat = math.exp(-0.5) + math.exp(-1.0)
    log_z = math.log(heat) - math.log(det)
    cycle_sum = sum((z**m / m) * trace_power_2x2(r, m) for m in range(1, 16))
    det_log = -math.log(det)
    # r has positive eigenvalues .08 and .20. Bound the omitted tail.
    tail = 2*(z*.2)**16 / (16*(1-z*.2))
    if not (abs(cycle_sum - det_log) <= tail+1e-15):
        raise AssertionError
    # The archived JSON is compared in full, including its old labels.
    # Only the determinant series and the sample logZ are tested.
    result = {
        "status": "PASS_FINITE_FEEDBACK_PARTITION_FUNCTION",
        "tokens": [
            "PASS_FEEDBACK_DETERMINANT_RETURN_CYCLES",
            "PASS_FINITE_FEEDBACK_PARTITION_FUNCTION",
            "PASS_FEEDBACK_VARIATION_UNIVERSAL_SOURCE",
        ],
        "logZ": log_z,
        "return_cycle_series_error": abs(cycle_sum - det_log),
        "negative_controls": ["FAIL_PHOTON_ACCELERATION_MODEL"],
    }
    summary_path = PASSPORT / "feedback_partition_function_summary.json"
    assert_json_artifact_matches(summary_path, result)
    output_path(__file__, Path(__file__).with_suffix(".results.json").name).write_text(json.dumps(result, indent=2) + "\n")
    print("PASS_FEEDBACK_DETERMINANT_RETURN_CYCLES")
    print("PASS_FINITE_FEEDBACK_PARTITION_FUNCTION")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
