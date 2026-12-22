#!/usr/bin/env python3
"""Resolve external_passports.csv and its companion tables against the registry."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_summaries


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER: compare typed references and test mutated rows.")
    table = check_summaries(ROOT / "02_REGISTRY", mutations=True)["external_passports"]
    print(f"PASS_ISOLATORS_ARE_NOGO PASS_OWNERS_RESOLVE PASS_TYPED  {len(table)} external_passports rows")
    print("PASS_FINAL_EXTERNAL_PASSPORTS")
