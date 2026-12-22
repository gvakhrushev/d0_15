"""PHI-P_DESI_01. The two quasar catalogues have one frozen count statistic."""
from __future__ import annotations

import argparse
import json
import math
from typing import Any

import numpy as np
from scipy.special import gammaln
from scipy.stats import binom

from cert_runtime import ROOT, assert_json_artifact_matches, output_path

PASSPORT = ROOT / "05_EXPERIMENTS" / "DESI"
PHI = (1.0 + math.sqrt(5.0)) / 2.0
LEVELS = (1.0, 2.0, 3.0)
PRIMARY_DELTA = 0.01
DIAGNOSTIC_DELTAS = (0.005, 0.02)


def binomial_tail(core: int, side: int) -> tuple[str, float]:
    """P[Binom(core+side, 1/2) >= core], stable far below double p-value range."""
    total = core + side
    if min(core, side) < 0 or total == 0:
        raise ValueError("Expected nonnegative counts and a nonempty bin")
    if core <= total / 2:
        tail = float(binom.sf(core - 1, total, 0.5))
        if not 0 < tail <= 1:
            raise ArithmeticError("Invalid binomial tail")
        log10_tail = math.log10(tail)
    else:
        # Sum the decreasing upper tail relative to P(X=core).  This avoids the underflow of
        # scipy's probability value while retaining an exact binomial (not Gaussian) statistic.
        log_pmf = (
            gammaln(total + 1)
            - gammaln(core + 1)
            - gammaln(total - core + 1)
            - total * math.log(2.0)
        )
        relative_sum = 1.0
        term = 1.0
        for value in range(core, total):
            term *= (total - value) / (value + 1)
            relative_sum += term
            if term < 1e-16 * relative_sum:
                break
        log10_tail = (log_pmf + math.log(relative_sum)) / math.log(10.0)
    exponent = math.floor(log10_tail)
    mantissa = 10.0 ** (log10_tail - exponent)
    return f"{mantissa:.11f}e{exponent:+d}", log10_tail


def counts_for_levels(z: np.ndarray, levels: tuple[float, ...], delta: float) -> dict[str, Any]:
    good = np.isfinite(z) & (z > 0.0)
    x = np.log1p(z[good]) / math.log(PHI)
    per_level = []
    pooled_core = 0
    pooled_side = 0
    pooled_outer = 0
    for level in levels:
        distance = np.abs(x - level)
        core = int(np.count_nonzero(distance <= delta))
        side = int(np.count_nonzero((distance > delta) & (distance <= 2.0 * delta)))
        outer = int(np.count_nonzero((distance > 2.0 * delta) & (distance <= 3.0 * delta)))
        p_value, log10_p = binomial_tail(core, side)
        per_level.append({
            "level": level,
            "z_level": PHI ** level - 1.0,
            "core": core,
            "adjacent_equal_width_control": side,
            "outer_equal_width_control": outer,
            "core_fraction": core / (core + side),
            "one_sided_p_value": p_value,
            "log10_p_value": log10_p,
        })
        pooled_core += core
        pooled_side += side
        pooled_outer += outer
    pooled_p, pooled_log10_p = binomial_tail(pooled_core, pooled_side)
    return {
        "levels": list(levels),
        "delta": delta,
        "finite_positive_redshifts": int(good.sum()),
        "pooled_core": pooled_core,
        "pooled_adjacent_equal_width_control": pooled_side,
        "pooled_outer_equal_width_control": pooled_outer,
        "pooled_core_fraction": pooled_core / (pooled_core + pooled_side),
        "pooled_one_sided_p_value": pooled_p,
        "pooled_log10_p_value": pooled_log10_p,
        "per_level": per_level,
    }


def compare(z):
    primary = counts_for_levels(z, LEVELS, PRIMARY_DELTA)
    controls = {
        "diagnostic_widths": {str(d): counts_for_levels(z, LEVELS, d) for d in DIAGNOSTIC_DELTAS},
        "half_phase": counts_for_levels(z, tuple(x + 0.5 for x in LEVELS), PRIMARY_DELTA),
    }
    same_sign = all(r["core"] > r["adjacent_equal_width_control"] for r in primary["per_level"])
    significant = primary["pooled_log10_p_value"] < math.log10(0.001)
    return primary, controls, significant, same_sign


def run_cli(run):
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="Download missing public inputs")
    parser.add_argument("--check", action="store_true", help="Fail on missing data or verdict drift")
    return run(**vars(parser.parse_args()))


def report(script, summary, result, *, check, historical_sha=None):
    if check:
        # Live VizieR responses contain a timestamp. Compare historical
        # metadata against its own manifest, every statistic against this run.
        # Only the caller verifying the separately pinned rows sets historical_sha.
        expected = dict(result, data_sha256=historical_sha) if historical_sha else result
        assert_json_artifact_matches(summary, expected)
    output_path(script, summary.name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(result["leg"], result["data_sha256"], "mirror" if historical_sha else "original")
    primary = result["primary"]
    print(
        "PRIMARY "
        f"core={primary['pooled_core']} side={primary['pooled_adjacent_equal_width_control']} "
        f"fraction={primary['pooled_core_fraction']:.9f} "
        f"p={primary['pooled_one_sided_p_value']} log10_p={primary['pooled_log10_p_value']:.6f}"
    )
    for row in primary["per_level"]:
        print(
            f"LEVEL n={row['level']:.0f} z={row['z_level']:.9f} "
            f"core={row['core']} side={row['adjacent_equal_width_control']} "
            f"fraction={row['core_fraction']:.9f} log10_p={row['log10_p_value']:.6f}"
        )
    print(result["decision"])
    return 0
