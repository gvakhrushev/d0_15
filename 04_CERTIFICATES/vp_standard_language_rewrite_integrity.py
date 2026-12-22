#!/usr/bin/env python3
"""Check a few literal tokens, all book references and select closure phrases."""
from pathlib import Path
import subprocess
import sys

from claim_phrases import check_books

ROOT = Path(__file__).resolve().parents[1]
PRESERVE_TOKENS = ["K(9,11,13)", "δ₀", "φ", "M1", "D0-"]
FORBIDDEN = [
    "D0 proves the Standard Model",
    "D0 solves the black-hole information paradox",
    "D0 derives 246 GeV",
    "D0 predicts Planck n_s",
    "D0 is a complete TOE",
    "all open joints closed",
]


def main():
    # Uses the same claim, alias and certificate checks as CI.
    subprocess.run([sys.executable, "-B", "tools/validate_repo.py"], cwd=ROOT, check=True)
    prose = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "01_BOOKS").glob("BOOK_*.md"))
    missing = [token for token in PRESERVE_TOKENS if token not in prose]
    if missing:
        raise ValueError(f"missing tokens {missing}")
    check_books(FORBIDDEN)
    print("PASS_STANDARD_LANGUAGE_REWRITE_INTEGRITY")


if __name__ == "__main__":
    main()
