#!/usr/bin/env python3
"""Index literal book references and refresh line links on hand-maintained aliases."""
from __future__ import annotations

import argparse
import csv
import io
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "02_REGISTRY" / "claims.csv"
OUTPUT = ROOT / "02_REGISTRY" / "book_claim_coverage.csv"
FIELDS = ("claim_id", "release_status", "lean_status", "declared_book", "lean_module", "book_mentions")


TOKEN = re.compile(r"(?<![A-Z0-9-])D0-[A-Z0-9-]+")
ALIASES = OUTPUT.with_name("aliases.csv")


def book_references(root: Path) -> dict[str, list[tuple[Path, int]]]:
    """Return the literal ID locations, whether current claims or historical labels."""
    locations: dict[str, list[tuple[Path, int]]] = {}
    for path in sorted((root / "01_BOOKS").glob("BOOK_*.md")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for label in dict.fromkeys(TOKEN.findall(line)):
                locations.setdefault(label, []).append((path, number))
    return locations


def alias_view(rows, claims, references):
    """Refresh only line locations. Alias meanings are maintained by hand."""
    seen = set()
    for row in rows:
        key = row["legacy_id"]
        target = row["canonical_claim_id"]
        if key in seen or key in claims or not key:
            raise ValueError(f"{key!r} is not a unique historical label")
        seen.add(key)
        if target and target not in claims:
            raise ValueError(f"{key} points to unknown claim {target}")
        if row["kind"] != ("CANONICAL_TARGET" if target else "LEGACY_BOOK_LABEL"):
            raise ValueError(f"{key} has inconsistent alias type and target")
        if key not in references:
            raise ValueError(f"{key} is no longer mentioned in the books")
        path, line = references[key][0]
        yield dict(row, first_reference=f"{path.name}:{line}")


def render(claims, references) -> tuple[str, int, int]:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    unmentioned = 0
    for claim in sorted(claims, key=lambda row: row["claim_id"]):
        mentions = dict.fromkeys(p.name[:7] for p, _ in references.get(claim["claim_id"], ()))
        unmentioned += not mentions
        writer.writerow({
            "claim_id": claim["claim_id"],
            "release_status": claim["release_status"],
            "lean_status": claim["lean_status"],
            "declared_book": claim["book"],
            "lean_module": claim["lean_module"],
            "book_mentions": ";".join(mentions),
        })
    return output.getvalue(), len(claims), unmentioned


def render_views(root: Path):
    references = book_references(root)
    with (root / REGISTRY.relative_to(ROOT)).open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    content, total, unmentioned = render(rows, references)
    claims = {row["claim_id"] for row in rows}
    with (root / ALIASES.relative_to(ROOT)).open(encoding="utf-8", newline="") as source:
        aliases = list(csv.DictReader(source))
        if not aliases:
            raise ValueError("empty label list")
    labels = io.StringIO(newline="")
    writer = csv.DictWriter(labels, fieldnames=aliases[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(alias_view(aliases, claims, references))
    return content, labels.getvalue(), total, unmentioned, len(aliases)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the committed index")
    args = parser.parse_args()
    try:
        content, labels, total, unmentioned, count = render_views(ROOT)
    except ValueError as error:
        print(f"FAIL {error}")
        return 1
    for path, expected in ((OUTPUT, content), (ALIASES, labels)):
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                print(f"FAIL {path.name} is stale, run tools/book_claim_coverage.py")
                return 1
        else:
            path.write_text(expected, encoding="utf-8")
    print(f"PASS claims={total} without_id_mention={unmentioned} labels={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
