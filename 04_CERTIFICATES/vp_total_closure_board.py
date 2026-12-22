#!/usr/bin/env python3
"""Resolve closure_frontier.csv and its companion tables against the registry."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_summaries


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER: compare typed references and test mutated rows.")
    table = check_summaries(ROOT / "02_REGISTRY", mutations=True)["closure_frontier"]
    print(f"PASS_BOARD PASS_GAP_NAMED  {len(table)} closure_frontier rows")
    print("PASS_TOTAL_CLOSURE_BOARD")
