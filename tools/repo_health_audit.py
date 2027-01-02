#!/usr/bin/env python3
"""Fast, read-only architecture and refactoring hygiene audit for d0_15."""
from __future__ import annotations

import argparse
import json
import os
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D0_DIR = ROOT / "03_FORMALIZATION" / "D0"
SPINE_FILE = D0_DIR / "Spine.lean"


def count_lean_metrics(path: Path) -> tuple[int, int]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    lines = sum(1 for ln in text.splitlines() if ln.strip())
    theorems = len(re.findall(r"^\s*(?:private\s+)?(?:theorem|lemma)\b", text, flags=re.M))
    return lines, theorems


def parse_spine_imports() -> list[Path]:
    if not SPINE_FILE.is_file():
        return []
    mods = re.findall(r"^import\s+(D0\.[A-Za-z0-9_.]+)", SPINE_FILE.read_text(encoding="utf-8"), flags=re.M)
    paths = []
    for mod in mods:
        rel = Path(*mod.split(".")).with_suffix(".lean")
        p = ROOT / "03_FORMALIZATION" / rel
        if p.is_file():
            paths.append(p)
    return paths


def collect_report() -> dict:
    # 1. Spine stats
    spine_paths = parse_spine_imports()
    spine_lines = 0
    spine_theorems = 0
    for p in spine_paths:
        l, t = count_lean_metrics(p)
        spine_lines += l
        spine_theorems += t

    # 2. All Lean files: collisions, oversized (>1000 nonblank lines), 1-file subdirs
    by_basename: dict[str, list[str]] = defaultdict(list)
    oversized: list[tuple[int, int, str]] = []
    subdir_counts: dict[str, int] = defaultdict(int)
    total_lean = 0
    for p in sorted(D0_DIR.rglob("*.lean")):
        total_lean += 1
        rel = p.relative_to(ROOT).as_posix()
        by_basename[p.name].append(rel)
        parts = p.relative_to(D0_DIR).parts
        if len(parts) > 1:
            subdir_counts[parts[0]] += 1
        lines, thms = count_lean_metrics(p)
        if lines >= 1000 and p.name != "All.lean":
            oversized.append((lines, thms, rel))

    collisions = {k: v for k, v in sorted(by_basename.items()) if len(v) > 1}
    single_file_dirs = sorted(d for d, c in subdir_counts.items() if c == 1)
    oversized.sort(reverse=True)

    # 3. Flat directory counts
    flat_counts = {
        "04_CERTIFICATES_root_py": sum(1 for p in (ROOT / "04_CERTIFICATES").iterdir() if p.is_file() and p.suffix == ".py"),
        "02_REGISTRY_research_direct": sum(1 for p in (ROOT / "02_REGISTRY" / "research").iterdir() if p.is_file()),
        "02_REGISTRY_research_sources_total": sum(len(fns) for _, _, fns in os.walk(ROOT / "02_REGISTRY" / "research" / "sources")),
        "tools_root_py": sum(1 for p in (ROOT / "tools").iterdir() if p.is_file() and p.suffix == ".py"),
    }

    # 4. External data cache check
    cache_dir = ROOT / "05_EXPERIMENTS" / "_EXTERNAL_DATA_CACHE"
    cache_bytes = 0
    if cache_dir.is_dir():
        for dp, _, fns in os.walk(cache_dir):
            for f in fns:
                try:
                    cache_bytes += os.path.getsize(os.path.join(dp, f))
                except OSError:
                    pass
    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8", errors="ignore")
    cache_gitignored = "_EXTERNAL_DATA_CACHE" in gitignore

    return {
        "spine": {
            "modules": len(spine_paths),
            "nonblank_lines": spine_lines,
            "theorems_lemmas": spine_theorems,
        },
        "lean_corpus": {
            "total_files": total_lean,
            "subdirs": len(subdir_counts),
            "single_file_subdirs": single_file_dirs,
            "same_basename_collisions": collisions,
            "oversized_ge_1000_lines": [
                {"file": f, "nonblank_lines": l, "theorems_lemmas": t}
                for l, t, f in oversized
            ],
        },
        "flat_directories": flat_counts,
        "external_data_cache": {
            "local_mb": round(cache_bytes / 1e6, 2),
            "gitignored": cache_gitignored,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="output JSON")
    args = parser.parse_args()

    rep = collect_report()
    if args.json:
        print(json.dumps(rep, indent=2))
        return 0

    s = rep["spine"]
    lc = rep["lean_corpus"]
    fd = rep["flat_directories"]
    ec = rep["external_data_cache"]
    print("=== D0 Repository Architecture & Hygiene Audit ===")
    print(f"Tier-1 Spine (D0.Spine): {s['modules']} modules | {s['nonblank_lines']} code lines | {s['theorems_lemmas']} theorems/lemmas")
    print(f"Full Lean Corpus (D0/*): {lc['total_files']} files across {lc['subdirs']} subdirs ({len(lc['single_file_subdirs'])} single-file dirs)")
    print(f"Same-basename collisions ({len(lc['same_basename_collisions'])}):")
    for name, paths in lc["same_basename_collisions"].items():
        print(f"  - {name}: {', '.join(paths)}")
    print(f"Oversized Lean modules (>=1000 nonblank lines, {len(lc['oversized_ge_1000_lines'])}):")
    for item in lc["oversized_ge_1000_lines"][:10]:
        print(f"  - {item['nonblank_lines']:4d} lines ({item['theorems_lemmas']:3d} thms) | {item['file']}")
    print("Flat-directory density:")
    for k, v in fd.items():
        print(f"  - {k}: {v}")
    print(f"External data cache: {ec['local_mb']} MB local (gitignored={ec['gitignored']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
