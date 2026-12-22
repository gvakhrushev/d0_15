#!/usr/bin/env python3
"""Check the glossary entries and the links in the opening of every book."""
from pathlib import Path
import re
from claim_phrases import check_books

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "02_REGISTRY/VOCABULARY.md"
REQUIRED_MAPPINGS = ["archive", "forgetting", "archive pressure", "readout", "terminal", "tick",
                     "scene", "carrier", "passport", "bridge", "phason", "M1", "forcing"]

def entries(text):
    terms = set()
    for line in text.splitlines():
        if line.startswith("| ") and line.count("|") >= 3:
            terms.update(term.strip() for term in line.split("|")[1].replace("*", "").split(","))
    return terms


def main():
    glossary = GLOSSARY.read_text(encoding="utf-8")
    missing = set(REQUIRED_MAPPINGS) - entries(glossary)
    if missing:
        raise ValueError(f"missing glossary entries {sorted(missing)}")
    for term, warning in (("forcing", "Cohen forcing"), ("LEM", "Law of Excluded Middle")):
        if not any(term in entries(line) and warning in line for line in glossary.splitlines()):
            raise ValueError(f"missing distinction for {term}")
    for sample in ("archive pressure explains X", "passport confirms Z"):
        if sample not in glossary:
            raise ValueError(f"missing glossary example {sample}")
    if "not proof" not in glossary.lower() and "external validation only" not in glossary.lower():
        raise ValueError("missing external comparison boundary")
    books = sorted((ROOT / "01_BOOKS").glob("BOOK_*.md"))
    if len(books) != 10:
        raise ValueError(f"expected ten books, found {len(books)}")
    for book in books:
        text = book.read_text(encoding="utf-8")
        head = "\n".join(text.splitlines()[:60])
        if "Standard-language guide" not in head or "(../02_REGISTRY/VOCABULARY.md)" not in head:
            raise ValueError(f"missing opening guide or link in {book.name}")
        for ref in re.findall(r"02_REGISTRY/[A-Za-z0-9_./-]+", text):
            if not (ROOT / ref).exists():
                raise FileNotFoundError(f"{book.name} {ref}")
    check_books(["archive pressure explains X", "passport confirms Z", "M1 is a mystical axiom",
                 "forcing is Cohen forcing", "the bridge proves the theorem",
                 "a passport proves the theorem", "a passport establishes CORE"])
    print("PASS_ROSETTA_STANDARD_LANGUAGE_GUARD")


if __name__ == "__main__":
    main()
