#!/usr/bin/env python3
"""Replay the CORE13 decision including correlated changes to the measured masses."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from passport import inputs, machine_controls, trials


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    owner, grid, table = inputs()
    cases, answers = trials(owner, table)
    report = dict(changes_mev=cases, binary64=answers, transitions=machine_controls(owner, table))
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        return
    print("CORE13    mass changes (MeV)    |n_b|,|n_d|    u          v       verdict")
    for change, result in zip(cases, answers):
        print(f"{str(change):42} {str(result['pair']):8} "
              f"{result['u']:.7f}  {result['v']:.7f}  {'accept' if result['passed'] else 'reject'}")


if __name__ == "__main__":
    main()
