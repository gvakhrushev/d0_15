#!/usr/bin/env python3
"""Replay the CORE13 decision including correlated changes to the measured masses."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from passport import HERE, inputs, machine_controls, require, serialization, trials
from cells import Cells, bounds, multiplicities, real, sensitivity, switches
from circles import Atlas, joint, trial_bounds
from flint import ctx


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate witness key")
    return obj


def check_witness(witness, cases, answers, precise):
    require(witness["units"] == "MeV" and len(witness["cases"]) == 4
            and witness["radius_tolerance"] == witness["ratio_tolerance"] == "0.000000001",
            "witness units or tolerance")
    for j, row in enumerate(witness["cases"]):
        require({5: row["b"], 1: row["d"]} == cases[j]
                and row["pair"] == answers[j]["pair"] and row["passed"] is answers[j]["passed"],
                "witness input or decision")
        radii, u, v = precise[j]
        values = [*row["radii"], row["u"], row["v"]]
        require(len(values) == 5 and all(abs(real(x)-y) < real("1e-9")
                                          for x, y in zip(values, [*radii, u, v])), "witness numbers")


def verify():
    owner, grid, table = inputs()
    cases, answers = trials(owner, table)
    witness = json.loads((HERE/"witness.json").read_bytes(), object_pairs_hook=unique)
    with ctx.workprec(192):
        cells = Cells(grid, owner, table)
        atlas = Atlas(cells)
        precise = [trial_bounds(atlas, ch, result) for ch, result in zip(cases, answers)]
        check_witness(witness, cases, answers, precise)
        edges, cuts = switches(cells)
        return dict(changes_mev=cases, binary64=answers, transitions=machine_controls(owner),
                    serialized=serialization(owner, table, cells),
                    real_ratios=[[bounds(u, 12), bounds(v, 12)] for rs, u, v in precise],
                    switches=cuts, repeats=multiplicities(cells), joint=joint(atlas),
                    normalized=sensitivity(edges))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = verify()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        return
    print("CORE13    mass changes (MeV)    |n_b|,|n_d|    u          v       verdict")
    for change, result in zip(report['changes_mev'], report['binary64']):
        print(f"{str(change):42} {str(result['pair']):8} "
              f"{result['u']:.7f}  {result['v']:.7f}  {'accept' if result['passed'] else 'reject'}")

    print("All 12 one-mass intervals pass. Joint universal stability fails.")
    print("Exact-key infimum for the largest standardized shift", report["normalized"]["linf"])
    print("Critical correlations for the unit ellipsoid", report["normalized"]["unit_ellipsoid"])


if __name__ == "__main__":
    main()
