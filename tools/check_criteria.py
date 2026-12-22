#!/usr/bin/env python3
"""Test a conjunction against independently labelled cases. No scientific acceptance."""
from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path
import sys


def audit(text: str) -> dict:
    """CSV columns: case,goal,criterion1,... . Only the named cases are compared."""
    reader = csv.reader(io.StringIO(text), strict=True)
    header = next(reader, [])
    if (header[:2] != ["case", "goal"] or len(header) < 3 or len(set(header)) != len(header)
            or any(not h or h != h.strip() for h in header)):
        raise ValueError("expected case,goal and distinct criterion names")
    names = header[2:]
    # For each case retain the set of criteria rejecting it.
    cases = {}
    for row in reader:
        if (len(row) != len(header) or not row[0].strip() or row[0] != row[0].strip()
                or row[0] in cases or set(row[1:]) - {"0", "1"}):
            raise ValueError(f"line {reader.line_num}: expected a unique case and one 0 or 1 per column")
        cases[row[0]] = (row[1] == "1", {k for k, bit in zip(names, row[2:]) if bit == "0"})
    if {goal for goal, _ in cases.values()} != {False, True}:
        raise ValueError("inconclusive: supply both a valid case and a negative control")

    rejected = {k: sorted(fail) for k, (goal, fail) in cases.items() if goal and fail}
    admitted = [k for k, (goal, fail) in cases.items() if not goal and not fail]
    report = {"scope": "supplied cases only", "cases": len(cases),
              "rejected_valid": rejected, "admitted_invalid": admitted}
    if rejected or admitted:
        return dict(report, ok=False)

    negatives = {k: fail for k, (goal, fail) in cases.items() if not goal}

    # A negative row with just one rejection witnesses the effect of dropping it.
    def witnesses():
        result = {}
        for case, fail in negatives.items():
            if len(fail) == 1:
                result.setdefault(next(iter(fail)), case)
        return result

    loss = witnesses()
    removable = [k for k in names if k not in loss]
    # A sole rejection stays essential. A duplicate can become essential after a deletion.
    for name in reversed(removable):
        if name not in loss:
            for fail in negatives.values():
                fail.discard(name)
            loss = witnesses()
    return dict(report, ok=not removable, removable_individually=removable,
                keep=[k for k in names if k in loss], loss_if_removed=loss)


def check_blocks(text: str, source: str) -> None:
    """Only an explicit d0-criteria block asserts an irredundant exact test."""
    if "```d0-criteria" not in text:
        return
    lines = iter(enumerate(text.splitlines(), 1))
    for start, line in lines:
        if line.strip() != "```d0-criteria":
            continue
        where = f"{source}:{start}"
        rows = []
        for _, row in lines:
            if row.strip() == "```":
                break
            rows.append(row)
        else:
            raise ValueError(f"{where}: unclosed d0-criteria block")
        try:
            report = audit("\n".join(rows))
        except (ValueError, csv.Error) as exc:
            raise ValueError(f"{where}: {exc}") from exc
        if not report["ok"]:
            raise ValueError(f"{where}: review criteria {json.dumps(report, ensure_ascii=False)}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, help="case,goal,C1,... with 0/1 data (default stdin)")
    args = parser.parse_args(argv)
    try:
        report = audit(args.csv.read_text(encoding="utf-8") if args.csv else sys.stdin.read())
    except (ValueError, csv.Error, OSError) as exc:
        print(exc, file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
