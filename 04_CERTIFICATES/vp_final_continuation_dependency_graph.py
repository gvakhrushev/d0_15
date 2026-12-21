#!/usr/bin/env python3
"""Check the continuation table and its links to the release registry."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_campaign


def main() -> int:
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check owners, statuses, dependencies and open questions.")
    check_campaign(ROOT / "02_REGISTRY", "continuation")
    print("PASS_FINAL_CONTINUATION_DEPENDENCY_GRAPH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
