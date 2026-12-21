#!/usr/bin/env python3
"""Check six bounded uses and reject unqualified closure language."""
import csv
from pathlib import Path

from claim_phrases import check_books

CLAIMS = Path(__file__).resolve().parents[1] / "02_REGISTRY/claims.csv"

UNCONDITIONAL = [
    "D0 is complete",
    "all mathematical gaps closed",
    "all mathematical gaps are closed",
    "Bekenstein-Hawking thermodynamics fully derived",
    "all fusion categories classified",
    "CKM fully derived",
    "SI speed of light derived",
    "Weierstrass/Haar time fully proved",
    "Theory of Everything",
    "Open-joints register is empty",
    "Fibonacci uniqueness closed",
    "Ising excluded",
]
# An object count does not select a fusion rule. The exclusion requires
# distinct branch labels with a two-label budget, even for a NO-GO row.
BOUNDED = {
    "heat-trace jump closed": "D0-REHEATING-HEAT-TRACE-JUMP-001",
    "Page turning point closed": "D0-PAGE-TURNING-POINT-RANK-THEOREM-001",
    "connectivity spectral gap closed": "D0-CONNECTIVITY-SPECTRAL-GAP-SPEED-001",
    "hypercharge flow lattice closed": "D0-HYPERCHARGE-FLOW-LATTICE-001",
}


def forbidden(status):
    return UNCONDITIONAL + [phrase for phrase, key in BOUNDED.items()
                            if status.get(key) not in {"CORE-FORMALIZED", "CERT-CLOSED"}]


def main():
    with CLAIMS.open(encoding="utf-8", newline="") as source:
        status = {r["claim_id"]: r["release_status"] for r in csv.DictReader(source)}
    check_books(forbidden(status))
    for phrase, key in BOUNDED.items():
        for invalid in ("NO-GO", "DEPRECATED", "PROOF-TARGET", "PASSPORT-CLOSED",
                        "BRIDGE-ASSUMPTIONS-EXPLICIT", None):
            if phrase not in forbidden({key: invalid}):
                raise AssertionError((key, invalid))
    if "PROOF-TARGET" not in status.values():
        raise ValueError("review the remaining targets before claiming closure")
    print("PASS_FIVE_MATH_STITCHES_NO_OVERCLAIM")


if __name__ == "__main__":
    main()
