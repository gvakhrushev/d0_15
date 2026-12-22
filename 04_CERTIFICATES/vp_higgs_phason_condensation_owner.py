#!/usr/bin/env python3
"""D0-HIGGS-PHASON-CONDENSATION-OWNER-001. Scope and wording of §04.16.7."""
from pathlib import Path
import csv

from claim_phrases import check_books


def main():
    path = Path(__file__).resolve().parents[1] / "02_REGISTRY/claims.csv"
    with path.open(encoding="utf-8", newline="") as source:
        status = {r["claim_id"]: r["release_status"] for r in csv.DictReader(source)}
    for key, scope in (
        ("D0-TORUS-CORE13-GEOMETRY-001", "CORE-FORMALIZED"),
        ("D0-HIGGS-SCALAR-PROJECTOR-CONSTRUCTIVE-001", "CORE-FORMALIZED"),
        ("D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001", "NO-GO"),
        ("D0-HIGGS-PHASON-CONDENSATION-OWNER-001", "PROOF-TARGET"),
    ):
        if status.get(key) != scope:
            raise ValueError(f"review the assumptions for {key}")
    check_books(["246 GeV is a CORE input", "246 GeV is a CORE output",
                 "the VEV is a core theorem value", "Higgs is a primitive CORE scalar",
                 "the SM table defines the D0 VEV"])
    print("The order parameter, evolution and calibration remain open.")
    print("PASS_HIGGS_PHASON_CONDENSATION_OWNER")


if __name__ == "__main__":
    main()
