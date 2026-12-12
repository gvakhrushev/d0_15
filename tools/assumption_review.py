#!/usr/bin/env python3
"""Generate a non-authoritative, multi-label review of registered assumptions.

Tags are manually curated audit pointers, not proofs, release statuses, or
assertions that a theorem is absent from a particular Mathlib version.
"""
from __future__ import annotations

import argparse
import collections
import csv
import io
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "02_REGISTRY/assumption_review.csv"
ASSUMPTION_FIELDS = {"assumption_id", "lean_name", "lean_file", "used_by_theorem",
                     "claim_id", "assumption_type", "status", "justification",
                     "external_source_or_cert", "failure_meaning"}
CLAIM_FIELDS = {"claim_id", "assumption_ids"}
OUTPUT_FIELDS = ("assumption_id", "source_assumption_type", "source_status", "source_lean_name",
                 "source_lean_file", "ledger_claim_id", "direct_claim_refs", "candidate_tags",
                 "classification_status", "scope_note")

# Curated audit tags. Update deliberately when an assumption is added/retired.

TAGS = {'ADLER-WEISS': ('CLASSICAL_MATH_REFERENCE', 'SCOPE_REVIEW_REQUIRED'),
 'BELLISSARD-GAP-LABEL': ('CLASSICAL_MATH_REFERENCE',),
 'CLASS-RECORD-IS-ADDRESSABLE': ('INTERNAL_D0_OBLIGATION',),
 'COMPACT-LIE-KILLING-NEGATIVE': ('CLASSICAL_MATH_REFERENCE', 'SCOPE_REVIEW_REQUIRED'),
 'COMPLEX-QM': ('PHYSICAL_REPRESENTATION', 'EXTERNAL_PROGRAM_OR_FRAMEWORK'),
 'CONNES-RECONSTRUCTION': ('CLASSICAL_MATH_REFERENCE', 'SCOPE_REVIEW_REQUIRED'),
 'CONSTANT-RATE-FLRW-REDSHIFT-DRIFT': ('PHYSICAL_REPRESENTATION',),
 'DIXMIER-TRACE': ('CLASSICAL_MATH_REFERENCE', 'SCOPE_REVIEW_REQUIRED'),
 'FROBENIUS-1877': ('CLASSICAL_MATH_REFERENCE',),
 'GLOBAL-LYAPUNOV-POTENTIAL': ('INTERNAL_D0_OBLIGATION',),
 'HODGE-ALGEBRAIC-FORCING': ('INTERNAL_D0_OBLIGATION',),
 'HST-EXTERNAL': ('MATHEMATICAL_COMPARISON', 'SCOPE_REVIEW_REQUIRED'),
 'HURWITZ-GOLDEN': ('CLASSICAL_MATH_REFERENCE',),
 'JONES-INDEX': ('CLASSICAL_MATH_REFERENCE',),
 'KERNEL-CHARGE-LOCALIZATION': ('PHYSICAL_REPRESENTATION', 'INTERNAL_D0_OBLIGATION'),
 'LINDEMANN-LNPHI': ('CLASSICAL_MATH_REFERENCE',),
 'LOCAL-RAYCHAUDHURI-REPRESENTATION': ('PHYSICAL_REPRESENTATION',),
 'LORENTZ-MACRO': ('PHYSICAL_REPRESENTATION',),
 'M1-INFO-RECONSTRUCTION': ('CLASSICAL_MATH_REFERENCE', 'PHYSICAL_REPRESENTATION'),
 'MEASURED-DARK-RESPONSE-REPRESENTATION': ('PHYSICAL_REPRESENTATION',),
 'MORDELL-E8': ('CLASSICAL_MATH_REFERENCE', 'SCOPE_REVIEW_REQUIRED'),
 'PACKAGING-REFLECTION-SYMMETRY': ('INTERNAL_D0_OBLIGATION',),
 'PREREGISTERED-SELF-RETURN-FREQUENCY-REPRESENTATION': ('PHYSICAL_REPRESENTATION',),
 'RG-SMOOTH-INTERP': ('PHYSICAL_REPRESENTATION',),
 'RIEFFEL-GHP': ('EXTERNAL_PROGRAM_OR_FRAMEWORK', 'SCOPE_REVIEW_REQUIRED'),
 'SMITH-ONE-POSITIVE': ('CLASSICAL_MATH_REFERENCE',),
 'SMOOTH-COVARIANCE': ('PHYSICAL_REPRESENTATION',),
 'SMOOTH-HEATTRACE': ('PHYSICAL_REPRESENTATION', 'EXTERNAL_PROGRAM_OR_FRAMEWORK'),
 'TOMITA-TAKESAKI': ('CLASSICAL_MATH_REFERENCE', 'SCOPE_REVIEW_REQUIRED'),
 'VERLINDE-ENTROPIC': ('EXTERNAL_PROGRAM_OR_FRAMEWORK', 'PHYSICAL_REPRESENTATION'),
 'WILSON-LATTICE-1974': ('EXTERNAL_PROGRAM_OR_FRAMEWORK', 'SCOPE_REVIEW_REQUIRED')}

SCOPE_NOTES = {'ADLER-WEISS': 'Ledger says conjugacy=shift-equivalence; Lean bridge text itself distinguishes '
                'strong shift-equivalence. Verify exact source and carrier.',
 'COMPACT-LIE-KILLING-NEGATIVE': 'Semidefinite converse as worded needs extra conditions; see '
                                 'HEISENBERG_SCOPE_RU.md.',
 'CONNES-RECONSTRUCTION': 'A theorem of spectral triples does not supply its hypotheses or the D0 '
                          'physical map.',
 'DIXMIER-TRACE': 'Keep abstract theorem separate from actual operator, ideal membership and '
                  'residue identification.',
 'HST-EXTERNAL': 'Lean structure stores generic propositions; ledger describes a Gaussian '
                 'comparison. Identify exact theorem and application separately.',
 'M1-INFO-RECONSTRUCTION': 'Reconstruction theorem assumptions and physical interpretation must be '
                           'checked separately.',
 'MORDELL-E8': 'Separate uniqueness theorem from verification that this particular object meets '
               'all hypotheses.',
 'RIEFFEL-GHP': 'Abstract framework does not supply the D0 tower, metric or convergence.',
 'TOMITA-TAKESAKI': 'A theorem for declared von Neumann structures does not construct those '
                    'structures or select a physical clock.',
 'WILSON-LATTICE-1974': 'The assertion of rigor only on finite lattices is not established by the '
                        'cited numerical certificate.'}


def read_records(path: Path, required: set[str], id_field: str) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError(f"{path.name}: empty or duplicate header")
        missing = required - set(reader.fieldnames)
        if missing:
            raise ValueError(f"{path.name}: missing columns {sorted(missing)}")
        rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError(f"{path.name}: malformed CSV record")
    identifiers = [row[id_field].strip() for row in rows]
    if any(not x for x in identifiers) or len(identifiers) != len(set(identifiers)):
        raise ValueError(f"{path.name}: empty or duplicate {id_field}")
    return rows


def render(root: Path) -> tuple[str, int, int]:
    assumptions = read_records(root / "02_REGISTRY/assumptions.csv", ASSUMPTION_FIELDS, "assumption_id")
    claims = read_records(root / "02_REGISTRY/claims.csv", CLAIM_FIELDS, "claim_id")
    by_id = {r["assumption_id"]: r for r in assumptions}
    expected = {"ASSUMP-" + suffix for suffix in TAGS}
    if set(by_id) != expected:
        raise ValueError("assumption audit tags require review: "
                         f"untagged={sorted(set(by_id)-expected)} stale={sorted(expected-set(by_id))}")
    claim_ids = {r["claim_id"] for r in claims}
    dangling = sorted((r["assumption_id"], r["claim_id"]) for r in assumptions
                      if r["claim_id"] not in claim_ids)
    if dangling:
        raise ValueError(f"ledger claim IDs missing from claims.csv: {dangling}")
    direct: dict[str, list[str]] = collections.defaultdict(list)
    for claim in claims:
        for assumption_id in re.findall(r"ASSUMP-[A-Z0-9-]+", claim["assumption_ids"]):
            if assumption_id not in by_id:
                raise ValueError(f"unknown assumption reference: {assumption_id}")
            direct[assumption_id].append(claim["claim_id"])
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
    writer.writeheader()
    for assumption in sorted(assumptions, key=lambda a: a["assumption_id"]):
        aid = assumption["assumption_id"]
        key = aid.removeprefix("ASSUMP-")
        writer.writerow({
            "assumption_id": aid,
            "source_assumption_type": assumption["assumption_type"],
            "source_status": assumption["status"],
            "source_lean_name": assumption["lean_name"],
            "source_lean_file": assumption["lean_file"],
            "ledger_claim_id": assumption["claim_id"],
            "direct_claim_refs": ";".join(sorted(set(direct[aid]))),
            "candidate_tags": ";".join(TAGS[key]),
            "classification_status": "NONAUTHORITATIVE_AUDIT",
            "scope_note": SCOPE_NOTES.get(key, ""),
        })
    return output.getvalue(), len(assumptions), sum(len(x) for x in direct.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the generated index without writing")
    args = parser.parse_args()
    try:
        content, count, refs = render(ROOT)
        if args.check:
            if not OUTPUT.exists() or OUTPUT.read_text(encoding="utf-8") != content:
                print("FAIL assumption review is missing or stale")
                return 1
        else:
            OUTPUT.write_text(content, encoding="utf-8", newline="")
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"FAIL assumption review: {exc}", file=sys.stderr)
        return 1
    print(f"PASS non-authoritative assumption review assumptions={count} direct_claim_refs={refs}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
