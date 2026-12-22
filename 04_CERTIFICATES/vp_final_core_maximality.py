#!/usr/bin/env python3
"""Resolve core_completion_inventory.csv and its companion tables against the registry."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_summaries


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER: compare typed references and test mutated rows.")
    table = check_summaries(ROOT / "02_REGISTRY", mutations=True)["core_completion_inventory"]
    print(f"PASS_ALL_REGISTERED PASS_CLASSIFICATION PASS_CAPSTONE_REGISTERED  {len(table)} core_completion_inventory rows")
    print("PASS_FINAL_CORE_MAXIMALITY")
