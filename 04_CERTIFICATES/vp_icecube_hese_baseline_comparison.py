#!/usr/bin/env python3
"""Replay the three-bin extrapolation as a diagnostic. Exposure remains missing."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import math

from cert_runtime import assert_json_artifact_matches, output_path
from vp_neutrino_phason_decoherence_passport import (
    BASELINE_SKIP_TOKEN, PASSPORT_DIR, SKIP_TOKEN, event_curve,
)

SUMMARY = PASSPORT_DIR / "icecube_hese_baseline_summary.json"


def compare(rows):
    energy = [r["energy"] for r in rows]
    lo, hi = min(energy), max(energy)
    # Preserve the exact sample endpoints. Exponentiating the logged minimum
    # previously gave a value greater than the smallest observation.
    if lo <= 0 or hi <= lo:
        raise ValueError("Expected a nontrivial positive energy interval")
    a, b = (lo*(hi/lo)**(k/3) for k in (1, 2))
    groups = [[], [], []]
    for row in rows:
        groups[int(row["energy"] >= a) + int(row["energy"] >= b)].append(row)
    low, mid, high = counts = [len(g) for g in groups]
    if not min(counts) or sum(counts) != len(rows):
        raise ValueError("Expected three nonempty, exhaustive bins")
    damping = math.fsum(r["damping_d0"] for r in groups[-1])/high
    mu = mid**2/low
    damped = mu*damping
    if not 0 < damping <= 1:
        raise ValueError("Invalid high-bin attenuation")
    return {
        "physical_status": BASELINE_SKIP_TOKEN,
        "events": len(rows), "topology": dict(Counter(r["reconstruction"] for r in rows)),
        "bin_edges_native_units": [lo, a, b, hi], "counts": counts,
        "diagnostic_only": {
            "mean_high_attenuation": damping, "mu_high_null": mu, "mu_high_damped": damped,
            "delta_poisson_loglik": high*math.log(damping) - (damped-mu),
            "delta_pearson_chi2": (high-damped)**2/damped - (high-mu)**2/mu,
        },
    }


def main(*, fetch=False, check=False):
    rows = event_curve(fetch=fetch)
    if not rows:
        print(SKIP_TOKEN)
        return int(check)
    result = compare(rows)
    if check:
        assert_json_artifact_matches(SUMMARY, result)
    text = json.dumps(result, indent=2, allow_nan=False)+"\n"
    output_path(__file__, SUMMARY.name).write_text(text)
    print(BASELINE_SKIP_TOKEN)
    print(text, end="")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raise SystemExit(main(fetch=args.fetch, check=args.check))
