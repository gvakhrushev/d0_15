#!/usr/bin/env python3
"""Replay the archived MERS V10 scores. No detector strain enters this calculation."""
import csv
import json
import math
from statistics import mean

from cert_runtime import ROOT, assert_json_artifact_matches, file_sha256

DATA = ROOT / "05_EXPERIMENTS/GWOSC_LIGO/MERS_V10"
DIGEST = "640a9d7022adaca76ef24a6fccf010f0141ee3ad4c1fe7ba671ceb62a5796c87"
PHI = (1 + math.sqrt(5)) / 2


def scores(path):
    events = {}
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            event = events.setdefault(row["event"], {})
            alpha, q, score = (float(row[key]) for key in ("alpha", "q", "score"))
            if (not row["event"] or alpha in event or not math.isfinite(score)
                    or not math.isclose(PHI**alpha, q, rel_tol=1e-13)):
                raise ValueError(f"Invalid scan row {row}")
            event[alpha] = score
    if len(events) != 6 or any(sorted(round(200*a, 9) for a in e) != list(range(100, 361))
                               for e in events.values()):
        raise ValueError("Expected six complete sweeps over the registered V10 grid")
    return events


def calculate(events):
    grid = sorted(next(iter(events.values())))

    def population(omit=None):
        return {a: mean(e[a] for key, e in events.items() if key != omit) for a in grid}

    curve = population()
    held_out = {}
    for key, e in events.items():
        train = population(key)
        pick = max(grid, key=train.get)
        held_out[key] = (pick, e[pick] - e[1.0])
    result = {
        "best_alpha": max(grid, key=curve.get),
        "phi_rank": 1 + sum(v > curve[1.] for v in curve.values()),
        "phi_score": curve[1.],
        "loo_mean_delta": mean(v for _, v in held_out.values()),
        "status": "MERS_V10_COMPLETE",
    }
    return result, held_out


def main():
    path = DATA / "mers_v10_population_alpha_sweep_raw.csv"
    if file_sha256(path) != DIGEST:
        raise ValueError("The archived V10 score table changed")
    result, held_out = calculate(scores(path))
    for name in ("mers_v10_report.json", "mers_v10_population_alpha_report.json"):
        assert_json_artifact_matches(DATA / name, result)
    print(json.dumps({"summary": result, "held_out_alpha_and_delta": held_out}, indent=2))
    print("PASS_MERS_V10_SCORE_REPLAY_ONLY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
