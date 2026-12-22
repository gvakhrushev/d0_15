#!/usr/bin/env python3
"""Check the verification procedure, phase order and negative controls."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "02_REGISTRY/frontier/verification_protocol.md"

REQUIRED = [
    "Phase 0 — identify owner and exact blocker",
    "Phase 1 — grounded verification scout",
    "Phase 2 — honest scope decision",
    "Phase 3 — Lean / cert implementation",
    "Phase 4 — negative controls",
    "Phase 5 — book / registry integration",
    "Phase 6 — full gate and final report",
    "No high-load proof-target may receive Lean code before a grounded verification scout",
    "CERT-CLOSABLE", "NO-GO-CLOSABLE", "PARTIAL-CLOSABLE", "NOT-CLOSABLE", "DUPLICATE-ALREADY-OWNED",
    "Lean integration recurring fixes",
    "noncomputable", "div_lt_iff₀", "sub-namespace",
    "negation-aware",
    "STRUCTURE_FIXED_BEFORE_NUMBER",
    "Closure report template",
    "00_WORK/manifest.json",
    "EXPENSIVE", "WORKER", "CONTROL",
    "lean_task_build.py final",
    "run_registered_certs.py",
    "vp_scene_bartholdi_typed.py",
    "MANDATORY",
    "00_WORK/README.md",
    "CP1 does not normalize",
]

COMMANDS = ("validate_repo.py", "generate_lean_views.py --check", "validate_work.py --self-test",
            "validate_work.py", "render_work_status.py --check")

FORBIDDEN_STALE_MAPPINGS = [
    "PROOF-TARGET registry rows use lean_status = OPEN",
    "passport rows use PYTHON_CERTIFIED",
]


def validate_protocol_text(text):
    missing = [m for m in REQUIRED if m not in text]
    stale = [m for m in FORBIDDEN_STALE_MAPPINGS if m in text]
    if missing or stale:
        raise ValueError(f"missing {missing}, stale {stale}")
    if re.findall(r"^## (Phase .*?)$", text, re.M) != REQUIRED[:7]:
        raise ValueError("wrong order or duplicated phase")
    if "does not claim DESI confirms D0" not in text and "no SM table imported as proof" not in text:
        raise ValueError("no negated example")
    commands = set(re.findall(r"^python3 -B (.+)$", text, re.M))
    for command in COMMANDS:
        if "tools/" + command not in commands:
            raise ValueError(f"missing command {command}")


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check the seven phases and the stated controls.")
    text = DOC.read_text(encoding="utf-8")
    validate_protocol_text(text)
    print("PASS_PROTOCOL_COMPLETE  Review procedure only.")
    for reason, damaged in (
        ("PROTOCOL_SECTION_MISSING", text.replace(REQUIRED[4], "removed")),
        ("PHASE_DUPLICATE", text + "\n## " + REQUIRED[2]),
        ("STALE_STATUS_MAPPING", text + "\n" + FORBIDDEN_STALE_MAPPINGS[0]),
        ("STALE_PASSPORT_MAPPING", text + "\n" + FORBIDDEN_STALE_MAPPINGS[1]),
        ("MISSING_VALIDATION", text.replace("tools/validate_work.py\n", "tools/missing.py\n")),
        ("MISSING_EXAMPLE", text.replace("does not claim DESI confirms D0", "missing example")),
    ):
        try:
            validate_protocol_text(damaged)
        except ValueError:
            print(f"FAIL_{reason}_REJECTED")
        else:
            raise AssertionError(f"accepted {reason}")
    print("PASS_VERIFIED_CLOSURE_PROTOCOL")


if __name__ == "__main__":
    main()
