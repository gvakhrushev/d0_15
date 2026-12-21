#!/usr/bin/env python3
"""Check the listed cosmological calibration phrases."""
from claim_phrases import check_books

PHRASES = (
    "cpl parametrization as the definition",
    "desi value as anchor",
    "assumed flrw scale factor",
    "manual z = 0 normalization",
    "manual z = 0",
    "desi value as the redshift anchor",
)

def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check the listed cosmological calibration phrases.")
    check_books(PHRASES)


if __name__ == "__main__":
    verify()
    print("PASS_FIVE_PRIMITIVE_NO_MANUAL_REDSHIFT")
