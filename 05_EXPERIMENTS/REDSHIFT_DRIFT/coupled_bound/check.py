#!/usr/bin/env python3
"""Offline replay of the direct and expansion-coupled redshift drift bounds."""

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import direct


def encode(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(type(value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include intermediate values and controls")
    args = parser.parse_args()
    report = dict(direct=direct.run())
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True, default=encode, allow_nan=False))
        return
    rd = report["direct"]
    jumps = rd["discrete"]
    joint = rd["registered"]["joint"]
    tests = rd["exploratory"]
    print("D0-RD-01   GBT=10 plus SB2 pixel, likelihood substituted only")
    print(f"minimum J/B = {jumps['minimum']:.6f} at {jumps['binding']}")
    print(f"CSV minus exposure span = {float(rd['timing']['csv_minus_table_seconds']):.6f} s")
    print(f"A = {joint['A']:.7f} +/- {joint['sigma']:.7f} m/s/year, "
          f"p(positive) = {joint['p_positive']:.9g}, p(exclude) = {joint['p_exclude']:.9g}")
    print(f"upper rho = {joint['upper_ticks_per_year']:.9g} ticks/year at 99.9%")
    print("Exploratory only, arbitrary GBT correlations, independent instruments")
    print(f"fixed worst p = {tests['fixed_worst_case']['p_exclude']:.9g}, "
          f"minimax p = {tests['exploratory_minimax']['SB2_pixel']['p_exclude']:.9g}")


if __name__ == "__main__":
    main()
