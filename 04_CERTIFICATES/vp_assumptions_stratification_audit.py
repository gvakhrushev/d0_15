#!/usr/bin/env python3
"""Audit certificate for the 3-class stratification of 02_REGISTRY/assumptions.csv.

Verifies that every assumption_id in 02_REGISTRY/assumptions.csv belongs to
exactly one of {Class M (Classical Math outside Mathlib), Class A (Continuum
Analytic Bridges), Class P (Physics Dictionary & Research Hypotheses)}.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSUMP_CSV = ROOT / "02_REGISTRY" / "assumptions.csv"

CLASS_M = {
    "ASSUMP-LINDEMANN-LNPHI",
    "ASSUMP-MORDELL-E8",
    "ASSUMP-FROBENIUS-1877",
    "ASSUMP-JONES-INDEX",
    "ASSUMP-SMITH-ONE-POSITIVE",
    "ASSUMP-BELLISSARD-GAP-LABEL",
    "ASSUMP-ADLER-WEISS",
    "ASSUMP-COMPACT-LIE-KILLING-NEGATIVE",
}

CLASS_A = {
    "ASSUMP-CONNES-RECONSTRUCTION",
    "ASSUMP-RIEFFEL-GHP",
    "ASSUMP-SMOOTH-COVARIANCE",
    "ASSUMP-SMOOTH-HEATTRACE",
    "ASSUMP-LORENTZ-MACRO",
    "ASSUMP-RG-SMOOTH-INTERP",
    "ASSUMP-DIXMIER-TRACE",
}

CLASS_P = {
    "ASSUMP-HURWITZ-GOLDEN",
    "ASSUMP-HST-EXTERNAL",
    "ASSUMP-TOMITA-TAKESAKI",
    "ASSUMP-COMPLEX-QM",
    "ASSUMP-M1-INFO-RECONSTRUCTION",
    "ASSUMP-VERLINDE-ENTROPIC",
    "ASSUMP-WILSON-LATTICE-1974",
    "ASSUMP-HODGE-ALGEBRAIC-FORCING",
    "ASSUMP-PACKAGING-REFLECTION-SYMMETRY",
    "ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL",
    "ASSUMP-KERNEL-CHARGE-LOCALIZATION",
    "ASSUMP-CLASS-RECORD-IS-ADDRESSABLE",
    "ASSUMP-PREREGISTERED-SELF-RETURN-FREQUENCY-REPRESENTATION",
    "ASSUMP-CONSTANT-RATE-FLRW-REDSHIFT-DRIFT",
    "ASSUMP-MEASURED-DARK-RESPONSE-REPRESENTATION",
    "ASSUMP-LOCAL-RAYCHAUDHURI-REPRESENTATION",
}


def main() -> int:
    with ASSUMP_CSV.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    actual = {r["assumption_id"].strip() for r in rows}

    assert len(rows) == len(actual) == 31, f"Expected 31 unique assumptions, got {len(actual)}"
    assert CLASS_M.isdisjoint(CLASS_A), "Overlap between M and A"
    assert CLASS_M.isdisjoint(CLASS_P), "Overlap between M and P"
    assert CLASS_A.isdisjoint(CLASS_P), "Overlap between A and P"

    classified = CLASS_M | CLASS_A | CLASS_P
    missing = sorted(actual - classified)
    extra = sorted(classified - actual)
    assert not missing, f"Unclassified assumptions: {missing}"
    assert not extra, f"Unknown assumptions in classification: {extra}"

    print(
        f"PASS assumptions stratification: total={len(actual)} "
        f"(Class M={len(CLASS_M)}, Class A={len(CLASS_A)}, Class P={len(CLASS_P)})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
