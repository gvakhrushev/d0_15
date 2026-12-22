#!/usr/bin/env python3
"""Scan for listed affirmative claims about scene refinement in the books."""
from pathlib import Path
from claim_phrases import affirmative_hits

FORBIDDEN = [
    "scene-native tower derives alpha",
    "scene-native tower predicts n_s",
    "scene-native tower predicts ns",
    "scene-native tower derives physical w_de",
    "scene-native tower derives higgs vev",
    "scene-native tower proves smooth manifold",
    "history refinement confirms d0 experimentally",
    "all vnext fronts are closed",
    "all vnext fronts closed",
]


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check listed phrases separately in each book.")
    books = list((Path(__file__).resolve().parents[1] / "01_BOOKS").rglob("*.md"))
    if not books:
        raise ValueError("No manuscripts found")
    for book in books:
        hits = affirmative_hits(book.read_text(encoding="utf-8"), FORBIDDEN)
        if hits:
            raise ValueError(f"{book} contains an affirmative claim {hits}")
    print("PASS_NO_OVERCLAIM")
    for phrase in FORBIDDEN:
        if not affirmative_hits("No gap. The " + phrase, FORBIDDEN):
            raise AssertionError(f"missed affirmative {phrase}")
        if affirmative_hits("We do not claim the " + phrase, FORBIDDEN):
            raise AssertionError(f"negated disclaimer rejected {phrase}")
    print("FAIL_OVERCLAIM_CAUGHT")
    print("PASS_NEGATED_DISCLAIMER_ALLOWED")
    print("PASS_VNEXT2_NO_FALSE_PHYSICAL_PROMOTION")


if __name__ == "__main__":
    main()
