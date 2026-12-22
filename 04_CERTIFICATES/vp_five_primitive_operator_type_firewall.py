#!/usr/bin/env python3
"""Check operator definitions, explicit prohibitions and a small book phrase list."""
import csv
from pathlib import Path
from claim_phrases import affirmative_hits

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = ("l_archive spectrum is the quq spectrum", "quq spectrum equals the l_archive",
             "common sector from matching traces")
EXCLUDED = {
    "L_archive": {"QUQ", "S_DE"}, "QUQ": {"L_archive", "S_DE"},
    "Feshbach": {"QUQ spectrum", "L_archive"}, "S_DE": {"L_archive", "QUQ"},
}


def valid(rows):
    return (len(rows) == len(EXCLUDED) and all(r["definition"].strip() for r in rows)
            and {r["operator"]: set(map(str.strip, r["may_NOT_be_substituted_for"].split(",")))
                 for r in rows} == EXCLUDED)


def verify():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Keep the four operator definitions distinct.")
    with (ROOT/"04_CERTIFICATES/data/raw_self_reading_operator_types.csv").open(
            encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not valid(rows):
        raise ValueError("changed or missing operator restriction")
    books = list((ROOT / "01_BOOKS").rglob("*.md"))
    if not books:
        raise ValueError("no books to scan")
    for book in books:
        hits = affirmative_hits(book.read_text(encoding="utf-8"), FORBIDDEN)
        if hits:
            raise ValueError(f"{book} operator confusion {hits}")
    print("PASS_FIREWALL  Checked the specified distinctions and phrases.")
    if valid([dict(rows[0], may_NOT_be_substituted_for="")] + rows[1:]):
        raise AssertionError("accepted a dropped restriction")
    for phrase in FORBIDDEN:
        if not affirmative_hits("No gaps. " + phrase, FORBIDDEN):
            raise AssertionError(f"missed {phrase}")
    print("FAIL_FIREWALL_BREACH_CAUGHT")


if __name__ == "__main__":
    verify()
    print("PASS_FIVE_PRIMITIVE_OPERATOR_TYPE_FIREWALL")
