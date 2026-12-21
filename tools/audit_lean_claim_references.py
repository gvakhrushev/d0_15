#!/usr/bin/env python3
"""Check short names within the Lean modules listed by each claim.

This fast lexical check rejects missing owners before a build. After building
D0.All, tools/CheckClaimReferences.lean checks unique namespace suffixes in
the compiled modules. Neither step establishes the meaning of a theorem.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DECLARATION = re.compile(
    r"\b(?:theorem|lemma|def|abbrev|structure|inductive|class|axiom|opaque)"
    r"\s+([^\W\d][\w'?!]*(?:\.[^\W\d][\w'?!]*)*)"
)
CHARACTER = re.compile(r"'(?:\\(?:u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)|[^'\\\n])'")


def erase_comments_and_strings(source: str) -> str:
    """Preserve code while masking Lean strings and nested or line comments."""
    result = []
    position = 0
    depth = 0
    in_string = False
    while position < len(source):
        current = source[position]
        pair = source[position:position + 2]
        if depth:
            if pair == "/-":
                depth += 1
                result.append("  ")
                position += 2
            elif pair == "-/":
                depth -= 1
                result.append("  ")
                position += 2
            else:
                result.append("\n" if current == "\n" else " ")
                position += 1
        elif in_string:
            if current == "\\" and position + 1 < len(source):
                result.append("  ")
                position += 2
            elif current == '"':
                in_string = False
                result.append(" ")
                position += 1
            else:
                result.append("\n" if current == "\n" else " ")
                position += 1
        elif pair == "/-":
            depth = 1
            result.append("  ")
            position += 2
        elif pair == "--":
            end = source.find("\n", position)
            if end == -1:
                result.append(" " * (len(source) - position))
                break
            result.append(" " * (end - position))
            position = end
        elif current == "'" and (
            position == 0
            or not (source[position - 1].isalnum() or source[position - 1] in "_'")
        ) and (character := CHARACTER.match(source, position)) is not None:
            length = character.end() - position
            result.append(" " * length)
            position = character.end()
        elif current == '"':
            in_string = True
            result.append(" ")
            position += 1
        else:
            result.append(current)
            position += 1
    if depth or in_string:
        raise ValueError("Unterminated comment or string in Lean source")
    return "".join(result)


def declarations(path: Path) -> dict[str, list[int]]:
    """Index declaration sites by short name. A name can occur in several namespaces."""
    source = erase_comments_and_strings(path.read_text(encoding="utf-8"))
    result: dict[str, list[int]] = {}
    for match in DECLARATION.finditer(source):
        key = match[1].rsplit(".", 1)[-1]
        result.setdefault(key, []).append(source.count("\n", 0, match.start()) + 1)
    return result


def module_path(root: Path, module: str) -> Path:
    return (root / "03_FORMALIZATION").joinpath(*module.split(".")).with_suffix(".lean")


def find_unresolved(root: Path) -> tuple[set[tuple[str, str]], int]:
    by_module = {}
    unresolved: set[tuple[str, str]] = set()
    checked = 0
    with (root / "02_REGISTRY" / "claims.csv").open(
        encoding="utf-8", newline=""
    ) as source:
        for row in csv.DictReader(source):
            modules = [m.strip() for m in row["lean_module"].split(";") if m.strip()]
            for module in modules:
                if module not in by_module:
                    by_module[module] = declarations(module_path(root, module))
            for entry in row["lean_theorem"].split(";"):
                name = entry.strip()
                if not name:
                    continue
                checked += 1
                if not any(name.rsplit(".", 1)[-1] in by_module[m] for m in modules):
                    unresolved.add((row["claim_id"], name))
    return unresolved, checked


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="kept for compatibility, now the default")
    parser.parse_args()
    unresolved, checked = find_unresolved(ROOT)
    for claim, name in sorted(unresolved):
        print(f"UNRESOLVED {claim} {name}")
    if unresolved:
        print(f"FAIL: {len(unresolved)} unresolved Lean references")
        return 1
    print(f"PASS: {checked} short names found in the listed Lean modules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
