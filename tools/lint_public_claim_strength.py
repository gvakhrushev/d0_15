#!/usr/bin/env python3
"""Deterministic public claim-strength lint.

Scans README.md, 01_BOOKS/, and 02_REGISTRY/frontier/ for phrase rules in
tools/claim_strength_rules.json. A qualified hit is allowed when a repair
expression matches the surrounding window, or when the allowlist names that
file, rule, and line. This is not a language-model judge.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES_PATH = Path(__file__).resolve().parent / "claim_strength_rules.json"
ALLOWLIST_PATH = Path(__file__).resolve().parent / "claim_strength_allowlist.json"


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected an object")
    return data


def compile_patterns(patterns: list[str], label: str) -> list[re.Pattern[str]]:
    compiled = []
    for pattern in patterns:
        try:
            compiled.append(re.compile(pattern))
        except re.error as exc:
            raise ValueError(f"{label}: invalid pattern {pattern!r}: {exc}") from exc
    return compiled


def load_rules(path: Path = RULES_PATH) -> dict:
    data = load_json(path)
    if data.get("schema") != "d0-claim-strength/1":
        raise ValueError(f"{path}: unsupported schema {data.get('schema')!r}")
    rules = data.get("rules")
    if not isinstance(rules, list) or not rules:
        raise ValueError(f"{path}: rules must be a non-empty list")
    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError(f"{path}: each rule must be an object")
        for key in ("id", "kind", "patterns", "message"):
            if key not in rule:
                raise ValueError(f"{path}: rule missing {key}")
        if rule["kind"] not in {"absent", "qualified", "forcing_route_independence"}:
            raise ValueError(f"{path}: rule {rule['id']} has unknown kind {rule['kind']}")
        if not isinstance(rule["patterns"], list) or not rule["patterns"]:
            raise ValueError(f"{path}: rule {rule['id']} needs patterns")
        compile_patterns(rule["patterns"], rule["id"])
        if rule["kind"] != "absent":
            if "repair" not in rule:
                raise ValueError(f"{path}: rule {rule['id']} needs repair")
            compile_patterns([rule["repair"]], rule["id"])
    return data


def load_allowlist(path: Path = ALLOWLIST_PATH) -> list[dict]:
    if path is None or not path.exists():
        return []
    data = load_json(path)
    if data.get("schema") != "d0-claim-strength-allowlist/1":
        raise ValueError(f"{path}: unsupported schema {data.get('schema')!r}")
    entries = data.get("entries", [])
    if not isinstance(entries, list):
        raise ValueError(f"{path}: entries must be a list")
    return entries


def surface_files(root: Path, spec: dict) -> list[Path]:
    found: list[Path] = []
    suffixes = tuple(spec.get("suffixes") or [".md"])
    for surface in spec.get("surfaces") or []:
        path = root / surface
        if path.is_file() and path.suffix in suffixes:
            found.append(path)
        elif path.is_dir():
            found.extend(sorted(p for p in path.rglob("*") if p.is_file() and p.suffix in suffixes))
    return found


def routes_block_independence(root: Path, spec: dict) -> bool:
    routes_rel = spec.get("routes_file") or "02_REGISTRY/forcing_routes.json"
    path = root / routes_rel
    if not path.is_file():
        return False
    payload = load_json(path)
    records = payload.get("verified") or payload.get("routes") or []
    if isinstance(payload, list):
        records = payload
    for record in records:
        if not isinstance(record, dict):
            continue
        flag = record["independent_now"] if "independent_now" in record else record.get("independent")
        if flag is False:
            return True
    return False


def allowlisted(rel: str, rule_id: str, line_no: int, line: str, entries: list[dict]) -> bool:
    for entry in entries:
        if entry.get("rule_id") not in {rule_id, "*"}:
            continue
        if entry.get("path") not in {rel, "*"}:
            continue
        if "line" in entry and int(entry["line"]) != line_no:
            continue
        snippet = entry.get("contains")
        if snippet is not None and snippet not in line:
            continue
        return True
    return False


def window_text(lines: list[str], index: int, radius: int) -> str:
    start = max(0, index - radius)
    stop = min(len(lines), index + radius + 1)
    return "\n".join(lines[start:stop])


def scan_lines(
    rel: str,
    lines: list[str],
    spec: dict,
    allowlist: list[dict],
    independence_blocked: bool,
) -> list[str]:
    findings: list[str] = []
    default_window = int(spec.get("default_window_lines") or 8)
    for rule in spec["rules"]:
        if rule["kind"] == "forcing_route_independence" and not independence_blocked:
            continue
        patterns = compile_patterns(rule["patterns"], rule["id"])
        repair = None
        if rule["kind"] != "absent":
            repair = compile_patterns([rule["repair"]], rule["id"])[0]
        radius = int(rule.get("window_lines") or default_window)
        for index, line in enumerate(lines):
            line_no = index + 1
            if not any(pattern.search(line) for pattern in patterns):
                continue
            if allowlisted(rel, rule["id"], line_no, line, allowlist):
                continue
            if repair is not None and repair.search(window_text(lines, index, radius)):
                continue
            findings.append(f"{rel}:{line_no}: {rule['id']}: {rule['message']}")
    return findings


def scan_file(path: Path, root: Path, spec: dict, allowlist: list[dict], independence_blocked: bool) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    rel = path.relative_to(root).as_posix()
    return scan_lines(rel, text.splitlines(), spec, allowlist, independence_blocked)


def scan_tree(
    root: Path = ROOT,
    spec: dict | None = None,
    allowlist: list[dict] | None = None,
    extra_files: list[Path] | None = None,
) -> list[str]:
    spec = spec if spec is not None else load_rules()
    allowlist = allowlist if allowlist is not None else load_allowlist()
    blocked = routes_block_independence(root, spec)
    findings: list[str] = []
    files = surface_files(root, spec)
    if extra_files:
        files.extend(extra_files)
    for path in files:
        findings.extend(scan_file(path, root, spec, allowlist, blocked))
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint public prose for known claim-strength overstatements.")
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--rules", type=Path, default=RULES_PATH)
    parser.add_argument("--allowlist", type=Path, default=ALLOWLIST_PATH)
    args = parser.parse_args(argv)
    try:
        spec = load_rules(args.rules)
        allowlist = load_allowlist(args.allowlist)
        findings = scan_tree(args.root.resolve(), spec, allowlist)
    except ValueError as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 2
    if findings:
        for finding in findings:
            print(f"ERROR {finding}")
        print(f"FAIL claim_strength findings={len(findings)}")
        return 1
    print("PASS claim_strength findings=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
