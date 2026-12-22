#!/usr/bin/env python3
"""Check the extension tag and release boundary on every D0-X5 record."""
import csv
from pathlib import Path


def valid(r):
    return "extension_layer=D0-X5" in r["notes"] and r["release_status"] != "CORE-FORMALIZED"


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Extension rows retain their explicit tag and scope.")
    with (Path(__file__).resolve().parents[1] / "02_REGISTRY/claims.csv").open(
            encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["claim_id"].startswith("D0-X5")]
    if not rows or not all(map(valid, rows)):
        raise ValueError(f"invalid X5 scope {[r['claim_id'] for r in rows if not valid(r)]}")
    print("PASS_X5_DISCIPLINE", len(rows))
    if valid(dict(rows[0], notes="")) or valid(dict(rows[0], release_status="CORE-FORMALIZED")):
        raise AssertionError("accepted an untagged or promoted X5 record")
    print("FAIL_X5_UNTAGGED_OR_CORE_REJECTED")
    print("PASS_X5_EXTENSION_STATUS_DISCIPLINE")


if __name__ == "__main__":
    main()
