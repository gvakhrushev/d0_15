#!/usr/bin/env python3
"""Book 08 §08.48. Retrospective BAO shape test on the 13-point DR2 vector.

No fit of the window, matter density or absolute distance. Project out the
unknown common scale c/(H0 rd) before comparing shapes. Use --fetch --check
to repeat the published calculation. No observational pass/fail threshold.
"""
from __future__ import annotations

import argparse
import io
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.stats import chi2

ROOT = Path(__file__).resolve().parents[1]
PASSPORT_DIR = ROOT / "05_EXPERIMENTS" / "DESI"
MANIFEST = PASSPORT_DIR / "phi_step_h_desi_dr2_manifest.json"
SUMMARY = PASSPORT_DIR / "desi_bao_sde_real_data_summary.json"
DATASET = "DESI_DR2_GAUSSIAN_BAO_ALL_GCcomb"
PHI = (1 + math.sqrt(5)) / 2
DELTA = (math.sqrt(5) - 2) / 2
HALF_GAP = math.sqrt(10) / 40
ROOTS = (1.5 - HALF_GAP, 1.5 + HALF_GAP)
OMEGA_M = 0.31559480312316  # archived D0-COSMO-004 reference point
ORDER = [(0.295, "DV_over_rs")] + [
    (z, quantity) for z in (0.510, 0.706, 0.934, 1.321, 1.484)
    for quantity in ("DM_over_rs", "DH_over_rs")
] + [(2.33, "DH_over_rs"), (2.33, "DM_over_rs")]


def theta(z, shift=0):
    """Two log-Gaussians. The final term imposes H(0)=H0."""
    zc, zr = (PHI*(root - 1 + shift) for root in ROOTS)

    def window(t, centre, width):
        return math.exp(-0.5*((math.log1p(t) - math.log1p(centre))/width)**2)

    def pair(t):
        return DELTA / math.sqrt(5) * (
            window(t, zc, DELTA) - (ROOTS[1]-1)*window(t, zr, DELTA/math.sqrt(PHI))
        )

    return pair(z) - pair(0)*math.exp(-(z/PHI**-5)**2)


def vector(correction):
    def dh(z):
        return math.exp(-correction(z)) / math.sqrt(1 + OMEGA_M*((1+z)**3 - 1))

    def distance(z, kind):
        if kind == "DH_over_rs":
            return dh(z)
        dm, error = quad(dh, 0, z, epsabs=1e-12, epsrel=1e-12)
        if error > 1e-10:
            raise ArithmeticError("Distance quadrature did not converge")
        if kind == "DM_over_rs":
            return dm
        if kind == "DV_over_rs":
            return (z*dm*dm*dh(z))**(1/3)
        raise ValueError(kind)

    return np.array([distance(z, kind) for z, kind in ORDER])


def shape_score(observed, cov, prediction):
    """Squared whitened distance orthogonal to the model ray."""
    n = len(observed)
    if (n < 2 or prediction.shape != (n,) or cov.shape != (n, n)
            or not all(np.isfinite(x).all() for x in (observed, cov, prediction))
            or not np.array_equal(cov, cov.T) or min(prediction) <= 0):
        raise ValueError("Invalid measurements, distances or covariance")
    factor = np.linalg.cholesky(cov)
    y, g = np.linalg.solve(factor, np.column_stack((observed, prediction))).T
    unit = g / np.linalg.norm(g)
    if unit @ y <= 0:
        raise ValueError("Unphysical projected distance scale")
    residual = y - unit*(unit @ y)
    value = float(residual @ residual)
    return {"chi2": round(value, 9), "dof": n-1,
            "gaussian_tail": float(f"{chi2.sf(value, n-1):.10g}")}


def calculate(mean_text, covariance_text, data):
    order, measurements = [], []
    for line in mean_text.splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            z, value, quantity = line.split()
            order.append((float(z), quantity))
            measurements.append(float(value))
    if order != ORDER:
        raise ValueError("Unexpected DESI measurement order")
    cov = np.loadtxt(io.StringIO(covariance_text))
    models = {
        "flat_lcdm": lambda z: 0.0,
        "sde_conditional": theta,
        "control_shift_minus": lambda z: theta(z, -HALF_GAP),
        "control_shift_plus": lambda z: theta(z, HALF_GAP),
    }
    scores = {key: shape_score(np.array(measurements), cov, vector(model))
              for key, model in models.items()}
    return {
        "scope": "retrospective_shape_only", "dataset": DATASET,
        "mean_sha256": data["mean_sha256"], "covariance_sha256": data["covariance_sha256"],
        "parameters": {"omega_m": OMEGA_M, "xi5": PHI**-5, "theta_origin": theta(0),
                       "roots": list(ROOTS), "control_shift_in_lambda": HALF_GAP},
        "distance_scale": "one common scale projected out separately for each fixed shape",
        "scores": scores,
        "delta_chi2_sde_minus_flat": round(
            scores["sde_conditional"]["chi2"] - scores["flat_lcdm"]["chi2"], 9),
    }


def run(data, *, fetch=False, check=False):
    from cert_runtime import assert_json_artifact_matches, output_path, pinned_input

    if (data["dataset_id"] != DATASET or data.get("sample_data") is not False
            or data.get("no_refit") is not True):
        raise ValueError("Expected the pinned DR2 Gaussian vector and covariance")
    mean, cov = (pinned_input(data[name+"_local_path"], data[name+"_sha256"], data[name+"_url"],
                              fetch=fetch) for name in ("mean", "covariance"))
    if mean is None or cov is None:
        print("SKIP_BAO_SDE_EXTERNAL_DATA_REQUIRED")
        return int(check)
    result = calculate(mean.read_text(), cov.read_text(), data)
    if check:
        assert_json_artifact_matches(SUMMARY, result)
    text = json.dumps(result, allow_nan=False, indent=2) + "\n"
    output_path(__file__, SUMMARY.name).write_text(text, encoding="utf-8")
    print("DESI_DR2_RETROSPECTIVE_SHAPE_ONLY")
    print(text, end="")
    return 0


def main(*, fetch=False, check=False):
    data = json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else {}
    if data.get("dataset_id") != DATASET:
        # Legacy three-bin CSVs have no valid likelihood pipeline.
        print("SKIP_DESI_BAO_SDE_VALUE_PIPELINE_NOT_IMPLEMENTED")
        return int(check)
    return run(data, fetch=fetch, check=check)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["desi_dr2", "desi_dr2_official"])
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raise SystemExit(main(fetch=args.fetch, check=args.check))
