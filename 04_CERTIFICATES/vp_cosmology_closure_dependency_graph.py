#!/usr/bin/env python3
"""Check the cosmology table and its links to the release registry."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_campaign

CAMPAIGN = [
    "D0-REHEATING-PHASON-INITIAL-DATA-OWNER-001", "D0-PHASON-INITIAL-COVARIANCE-OWNER-001",
    "D0-CMB-FIEDLER-FREEZEOUT-OWNER-001", "D0-DARK-RATIO-TRANSFER-OWNER-001",
    "D0-ARCHIVE-PHASON-METRIC-TRANSFER-OWNER-001", "D0-COSMOLOGY-INTERNAL-TRANSFER-COMPOSITION-001",
]

def main() -> int:
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check owners, statuses, dependencies and open questions.")
    check_campaign(ROOT / "02_REGISTRY", "cosmology", CAMPAIGN)
    print("PASS_COSMOLOGY_CLOSURE_DEPENDENCY_GRAPH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
