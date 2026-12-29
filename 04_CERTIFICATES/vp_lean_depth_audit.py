#!/usr/bin/env python3
"""Source inventory for the draft.

Research draft. File groups and syntactic counts aid navigation. They do not certify proof depth,
novelty, semantic independence or physical applicability.
"""

from __future__ import annotations

if not __debug__:
    raise SystemExit("The draft checks require assertions. Run without -O.")

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D0_DIR = ROOT / "03_FORMALIZATION" / "D0"
GR_FINISH = ROOT / "02_REGISTRY" / "gr_assembly" / "GRFinish.lean"
REPORT_PATH = ROOT / "02_REGISTRY" / "LEAN_DEPTH_CLASSIFICATION.md"

INTERFACES = {
    "02_REGISTRY/gr_assembly/GRFinish.lean",
    "03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean",
    "03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean",
    "03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean",
    "03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean",
    "03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean",
    "03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean",
}

EXTRA_SOURCES = {
    "03_FORMALIZATION/D0/Phi.lean",
    "03_FORMALIZATION/D0/Combinatorics/MultipartiteLorentzian.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracSquare.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracKernel.lean",
    "03_FORMALIZATION/D0/Geometry/ArchivePseudoinverseTwist.lean",
    "03_FORMALIZATION/D0/Probability/EntropyCouplingKernel.lean",
    "03_FORMALIZATION/D0/Probability/SubgaussianArchive.lean",
}

OBSERVATION_PREFIXES = (
    "03_FORMALIZATION/D0/Matter/",
    "03_FORMALIZATION/D0/Cosmology/",
)

TRACK17_NEW_MODULE = "03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean"


sys.path.insert(0, str(ROOT / "03_FORMALIZATION" / "tools"))
from check_no_sorry_in_core import strip_comments


def analyze_file(path: Path) -> dict:
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text(encoding="utf-8")
    nc = strip_comments(raw)
    code_lines = [ln for ln in nc.splitlines() if ln.strip()]
    theorems = len(re.findall(r"^\s*(?:private\s+)?(?:theorem|lemma)\b", nc, flags=re.M))
    defs = len(re.findall(r"^\s*(?:private\s+)?(?:noncomputable\s+)?(?:def|structure|inductive)\b", nc, flags=re.M))
    sorries = len(re.findall(r"\b(?:sorry|admit)\b", nc))
    axioms = len(re.findall(r"\baxiom\b", nc, flags=re.M))

    if rel in INTERFACES:
        tier = "INTERFACE_LIST"
    elif rel.startswith("03_FORMALIZATION/D0/GRClosure/") or rel.startswith("03_FORMALIZATION/D0/Condensed/") or rel in EXTRA_SOURCES:
        tier = "SELECTED_SOURCES"
    elif rel.startswith(OBSERVATION_PREFIXES):
        tier = "MATTER_AND_COSMOLOGY"
    elif len(code_lines) < 45:
        tier = "UNDER_45_LINES"
    else:
        tier = "OTHER_SOURCES"

    return {
        "rel": rel,
        "tier": tier,
        "code_lines": len(code_lines),
        "theorems": theorems,
        "defs": defs,
        "sorries": sorries,
        "axioms": axioms,
    }


def collect_all() -> list[dict]:
    files = sorted(p for p in D0_DIR.rglob("*.lean") if p.name != "All.lean")
    files.append(GR_FINISH)
    return [analyze_file(p) for p in files]


def render_report(rows: list[dict]) -> str:
    """Render observed source counts. Only the two draft-related directories are expanded."""
    groups = {
        "INTERFACE_LIST": "Files explicitly listed for checking hypotheses",
        "SELECTED_SOURCES": "GRClosure, Condensed and the extra named sources",
        "MATTER_AND_COSMOLOGY": "Remaining Matter and Cosmology paths",
        "UNDER_45_LINES": "Other sources under 45 nonblank code lines",
        "OTHER_SOURCES": "All remaining files",
    }
    out = [
        "# Lean source inventory for the Core Paper draft", "",
        "The [scanner](../04_CERTIFICATES/vp_lean_depth_audit.py) reads Lean sources under "
        "`03_FORMALIZATION/D0/` except `All.lean`, plus the separate family theorem in "
        "[GRFinish.lean](gr_assembly/GRFinish.lean). It strips comments and string literals.",
        "",
        "The groups below use file paths and a line threshold in the listed order. "
        "The declaration counts match a limited set of spellings. Use the declarations "
        "and their hypotheses for review. File length and group membership cannot "
        "establish proof quality or scientific acceptance.", "",
        "| Group | Files | Code lines | Theorem or lemma headers |",
        "|---|---:|---:|---:|",
    ]
    for group, desc in groups.items():
        items = [r for r in rows if r["tier"] == group]
        out.append(f"| {desc} | {len(items)} | {sum(r['code_lines'] for r in items)} "
                   f"| {sum(r['theorems'] for r in items)} |")
    out.extend(["", "## Sources to read alongside the draft", "",
                "| Module | Code lines | Theorem or lemma headers |",
                "|---|---:|---:|"])
    for r in rows:
        if r["rel"].startswith(("03_FORMALIZATION/D0/GRClosure/", "03_FORMALIZATION/D0/Condensed/")):
            out.append(f"| [{r['rel'].split('/')[-1]}](../{r['rel']}) "
                       f"| {r['code_lines']} | {r['theorems']} |")
    out.extend(["", "## Interfaces selected for review", ""])
    out.extend(f"- [{r['rel']}](../{r['rel']})" for r in rows if r["tier"] == "INTERFACE_LIST")
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    args = parser.parse_args()

    rows = collect_all()
    assert rows, "No Lean files found"

    # Check the selected set and require the actual files for the draft.
    for required in INTERFACES | EXTRA_SOURCES:
        assert any(r["rel"] == required for r in rows), f"Missing {required}"
    core_rows = [r for r in rows if r["tier"] == "SELECTED_SOURCES"]
    for r in core_rows:
        assert r["sorries"] == 0, f"sorry found in selected module {r['rel']}"
        assert r["axioms"] == 0, f"custom axiom found in selected module {r['rel']}"

    # Verify Track 17 M1RealizationBoundary is present and clean
    m1_rows = [r for r in rows if r["rel"] == TRACK17_NEW_MODULE]
    assert len(m1_rows) == 1, f"Missing {TRACK17_NEW_MODULE}"
    assert m1_rows[0]["theorems"] >= 5

    report = render_report(rows)
    if args.write_report:
        REPORT_PATH.write_text(report, encoding="utf-8")
    else:
        assert REPORT_PATH.is_file(), f"Missing {REPORT_PATH}; run with --write-report"
        assert REPORT_PATH.read_text(encoding="utf-8") == report, (
            f"{REPORT_PATH} is out of date; run with --write-report"
        )

    print(f"PASS source inventory, {len(rows)} files, {len(core_rows)} selected for token checks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
