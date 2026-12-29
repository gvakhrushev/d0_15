"""Exact coverage of the pinned PDG search. No empirical score or file is updated."""
from __future__ import annotations

import argparse
from hashlib import sha256
import importlib.util
from itertools import product
import json
import math
from pathlib import Path
from statistics import median
import sys

from exact_grid import (EXPONENTS, KAPPAS, PHI, Point, Ratio, envelope, grids,
                        minimum_deletions, require)
from runtime import certify_stored, machine_probe

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OWNER = ROOT / "04_CERTIFICATES/vp_pdg_strict_passport.py"
MANIFEST = HERE.parent / "pdg_dataset_manifest.json"
PROTOCOL = HERE.parent / "pdg_strict_protocol.json"
COVER = ROOT / "02_REGISTRY/audit_2026_12_29/inputs/PDGCover.lean"
PINS = {
    OWNER: "3c297742e09cbb2d7a8f67a87f9f1a200b477844570f4b0dceab8617568fada3",
    MANIFEST: "1cbba36dcee8826101090b7a544c6cf8cb8a7313784adf8d3e53b49fdb597aba",
    PROTOCOL: "154b917196593827d5c7a00d89c6946cbd37a33bb816a7761e44af9bbc4ca903",
    COVER: "299eeeb7e4dc28903e1eb1be33b51507b2b3e29f9b1e2f56aaf01ec8e48e2e4d",
}
FUNDAMENTAL = (1, 2, 3, 4, 5, 6, 11, 13, 15, 23, 24, 25)


def pinned(path, digest):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, f"SHA-256 mismatch: {path.name}")
    return data


def source():
    for path, key in PINS.items():
        pinned(path, key)
    spec = importlib.util.spec_from_file_location("frozen_pdg", OWNER)
    owner = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = owner
    spec.loader.exec_module(owner)
    require(tuple(owner.FIB_C) == KAPPAS, "Fibonacci list does not match the proof")
    require([tuple(row[:3]) for row in owner.BASIS] == list(product(EXPONENTS, EXPONENTS, KAPPAS)),
            "actual exponent search differs from proof")
    return owner


def exact():
    box, grid = grids()
    narrow, sub = envelope(box)
    worst, full = envelope(grid)
    require(narrow.compare(Ratio(PHI*PHI*PHI, Point(4))) == 0, "box radius")
    require(worst.compare(Ratio(Point(8), PHI*PHI*3)) == 0, "full radius")
    require((sub["boundaries"], sub["worst_ties"], sub["upper_chosen"]) == (242, 186, 0),
            "box tie cases")
    require((full["distinct"], full["boundaries"], full["worst_ties"], full["upper_chosen"])
            == (9900, 5058, 27, 27), "full tie cases")
    witnesses = {}
    for percent, mass in ((3, 155855), (5, 149440)):
        result = minimum_deletions(grid, percent, mass)
        deleted = result.pop("removed")
        result["removed_codes"] = [key for point in deleted for key in grid[point]]
        witnesses[str(percent)] = result
    return dict(box=sub, full=full, first_failures=witnesses), grid, worst


def empirical(owner):
    manifest = json.loads(MANIFEST.read_text(encoding="utf8"))
    hold = json.loads(PROTOCOL.read_text(encoding="utf8"))["holdout"]
    path = ROOT / manifest["expected_data_path"]
    table = pinned(path, manifest["sha256"]).decode("utf8")
    # Fixed-width second reading, in the units of the data-file header.
    raw = {}
    for line in table.splitlines():
        if not line.strip() or line.startswith("*") or not line[33:51].strip():
            continue
        value = float(line[33:51])*1000
        if value > 0:
            for pid in line[:32].split():
                raw.setdefault(abs(int(pid)), value)
    masses = {}
    for row in owner.parse_mcd(path):
        masses.setdefault(abs(row.pdgid), row.mass_mev)
    require(masses == raw, "parser and fixed-width input disagree")
    test = {i for i in masses if owner.is_holdout(i, hold["seed"], hold["fraction"])}
    require((len(masses), len(test), test.intersection(FUNDAMENTAL)) == (317, 55, {3}),
            "holdout changed")
    errors = {}
    for pid in FUNDAMENTAL:
        m = masses[pid]
        require(0.5 <= m <= 200000, "real input outside coverage")
        fit = owner.fit_lattice(math.log10(m))
        errors[pid] = abs(10**fit.log10_pred - m)/m
    score = median(errors.values())
    require(max(errors.values()) < 0.01 and abs(score-0.0009030952014808678) < 1e-12,
            "unexpected empirical result")
    return dict(unique=len(masses), test=len(test), test_used=sorted(test.intersection(FUNDAMENTAL)),
                median_relative_error=score, errors=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boundaries", action="store_true",
                        help="run the original full float scan at each rounded real boundary")
    args = parser.parse_args()
    owner = source()
    result, grid, worst = exact()
    certify_stored(owner, grid, worst)
    result["stored_checked"] = len(owner.BASIS)
    if args.boundaries:
        result["float_probe"] = machine_probe(owner, grid)
    result["empirical"] = empirical(owner)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
