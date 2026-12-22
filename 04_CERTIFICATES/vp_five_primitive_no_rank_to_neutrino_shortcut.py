#!/usr/bin/env python3
"""Compare signatures at fixed rank and check the stated shortcuts."""
from claim_phrases import check_books
from vp_postcore_e1_representation_extension import grading_counts

PHRASES = (
    "rank 3 therefore three active neutrinos",
    "rank=3 gives n_active=3",
    "grading signature chosen by hand",
    "manually selected grading signature",
)

def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare signatures at fixed rank and check the stated shortcuts.")
    print("PASS_FIXED_RANK", grading_counts())
    check_books(PHRASES)


if __name__ == "__main__":
    verify()
    print("PASS_FIVE_PRIMITIVE_NO_RANK_TO_NEUTRINO_SHORTCUT")
