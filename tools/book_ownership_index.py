#!/usr/bin/env python3
"""Parse book labels and explicit reading sections for the joint book index."""
from __future__ import annotations

import csv
from pathlib import Path
import re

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


def load_claims(registry: Path) -> list[dict]:
    """Fail before writing any view of a malformed registry."""
    with registry.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if not reader.fieldnames or not {"claim_id", "book"}.issubset(reader.fieldnames):
            raise ValueError("claim_id and book columns are required")
        claims = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in claims):
        raise ValueError("malformed claim CSV record")
    if any(not row["claim_id"] for row in claims) or len({row["claim_id"] for row in claims}) != len(claims):
        raise ValueError("claim IDs must be nonempty and unique")
    return claims


def location(claim: dict, headings: dict) -> dict:
    """The chosen reading section is editorial. A list alone has no priority."""
    key = claim["claim_id"]
    section = claim.get("section", "")
    if section not in headings:
        raise ValueError(f"{key} has no matching book heading for {section!r}")
    target = "BOOK_" + section[1:3]
    primary, related, classification = parse_book_field(claim["book"])
    if classification == "MULTIBOOK_UNRESOLVED_PRIMARY" and target in related.split(";"):
        primary = target
        related = ";".join(b for b in related.split(";") if b != primary)
        classification = "SECTION_EXPLICIT_PRIMARY"
    if primary != target and classification != "NONBOOK_UNCLASSIFIED":
        raise ValueError(f"{key} links to {section} outside {claim['book']!r}")
    return dict(primary_book=primary, related_books=related, classification=classification,
                section=section, line=headings[section]["line"])


if __name__ == "__main__":
    # The old entry point now maintains the single coverage table.
    from book_claim_coverage import main
    raise SystemExit(main())
