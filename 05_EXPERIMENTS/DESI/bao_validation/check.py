"""Offline retrospective DESI DR2 block validation for §08.48. Writes only to stdout."""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
from pathlib import Path

import numpy as np

from bao_fit import MODELS, OMEGA, RUNS, compute
from range_check import verify_ranges
from deletions import deletions
from bao_inputs import ARCHIVED, HERE, ORDER, SUMMARY, VERDICT, load, pinned, require

COLUMNS = ("run", "model", "held_z", "omega_m", "scale", "training_score",
           "held_or_sum", "residual_1", "residual_2")


def close(x, target, tag, tol=2e-8):
    require(math.isfinite(x) and math.isfinite(target) and abs(x - target) <= tol,
            f"{tag}: {x} differs from {target} (absolute tolerance {tol})")


def compare_reference(runs, text):
    """60 fits including all original-scale residuals in each held block."""
    rows = csv.reader(io.StringIO(text))
    require(tuple(next(rows)) == COLUMNS, "reference schema")
    seen = set()
    maximum = 0.0
    for row in rows:
        require(len(row) == len(COLUMNS), "reference width")
        name, model, z = key = tuple(row[:3])
        require(key not in seen, "duplicate reference")
        seen.add(key)
        case = runs[name][model]
        fit = case if z == "all" else case["folds"][z]
        values = [fit["omega_m"], fit["scale"], fit["training_score"],
                  fit["total"] if z == "all" else fit["held_score"], *fit.get("residuals", [])]
        fields = row[3:]
        require(all(f == "" for f in fields[len(values):]), "extra residual")
        for i, value in enumerate(values):
            number = float(fields[i])
            close(value, number, (key, COLUMNS[i + 3]), 2e-8 if i else 2e-10)
            maximum = max(maximum, abs(number - value))
    expected = {(name, model, z) for name, (zs, _) in RUNS.items()
                for model in MODELS for z in ["all", *map(str, zs)]}
    require(seen == expected, "incomplete reference")
    return maximum


def check_radial_passport(data):
    """Six marginal DH rows. They must not be replaced by a conditional precision slice."""
    verdict = json.loads(pinned(VERDICT))
    require(verdict["decision"] == "REJECT_DIRECT_PHYSICAL_STEP_H" and verdict["dof"] == 5,
            "wrong step-H passport")
    ids = [i for i, (_, kind) in enumerate(ORDER) if kind == "DH_over_rs"]
    require(ids == [2, 4, 6, 8, 10, 11] and len(verdict["measurements"]) == 6, "DH indices")
    phi = (1 + math.sqrt(5)) / 2
    steps = []
    for i, record in zip(ids, verdict["measurements"]):
        z = ORDER[i][0]
        step = math.floor(math.log1p(z) / math.log(phi))
        require((record["z"], record["DH_over_rs_observed"], record["step_k"]) ==
                (z, data.y[i], step), "passport and radial rows disagree")
        steps.append(step)
    h = np.power(phi, steps)
    y, c = data.y[ids], data.cov[np.ix_(ids, ids)]
    p = np.linalg.solve(c, h)
    scale = float((p @ y) / (p @ h))
    residual = y - scale * h
    chi = float(residual @ np.linalg.solve(c, residual))
    close(chi, verdict["chi2"], "step-H")
    close(scale, verdict["best_fit_C"], "step-H scale")
    return dict(decision=verdict["decision"], chi2=chi, dof=5)


def compare_audit(runs):
    summary = json.loads(pinned(SUMMARY))
    audit = json.loads(pinned(ARCHIVED))
    require(summary["parameters"]["omega_m"] == OMEGA, "fixed background mismatch")
    for model, key, old in (("flat", "flat_lcdm", "flat"), ("windows", "sde_conditional", "two_windows")):
        close(runs["fixed"][model]["training_score"], summary["scores"][key]["chi2"], key, 1e-9)
        for mode in ("fixed", "free"):
            ref = audit[old + "_" + mode]
            case = runs[mode][model]
            close(case["training_score"], ref["shape_score"], "archived fit")
            close(case["total"], ref["group_test_total"], "archived total", 2e-6)
            for z, fit in case["folds"].items():
                close(fit["training_score"], ref["group_train_scores"][z], (mode, z, "training"))
                close(fit["omega_m"], ref["group_train_matter"][z], (mode, z, "omega"))
                close(fit["held_score"], ref["group_test_scores"][z], (mode, z, "held"), 2e-6)


def report(data, order=96):
    radial = check_radial_passport(data)
    runs = compute(data, order)
    compare_audit(runs)
    deviation = compare_reference(runs, pinned(HERE / "reference.csv"))
    influence = {}
    for mode in ("fixed", "free"):
        all_rows, reduced = runs[mode], runs[mode + "_omit"]
        term = all_rows["by_block"]["0.706"]
        # Dropping one summand leaves its response in the other training sets.
        influence[mode] = dict(held_0706=term, fraction_of_net_delta=term / all_rows["delta_held"],
                               subtract_only=all_rows["delta_held"] - term,
                               refitted=reduced["delta_held"])
    return dict(scope="retrospective_only", quadrature_order=order, step_H=radial,
                max_reference_difference=deviation, runs=runs, influence=influence,
                range_checks=verify_ranges(data, runs, order),
                deletion_checks={m: deletions(data, m == "free", order) for m in ("fixed", "free")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="folder with both unmodified GCcomb text files")
    parser.add_argument("--json", action="store_true", help="all fits, predictions and held residuals")
    args = parser.parse_args()
    try:
        result = report(load(args.data))
    except (OSError, ValueError, ArithmeticError, np.linalg.LinAlgError) as exc:
        parser.exit(1, f"DESI validation failed: {exc}\n")
    if args.json:
        print(json.dumps(result, allow_nan=False, indent=2))
        return
    print("Retrospective DESI DR2 shape comparison. Differences = windows minus flat.")
    print("run         train_diff      held_diff       wins   held_flat   held_windows")
    for name, values in result["runs"].items():
        print(f"{name:11} {values['delta_training']:13.8f} {values['delta_held']:14.8f}"
              f"       {values['wins']}/{len(values['by_block'])} {values['flat']['total']:12.8f}"
              f" {values['windows']['total']:14.8f}")
    for mode, values in result["influence"].items():
        print(f"{mode}: z=0.706 contributes {values['held_0706']:.8f}"
              f" ({values['fraction_of_net_delta']:.2%}). Subtraction only {values['subtract_only']:.8f}."
              f" Refit {values['refitted']:.8f}.")
    for mode, extra in result["deletion_checks"].items():
        print(f"{mode}: first reversal after {extra['minimum']} deletions", extra["reversals"])
    print("Numerical range check:", result["range_checks"])
    print("Separate six-row passport:", result["step_H"]["decision"])


if __name__ == "__main__":
    main()
