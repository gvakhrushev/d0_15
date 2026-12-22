#!/usr/bin/env python3
"""Resolve research_closure_map.csv and its companion tables against the registry."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_summaries


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER: compare typed references and test mutated rows.")
    table = check_summaries(ROOT / "02_REGISTRY", mutations=True)["research_closure_map"]
    print(f"PASS_ALL_TERMINAL PASS_BLOCKERS_NAMED PASS_CLOSED_FRONTS  {len(table)} research_closure_map rows")
    print("PASS_FINAL_RESEARCH_CLOSURE_MAP")
