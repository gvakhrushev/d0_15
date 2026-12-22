#!/usr/bin/env python3
"""D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001. Check the stated scope of §04.8."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "D0-LEPTON-002": "CERT-CLOSED",
    "D0-BARE-GRAPH-DECIMAL-NOGO-001": "NO-GO",
    "D0-LEPTON-FINITE-GREEN-RESOLVENT-OWNER-001": "CERT-CLOSED",
    "D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001": "PROOF-TARGET",
    "D0-LEPTON-PUISEUX-DECIMAL-SECTION-001": "PROOF-TARGET",
    "D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001": "PROOF-TARGET",
}


def valid(rows):
    return (all(rows.get(key, {}).get("release_status") == status for key, status in EXPECTED.items())
            and "HYP" in rows["D0-LEPTON-002"]["notes"]
            and all(word in rows["D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001"]["notes"].lower()
                    for word in ("resolvent", "branch", "matching")))


def check_statuses():
    with (ROOT / "02_REGISTRY/claims.csv").open(encoding="utf-8", newline="") as stream:
        rows = {r["claim_id"]: r for r in csv.DictReader(stream)}
    if not valid(rows):
        raise ValueError("review the lepton transfer statement and its open inputs")
    for key in EXPECTED:
        if valid({**rows, key: dict(rows[key], release_status="CORE-FORMALIZED")}):
            raise AssertionError(f"missed change of scope for {key}")
    key = "D0-LEPTON-002"
    if valid({**rows, key: dict(rows[key], notes="")}):
        raise AssertionError("lost the qualification on the decimal data")
    return rows


if __name__ == "__main__":
    check_statuses()
    print("Finite resolvent available. Physical assignment, coefficients and matching remain open.")
    print("PASS_LEPTON_INDIRECT_COEFFICIENT_OWNER")
