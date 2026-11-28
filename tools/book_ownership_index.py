#!/usr/bin/env python3
"""Generate a lossless book-field view without inventing primary ownership."""
from __future__ import annotations

import argparse
import csv
import io
import os
from pathlib import Path
import re

ROOT = Path(os.environ.get("D0_BOOK_REPO_ROOT", Path(__file__).resolve().parents[1]))
REGISTRY = ROOT / "02_REGISTRY/claims.csv"
OUTPUT = ROOT / "02_REGISTRY/book_ownership_index.csv"
FIELDS = ("claim_id", "source_book", "primary_book", "related_books", "classification")
BOOK_FIELD = re.compile(r"BOOK_(0[0-9])(?:/(0[0-9]))*")


def parse_book_field(raw: str) -> tuple[str, str, str]:
    """Return primary, related and classification; order is not ownership."""
    if not raw:
        return "", "", "EMPTY_UNRESOLVED"
    if not BOOK_FIELD.fullmatch(raw):
        return "", "", "INVALID_BOOK_SYNTAX" if raw.startswith("BOOK_") else "NONBOOK_UNCLASSIFIED"
    suffixes = raw[len("BOOK_"):].split("/")
    if len(set(suffixes)) != len(suffixes):
        return "", "", "DUPLICATE_BOOK_UNRESOLVED"
    books = ["BOOK_" + suffix for suffix in suffixes]
    if len(books) == 1:
        return books[0], "", "SINGLE_EXPLICIT_PRIMARY"
    return "", ";".join(books), "MULTIBOOK_UNRESOLVED_PRIMARY"


def render(registry: Path) -> tuple[str, dict[str, int]]:
    with registry.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not {"claim_id", "book"}.issubset(reader.fieldnames):
            raise ValueError("claim_id and book columns are required")
        claims = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in claims):
        raise ValueError("malformed claim CSV record")
    if any(not row["claim_id"] for row in claims) or len({row["claim_id"] for row in claims}) != len(claims):
        raise ValueError("claim IDs must be nonempty and unique")
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    counts: dict[str, int] = {}
    for claim in sorted(claims, key=lambda r: r["claim_id"]):
        primary, related, classification = parse_book_field(claim["book"])
        counts[classification] = counts.get(classification, 0) + 1
        writer.writerow({"claim_id": claim["claim_id"], "source_book": claim["book"],
                         "primary_book": primary, "related_books": related,
                         "classification": classification})
    return output.getvalue(), counts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the committed index")
    args = parser.parse_args()
    content, counts = render(REGISTRY)
    if args.check:
        if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
            print("FAIL book ownership index is missing or stale")
            return 1
    else:
        OUTPUT.write_text(content, encoding="utf-8", newline="")
    print("PASS book ownership index", " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
