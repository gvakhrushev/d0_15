#!/usr/bin/env python3
"""Check the listed conflations of exponents and generations."""
from claim_phrases import check_books

PHRASES = (
    "puiseux exponent identifies the generation",
    "two exponents therefore only two lepton rows",
    "branch exponent is the generation label",
)

def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check the listed conflations of exponents and generations.")
    check_books(PHRASES)


if __name__ == "__main__":
    verify()
    print("PASS_X5_NO_BRANCH_TO_GENERATION_SHORTCUT")
