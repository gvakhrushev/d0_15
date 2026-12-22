#!/usr/bin/env python3
"""Verify the recorded relations. Missing edges alone do not prove independence."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
EXTENSIONS = ("E1", "E2", "E3", "E4", "E5")
INPUTS = ("G", "H", "L", "P1", "P2")
TO_E5 = {("E2", "E5"), ("E3", "E5")}
COORDINATE = {("P1", "P2")}


def validate(table, labels, edges, token):
    if (len(table) != len(labels)+1 or any(len(r) != len(table) for r in table)
            or tuple(table[0][1:]) != labels or tuple(r[0] for r in table[1:]) != labels):
        raise ValueError("incorrect dependency matrix shape or labels")
    for i, src in enumerate(labels, 1):
        for j, dst in enumerate(labels, 1):
            expected = "self" if src == dst else token if (src, dst) in edges else "non-derivation"
            if table[i][j].strip().lower() != expected:
                raise ValueError(f"incorrect {src} -> {dst}")
    return len(edges)


def verify(name, labels=EXTENSIONS, edges=TO_E5, token="edge"):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as stream:
        table = list(csv.reader(stream, strict=True))
    count = validate(table, labels, edges, token)
    for src, dst in sorted(edges):
        i, j = labels.index(src)+1, labels.index(dst)+1
        for r, c, value in ((j,i,token), (i,j,"non-derivation"), (1,2,token)):
            altered = [row.copy() for row in table]
            altered[r][c] = value
            try:
                validate(altered, labels, edges, token)
            except ValueError:
                continue
            raise AssertionError(f"accepted an incorrect entry at {r}, {c}")
    print(f"PASS_TABLE  {name} has {count} recorded edges.")
    print("FAIL_SYMMETRIC_OR_IDENTIFIER_REJECTED")
    return count


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check all declared edges and their directions.")
    verify("post_core_extension_dependence")
    print("PASS_TWO_EDGES  E2 and E3 point to E5.")
    print("PASS_E4_ISOLATED  No entry to or from E4 in this table.")
    print("PASS_POSTCORE_EXTENSION_SEMANTIC_DEPENDENCE")


if __name__ == "__main__":
    main()
