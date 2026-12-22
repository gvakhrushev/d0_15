#!/usr/bin/env python3
"""Book 08 §08.47. Replay the radial smoothing test and separate the seam example.

The two historical model criteria are frozen in the archived halo passport.
They do not constitute a test of a hull-boundary prediction or lensing.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
from statistics import median

import numpy as np

from cert_runtime import assert_json_artifact_matches, output_path, pinned_input

ROOT = Path(__file__).resolve().parents[1]
DIRECTORY = ROOT / "05_EXPERIMENTS" / "SPARC"
MANIFEST = DIRECTORY / "sparc_manifest.json"
SUMMARY = DIRECTORY / "sparc_radial_comparison.json"
PHI = (1+math.sqrt(5))/2


def commutator_seam_energy(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return np.sum(np.abs(a@b - b@a)**2)


def parse(text):
    curves = defaultdict(list)
    lines = text.splitlines()
    if not (len(lines) > 25 and lines[24].startswith("-----") and "Vgas" in lines[14]):
        raise ValueError("Unexpected SPARC header")
    for line in lines[25:]:
        name, *columns = line.split()
        distance, radius, obs, error, gas, disk, bulge, sb_disk, sb_bulge = map(float, columns)
        if radius <= 0 or not all(math.isfinite(v) for v in (radius, obs, gas, disk, bulge)):
            raise ValueError(f"Invalid velocity or radius for {name}")
        curves[name].append((radius, obs, gas, disk, bulge))
    if len(curves) != 175 or sum(map(len, curves.values())) != 3391:
        raise ValueError("Incomplete SPARC table")
    return curves


def response(radii, acceleration):
    """Causal exponential sum of positive radial increments, scale Rmax/phi."""
    previous_radius = previous_acceleration = total = 0.0
    for radius, value in zip(radii, acceleration):
        total *= math.exp(-(radius-previous_radius)*PHI/radii[-1])
        total += max(0, value-previous_acceleration)
        previous_radius, previous_acceleration = radius, value
        yield total


def score(curves, signed):
    x, y, correlations = [], [], []
    used = negative_gas = negative_total = 0
    for rows in curves.values():
        if len(rows) < 5:
            continue
        used += 1
        r, obs, gas, disk, bulge = np.asarray(sorted(rows)).T
        parts = np.array([gas, disk, bulge])
        # Eq. 2 at the same unit mass-to-light ratios as in the archived test.
        # Keep the radial force signed even if the net term is outward.
        force = np.sum(parts*(np.abs(parts) if signed else parts), axis=0)
        negative_gas += int(np.sum(gas < 0))
        negative_total += int(np.sum(force < 0))
        target = np.maximum(obs**2 - force, 0)/r
        model = np.array(list(response(r, force/r)))
        if np.ptp(target) > 0 and np.ptp(model) > 0:
            correlations.append(float(np.corrcoef(target, model)[0, 1]))
        x.extend(model)
        y.extend(target)
    x, y = np.asarray(x), np.asarray(y)
    gamma = math.fsum(x*y)/math.fsum(x*x)
    rmse = float(np.sqrt(np.mean((gamma*x-y)**2)))
    baseline = float(np.sqrt(np.mean(y**2)))
    positive = sum(c > 0 for c in correlations)
    return {
        "curves_with_at_least_five_points": used, "rows": len(x),
        "negative_gas_rows_used": negative_gas, "negative_total_force_rows": negative_total,
        "defined_correlations": len(correlations), "positive_correlations": positive,
        "median_correlation": median(correlations),
        "shape_criterion_met": median(correlations) > 0 and 2*positive > len(correlations),
        "global_gamma": gamma, "rmse_one_scale": rmse, "rmse_zero": baseline,
        "two_percent_criterion_met": rmse < 0.98*baseline,
    }


def main(*, fetch=False, check=False):
    z = [[1, 0], [0, -1]]
    if (commutator_seam_energy(z, [[2, 0], [0, 3]]) != 0
            or commutator_seam_energy(z, [[0, 1], [1, 0]]) != 8):
        raise AssertionError("wrong commutator control")
    print("PASS_SEAM_GAP_FORM")
    data = json.loads(MANIFEST.read_text())
    path = pinned_input(data["local_path"], data["sha256"], data["download_url"], fetch=fetch)
    if path is None:
        print("SKIP_SPARC_EXTERNAL_DATA_REQUIRED")
        return int(check)
    curves = parse(path.read_text())
    result = {"sha256": data["sha256"], "galaxies_total": len(curves), "rows_total": 3391,
              "signed_at_unit_mass_to_light": score(curves, True),
              "archived_unsigned_convention": score(curves, False),
              "hull_boundary_test": "no independently specified velocity map"}
    if check:
        assert_json_artifact_matches(SUMMARY, result)
    text = json.dumps(result, indent=2, allow_nan=False)+"\n"
    output_path(__file__, SUMMARY.name).write_text(text)
    print("SPARC_RADIAL_MODEL_ONLY")
    print(text, end="")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raise SystemExit(main(fetch=args.fetch, check=args.check))
