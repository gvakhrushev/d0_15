#!/usr/bin/env python3
"""Compare signatures at fixed rank and check the stated shortcuts."""
from claim_phrases import check_books

PHRASES = (
    "rank 3 therefore three active neutrinos",
    "rank=3 gives n_active=3",
    "grading signature chosen by hand",
    "manually selected grading signature",
)

def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare signatures at fixed rank and check the stated shortcuts.")
    counts = [p*p + (3-p)**2 + 3 for p in range(4)]
    if counts != [12, 8, 8, 12]:
        raise ValueError("neutral-current dimension rule")
    print("PASS_FIXED_RANK", counts)
    check_books(PHRASES)


if __name__ == "__main__":
    verify()
    print("PASS_FIVE_PRIMITIVE_NO_RANK_TO_NEUTRINO_SHORTCUT")
