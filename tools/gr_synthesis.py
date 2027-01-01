#!/usr/bin/env python3
"""Fast reading view of existing GR composition data; never an acceptance gate.

Navigation reads two local JSON files. It neither resolves Git refs nor opens
evidence, runs certificates, queries GitHub, or changes execution readiness.
Optional synthesis links and display aliases live in the existing assembly.
"""
from __future__ import annotations

import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import quote

DIRECTORY = "02_REGISTRY/gr_assembly"
REPOSITORY = "https://github.com/gvakhrushev/d0_15"


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def text(value: object, name: str) -> str:
    require(isinstance(value, str) and bool(value.strip()), f"{name}: expected text")
    return value


def rows(value: object, name: str) -> dict:
    require(isinstance(value, list), f"{name}: expected an array")
    result = {}
    for item in value:
        require(isinstance(item, dict), f"{name}: expected objects")
        key = text(item.get("id"), name)
        require(key not in result, f"{name}: duplicate {key}")
        result[key] = item
    return result


def strings(value: object, name: str) -> list[str]:
    require(isinstance(value, list) and all(isinstance(x, str) and x for x in value),
            f"{name}: expected strings")
    require(len(set(value)) == len(value), f"{name}: duplicate links")
    return value


def repository_path(value: object) -> bool:
    if not isinstance(value, str) or not value or "\x00" in value or "\\" in value:
        return False
    pure = PurePosixPath(value)
    return not pure.is_absolute() and ".." not in pure.parts and pure.as_posix() == value


def safe_source(value: object) -> dict:
    """Return a linkable evidence pointer without trusting registry path text."""
    if not isinstance(value, dict):
        return {}
    ref, path = value.get("ref"), value.get("path")
    if not isinstance(ref, str) or re.fullmatch(r"[0-9a-f]{40}", ref) is None:
        return {}
    if not repository_path(path):
        return {}
    return value


def result_view(result: dict) -> dict:
    evidence = next((safe_source(item) for item in result.get("evidence", [])
                     if safe_source(item)), {})
    return {key: result[key] for key in (
        "id", "statement", "outcome", "scope_level", "proof_kind", "interface",
        "interface_id", "carrier", "hypotheses"
    ) if key in result} | {"source": evidence}


def result_groups(results: dict) -> dict[str, list[str]]:
    """Explicit display aliases only; never infer equivalence from shared files."""
    grouped = {}
    for name, result in results.items():
        current, seen = name, set()
        while "navigation_alias_of" in results[current]:
            require(current not in seen, "navigation alias cycle")
            seen.add(current)
            target = results[current]["navigation_alias_of"]
            require(isinstance(target, str) and target in results, "unknown navigation alias")
            require(results[target].get("outcome") == result.get("outcome"),
                    "navigation aliases must preserve outcome")
            current = target
        grouped.setdefault(current, []).append(name)
    return grouped


def with_index_history(results: dict) -> dict:
    """Include earlier index entries for lookup only, retaining their own hypotheses."""
    indexed = dict(results)
    for name, result in results.items():
        for key, older in rows(result.get("index_history", []), "index history").items():
            require(key not in indexed and not key.startswith("legacy:"), f"duplicate index id {key}")
            require(older.get("navigation_alias_of") == name and "index_history" not in older,
                    f"{key}: the earlier entry must name its direct owner")
            indexed[key] = older
    return indexed


def validate_navigation(contract: dict, intake: dict) -> dict:
    """Return a reading index, without adding historical entries to the active graph."""
    results = with_index_history(rows(intake.get("results"), "results"))
    result_groups(results)
    for result_id, result in results.items():
        evidence = result.get("evidence", [])
        require(isinstance(evidence, list), f"{result_id}: expected evidence array")
        for source in evidence:
            require(isinstance(source, dict), f"{result_id}: expected evidence object")
            if "ref" in source or "path" in source:
                require(safe_source(source) == source,
                        f"{result_id}: unsafe or malformed evidence pointer")
    obligations = rows(contract.get("obligations"), "obligations")
    for name, piece in rows(contract.get("synthesis", []), "synthesis").items():
        for key in ("title", "contribution", "next_question"):
            text(piece.get(key), f"{name}.{key}")
        consumers = strings(piece.get("consumers"), name)
        require(bool(consumers) and all(x in obligations for x in consumers),
                f"{name}: unknown synthesis consumer")
        refs = strings(piece.get("results", []), name)
        require(all(x in results for x in refs), f"{name}: unknown synthesis result")
        strings(piece.get("tags", []), name)
        readings = piece.get("readings", [])
        require(isinstance(readings, list), f"{name}: expected readings")
        for reading in readings:
            require(isinstance(reading, dict), f"{name}: expected reading object")
            text(reading.get("label"), name)
            ref = reading.get("ref")
            require(isinstance(ref, str) and re.fullmatch(r"[0-9a-f]{40}", ref) is not None,
                    f"{name}: reading needs a fixed full commit")
            path = text(reading.get("path"), name)
            require(repository_path(path), f"{name}: unsafe reading path")
    return results


def read(root: Path, query: str = "") -> dict:
    directory = root / DIRECTORY
    contract = json.loads((directory / "contract.json").read_text(encoding="utf-8"))
    intake = json.loads((directory / "applications.json").read_text(encoding="utf-8"))
    require(contract.get("schema") == "d0-gr-assembly/1", "unsupported assembly schema")
    require(intake.get("schema") == "d0-gr-applications/1", "unsupported applications schema")
    results = validate_navigation(contract, intake)
    groups = result_groups(results)
    canonical = {alias: name for name, aliases in groups.items() for alias in aliases}
    obligations = rows(contract["obligations"], "obligations")
    pieces = []
    words = query.casefold().split()
    exact_ids = {p["id"] for p in contract.get("synthesis", [])
                 if p["id"].casefold() == query.casefold().strip()}
    full_view = not words or bool(exact_ids)
    for piece in contract.get("synthesis", []):
        if exact_ids and piece["id"] not in exact_ids:
            continue
        ids = list(dict.fromkeys(canonical[x] for x in piece.get("results", [])))
        hay = json.dumps(piece, ensure_ascii=False).casefold() + " " + " ".join(
            json.dumps(results[alias], ensure_ascii=False).casefold()
            for name in ids for alias in groups[name])
        if not exact_ids and not all(word in hay for word in words):
            continue
        matching_ids = [name for name in ids if all(
            word in " ".join(json.dumps(results[alias], ensure_ascii=False).casefold()
                             for alias in groups[name])
            for word in words)] if words and not exact_ids else ids
        readings = piece.get("readings", [])
        matched_readings = [reading for reading in readings if all(
            word in json.dumps(reading, ensure_ascii=False).casefold() for word in words
        )] if words and not exact_ids else readings
        uses = []
        for name in matching_ids:
            result = results[name]
            aliases = [x for x in groups[name] if x != name]
            uses.append({**result_view(result), "also_indexed_as": aliases,
                         "alias_records": [result_view(results[x]) for x in aliases]})
        piece_view = dict(piece) if full_view else {
            key: value for key, value in piece.items()
            if key not in {"contribution", "next_question"}
        }
        pieces.append({**piece_view, "results": matching_ids, "uses": uses, "readings": matched_readings,
                       "consumer_statements": {x: obligations[x]["statement"] for x in piece["consumers"]},
                       "execution_tasks": [tid for tid, binding in contract.get("task_bindings", {}).items()
                                           if set(piece["consumers"]) &
                                           (set(binding.get("obligations", [])) | {binding.get("consumer")})]})
    return {"pieces": pieces, "query": query, "view": "full" if full_view else "matches",
            "evidence_verified": False,
            "scientific_promotion": False, "live_verified": False,
            "authority": "Reading links propose composition; proof acceptance and live execution use the existing check/review/dispatch commands."}


def source_link(source: dict, label: str) -> str:
    if safe_source(source):
        return f"[{label}]({REPOSITORY}/blob/{source['ref']}/{quote(source['path'], safe='/-._~')})"
    return label


def render(data: dict) -> str:
    matches = data.get("view") == "matches"
    lines = ["# D0 -> GR: What Is Proved and Where Open Questions Remain", "",
             "<!-- Generated by gr_assembly.py render from existing assembly metadata. -->", "",
             "Use this view to locate each result, its hypotheses, and the next verification step. "
             "Check acceptance status with `python3 tools/gr_assembly.py why OBLIGATION`.", ""]
    if matches:
        lines += [f"## Search \"{data['query']}\"", "",
                  "Showing matching entries. Use a section ID for the full view.", ""]
    if not data["pieces"]:
        lines += ["No matches found. Try `search QUERY` or `puzzle` without a filter.", ""]
    for piece in data["pieces"]:
        lines += [f"## {piece['title']}", "", f"`{piece['id']}` -> " +
                  ", ".join(f"`{x}`" for x in piece["consumers"]), ""]
        if not matches:
            lines += [piece["contribution"], "", "**What to verify next**", "", piece["next_question"], ""]
        collapsed = not data["query"] and bool(piece["uses"] or piece["readings"])
        if collapsed:
            lines += ["<details><summary>Results, hypotheses, and source materials</summary>", ""]
        for result in piece["uses"]:
            for row in [result, *result.get("alias_records", [])]:
                link = source_link(row["source"], row["id"])
                details = [row.get("interface_id") or row.get("interface"), row.get("scope_level")]
                suffix = " · ".join(f"`{value}`" for value in details if value)
                prefix = "- " if row is result else "  - Prior record "
                lines.append(f"{prefix}{link} {suffix} — {row['statement']}")
        if piece["readings"]:
            lines += ["", "### References", ""]
            lines.extend("- " + source_link(item, item["label"]) for item in piece["readings"])
        if collapsed:
            lines += ["", "</details>"]
        if matches:
            if not piece["uses"] and not piece["readings"]:
                lines.append("Match found in the section description.")
            lines += ["", f"Open the full section via `python3 tools/gr_assembly.py puzzle {piece['id']}`."]
        elif piece["execution_tasks"]:
            lines += ["", "Linked tasks · " + ", ".join(f"`{x}`" for x in piece["execution_tasks"])]
        lines.append("")
    lines += ["## How to continue", "",
              "Inspect result hypotheses via `python3 tools/gr_assembly.py --json puzzle QUERY`.",
              "Before starting a task, run `python3 tools/task_dispatch.py TASK-ID`.",
              "Re-verify modified calculations during work; final verification is required for acceptance.", ""]
    return "\n".join(lines)
