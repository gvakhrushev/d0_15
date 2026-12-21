#!/usr/bin/env python3
"""Scan for listed affirmative cosmology claims. Table size cannot license them."""
from pathlib import Path
from claim_phrases import affirmative_hits
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from frontier_links import check_topics

FORBIDDEN = [
    "DESI confirms D0", "Planck confirms D0", "CMB n_s fitted", "inflation derived from survey",
    "CPL defines core EOS", "H0 derived from topology alone", "all cosmology closed",
    "cosmology is complete", "n_s is fitted to Planck",
]


def main() -> int:
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Scan each book and require explicit open questions.")
    tables, _ = check_topics(ROOT / "02_REGISTRY")
    blockers = sum(r["status"] == "PROOF-TARGET" for r in tables["cosmology"])
    if not blockers:
        raise ValueError("Expected named open cosmology questions. Review scope.")
    print(f"PASS_FRONTIER_NONEMPTY  {blockers} open questions in cosmology_frontier.csv")
    books = sorted((ROOT / "01_BOOKS").rglob("*.md"))
    if not books:
        raise ValueError("No manuscripts found")
    for path in books:
        hits = affirmative_hits(path.read_text(encoding="utf-8"), FORBIDDEN)
        if hits:
            raise ValueError(f"{path} affirmative claims {hits}")
    print("PASS_NO_OVERCLAIM_WITH_BLOCKERS  No listed affirmative phrase found")
    for text, expected in [
        ("The survey shows DESI confirms D0 and all cosmology closed.", 2),
        ("No calibration left. **DESI**\nconfirms D0.", 1),
        ("We do not claim DESI confirms D0, but Planck confirms D0.", 1),
        ("We do not claim DESI confirms D0, and CMB n_s is not fitted to Planck.", 0),
    ]:
        if len(affirmative_hits(text, FORBIDDEN)) != expected:
            raise AssertionError(f"incorrect phrase classification for {text!r}")
    print("FAIL_AFFIRMATIVE_OVERCLAIM_CAUGHT")
    print("PASS_NEGATED_DISCLAIMER_ALLOWED")
    print("PASS_COSMOLOGY_FINAL_NO_OVERCLAIM")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
