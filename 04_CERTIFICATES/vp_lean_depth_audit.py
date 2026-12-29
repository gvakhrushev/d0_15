#!/usr/bin/env python3
"""
Track 17 Lean Depth Audit (`vp_lean_depth_audit.py`):
Programmatically classifies every Lean 4 module in `03_FORMALIZATION/D0/` and
`02_REGISTRY/gr_assembly/GRFinish.lean` into honest depth tiers so an external
referee is never misled by the raw aggregate count `670 LEAN_PROVED` in `claims.csv`.

Tiers:
  1. CORE_CONSTRUCTIVE_SPINE   — Non-trivial constructive Track 1–31 core modules
                                 (`D0/GRClosure/*`, `D0/Condensed/*`, plus key analytic
                                 core owners like `ArchiveProductSpectrumConvergence`,
                                 `EntropyCouplingKernel`, `Phi`, `MultipartiteLorentzian`).
  2. CONDITIONAL_INTERFACE_STUB — Conditional interface/implication wrappers whose main
                                 hypotheses are passed as structure fields (e.g. `GRFinish.lean`,
                                 `AdlerWeissBridge.lean`, `TomitaTakesakiBridge.lean`,
                                 `MacroEinsteinInterface.lean`, `FiniteSpin2Dynamics.lean`,
                                 `CriticalCollapseDSS.lean`, `ArchiveWeylDimensionVacuityNoGo.lean`).
  3. FROZEN_EMPIRICAL_WRAPPER  — Modules in `D0/Matter/*` or `D0/Cosmology/*` (frozen empirical
                                 layer: Book 04 / 08 / 09; e.g. `PMNSSeamTopology.lean`,
                                 `Book04ConcreteSelectors.lean`).
  4. ELEMENTARY_OR_TINY_CHECK  — Very short (< 45 non-comment code lines) algebraic/inequality
                                 checks outside the constructive spine.
  5. FINITE_ALGEBRAIC_SUPPORT  — Standard finite combinatorial, algebraic, representation,
                                 geometry, or probability lemmas supporting Books 00–07.

Usage:
  python3 -B -W error 04_CERTIFICATES/vp_lean_depth_audit.py
  python3 -B -W error 04_CERTIFICATES/vp_lean_depth_audit.py --write-report

Pure Python 3 stdlib; strict `python3 -B -W error` clean.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D0_DIR = ROOT / "03_FORMALIZATION" / "D0"
GR_FINISH = ROOT / "02_REGISTRY" / "gr_assembly" / "GRFinish.lean"
REPORT_PATH = ROOT / "02_REGISTRY" / "LEAN_DEPTH_CLASSIFICATION.md"

CONDITIONAL_STUBS = {
    "02_REGISTRY/gr_assembly/GRFinish.lean",
    "03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean",
    "03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean",
    "03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean",
    "03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean",
    "03_FORMALIZATION/D0/Gravity/FiniteSpin2Dynamics.lean",
    "03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean",
}

EXTRA_DEEP_CORE = {
    "03_FORMALIZATION/D0/Phi.lean",
    "03_FORMALIZATION/D0/Combinatorics/MultipartiteLorentzian.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracSquare.lean",
    "03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracKernel.lean",
    "03_FORMALIZATION/D0/Geometry/ArchivePseudoinverseTwist.lean",
    "03_FORMALIZATION/D0/Probability/EntropyCouplingKernel.lean",
    "03_FORMALIZATION/D0/Probability/SubgaussianArchive.lean",
}

FROZEN_EMPIRICAL_PREFIXES = (
    "03_FORMALIZATION/D0/Matter/",
    "03_FORMALIZATION/D0/Cosmology/",
)

TRACK17_NEW_MODULE = "03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean"


def strip_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--.*", "", text)
    return text


def analyze_file(path: Path) -> dict:
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text(encoding="utf-8")
    nc = strip_comments(raw)
    code_lines = [ln for ln in nc.splitlines() if ln.strip()]
    theorems = len(re.findall(r"^\s*(?:private\s+)?(?:theorem|lemma)\b", nc, flags=re.M))
    defs = len(re.findall(r"^\s*(?:private\s+)?(?:noncomputable\s+)?(?:def|structure|inductive)\b", nc, flags=re.M))
    sorries = len(re.findall(r"\bsorry\b", nc))
    axioms = len(re.findall(r"^\s*axiom\b", nc, flags=re.M))

    if rel in CONDITIONAL_STUBS:
        tier = "CONDITIONAL_INTERFACE_STUB"
    elif rel.startswith("03_FORMALIZATION/D0/GRClosure/") or rel.startswith("03_FORMALIZATION/D0/Condensed/") or rel in EXTRA_DEEP_CORE:
        tier = "CORE_CONSTRUCTIVE_SPINE"
    elif rel.startswith(FROZEN_EMPIRICAL_PREFIXES):
        tier = "FROZEN_EMPIRICAL_WRAPPER"
    elif len(code_lines) < 45:
        tier = "ELEMENTARY_OR_TINY_CHECK"
    else:
        tier = "FINITE_ALGEBRAIC_SUPPORT"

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
    if GR_FINISH.is_file():
        files.append(GR_FINISH)
    return [analyze_file(p) for p in files]


def render_report(rows: list[dict]) -> str:
    counts = Counter(r["tier"] for r in rows)
    thm_counts = Counter()
    line_counts = Counter()
    for r in rows:
        thm_counts[r["tier"]] += r["theorems"]
        line_counts[r["tier"]] += r["code_lines"]

    gr_closure = [r for r in rows if r["rel"].startswith("03_FORMALIZATION/D0/GRClosure/")]
    condensed = [r for r in rows if r["rel"].startswith("03_FORMALIZATION/D0/Condensed/")]
    pre_track11_condensed = {
        "03_FORMALIZATION/D0/Condensed/CondensedPhiVacuum.lean",
        "03_FORMALIZATION/D0/Condensed/OperatorNaturality.lean",
        "03_FORMALIZATION/D0/Condensed/ProfiniteSupport.lean",
        "03_FORMALIZATION/D0/Condensed/ProjectiveSystem.lean",
        "03_FORMALIZATION/D0/Condensed/SolidPhi.lean",
    }
    condensed_track = [r for r in condensed if r["rel"] not in pre_track11_condensed]
    condensed_found = [r for r in condensed if r["rel"] in pre_track11_condensed]
    stubs = [r for r in rows if r["tier"] == "CONDITIONAL_INTERFACE_STUB"]

    out = [
        "# Lean 4 Formalization Depth Classification",
        "",
        "This machine-generated audit (`04_CERTIFICATES/vp_lean_depth_audit.py`) separates all compiled Lean 4 modules into honest depth tiers so an external referee does **not** misread the aggregate `claims.csv` count (`670 LEAN_PROVED`) as 670 machine-proved continuum physics theorems.",
        "",
        "## Honest Reading Rule",
        "",
        "- **Do not treat `670 LEAN_PROVED` as a single uniform tier.** It mixes deep constructive core modules (`D0.GRClosure.*`, `D0.Condensed.*`, spectral/probability owners) with tiny inequalities, finite selectors, conditional interface wrappers (`GRFinish.lean`), and frozen empirical-layer wrappers (`D0/Matter/PMNSSeamTopology.lean`).",
        f"- **Defensible mathematical core for external review:** the **{len(gr_closure) + len(condensed)}** constructive core modules (`{len(gr_closure)} D0.GRClosure.*` + `{len(condensed)} D0.Condensed.*` [{len(condensed_track)} Track 11–31 + {len(condensed_found)} pre-Track-11 foundational], 0 `sorry`, 0 custom axioms) plus the finite algebraic/analytic support spine.",
        "",
        "## Tier Breakdown",
        "",
        "| Depth Tier | Lean Files | Theorems/Lemmas | Non-Comment Lines | Interpretation |",
        "|---|---:|---:|---:|---|",
    ]

    tier_desc = [
        ("CORE_CONSTRUCTIVE_SPINE", "Primary constructive core (`D0.GRClosure.*`, `D0.Condensed.*`, key analytic owners)"),
        ("FINITE_ALGEBRAIC_SUPPORT", "Non-trivial finite combinatorics, algebra, geometry, probability (`≥ 45` code lines)"),
        ("ELEMENTARY_OR_TINY_CHECK", "Short (`< 45` code lines) algebraic identities, sign/inequality checks, or tiny wrappers"),
        ("CONDITIONAL_INTERFACE_STUB", "Conditional implication wrappers passing analytic/physical inputs as fields (incl. `GRFinish.lean`)"),
        ("FROZEN_EMPIRICAL_WRAPPER", "Frozen empirical layer (`D0/Matter/*`, `D0/Cosmology/*`; excluded from core claims)"),
    ]
    for tier, desc in tier_desc:
        out.append(f"| `{tier}` | {counts[tier]} | {thm_counts[tier]} | {line_counts[tier]} | {desc} |")

    out.append(f"| **Total** | **{len(rows)}** | **{sum(thm_counts.values())}** | **{sum(line_counts.values())}** | `0 sorry`, `0 custom axioms` in core spine |")
    out.append("")
    out.append(f"## Constructive Track 1–31 Core Spine (`{len(gr_closure)}` `D0.GRClosure.*` + `{len(condensed)}` `D0.Condensed.*`: `{len(condensed_track)}` Track 11–31 + `{len(condensed_found)}` foundational)")
    out.append("")
    out.append("| Module | Code Lines | Theorems/Lemmas | `sorry` | Custom `axiom` |")
    out.append("|---|---:|---:|---:|---:|")
    for r in gr_closure + condensed:
        out.append(f"| `{r['rel']}` | {r['code_lines']} | {r['theorems']} | {r['sorries']} | {r['axioms']} |")

    out.append("")
    out.append("## Explicit Conditional Interface Stubs (Not Continuum Proofs)")
    out.append("")
    for r in stubs:
        out.append(f"- `{r['rel']}` ({r['code_lines']} code lines, {r['theorems']} theorems/lemmas)")
    out.append("")
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    args = parser.parse_args()

    rows = collect_all()
    assert rows, "No Lean files found"

    # Verify zero sorry and zero custom axioms across the entire CORE_CONSTRUCTIVE_SPINE
    core_rows = [r for r in rows if r["tier"] == "CORE_CONSTRUCTIVE_SPINE"]
    for r in core_rows:
        assert r["sorries"] == 0, f"sorry found in core module {r['rel']}"
        assert r["axioms"] == 0, f"custom axiom found in core module {r['rel']}"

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

    counts = Counter(r["tier"] for r in rows)
    print(
        f"PASS vp_lean_depth_audit: total={len(rows)} files "
        f"(core_spine={counts['CORE_CONSTRUCTIVE_SPINE']}, "
        f"finite_support={counts['FINITE_ALGEBRAIC_SUPPORT']}, "
        f"elementary={counts['ELEMENTARY_OR_TINY_CHECK']}, "
        f"conditional_stubs={counts['CONDITIONAL_INTERFACE_STUB']}, "
        f"frozen_empirical={counts['FROZEN_EMPIRICAL_WRAPPER']}; "
        f"core sorry=0, custom_axiom=0)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
