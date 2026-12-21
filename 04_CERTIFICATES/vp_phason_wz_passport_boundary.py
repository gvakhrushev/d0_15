#!/usr/bin/env python3
"""Check selected book phrases about the role of survey data."""
from claim_phrases import check_books

FORBIDDEN = [
    "DESI confirms D0",
    "kernel proves w(z)",
    "w0 wa are core",
    "w0/wa are core",
    "redshift is the core variable",
    "CPL parameters define the phason",
]


if __name__ == "__main__":
    check_books(FORBIDDEN)
    print("PASS_PHASON_WZ_PASSPORT_BOUNDARY")
