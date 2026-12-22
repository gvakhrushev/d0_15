#!/usr/bin/env python3
"""Check selected book phrases about the role of survey data."""
from claim_phrases import check_books

FORBIDDEN = [
    "DESI confirms D0",
    "D0 predicts DESI w(z)",
    "30-dimensional kernel proves w(z)",
    "phason w(z) is fit from H0",
    "w(z) inferred from Omega_m",
    "w0/wa chosen from DESI then called D0",
]


if __name__ == "__main__":
    check_books(FORBIDDEN)
    print("PASS_PHASON_WZ_NO_SURVEY_TUNING")
