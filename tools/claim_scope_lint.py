#!/usr/bin/env python3
"""claim_scope_lint.py — Lightweight heuristic status-inflation guard.

Execution of Task W-I1 of the D0 Level II Master Plan.

Inspects registered Lean claims in 02_REGISTRY/claims.csv and their Lean implementations
in 03_FORMALIZATION for common status-inflation patterns:
1. Rfl/Arithmetic vs Ambitious Narrative:
   Owner theorem proof body is trivial (e.g. `rfl`, simple arithmetic), but registry note
   advertises deep structural properties ("spectrum", "kernel", "Lie", "convergence", "unique").
2. Constant Reflexivity:
   Claim release is CORE/LEAN_PROVED but theorem statement is just reflexivity or identity
   of a declared constant without independent deduction.
3. Module Comment vs Theorem Type Mismatch:
   Module-level comments/docstrings advertise operator equality or isomorphism absent
   from the literal theorem type signature.

NOTE: This lint is non-authoritative and heuristic; it produces warnings and must never
replace human reviewer judgment.
"""

from __future__ import annotations
from pathlib import Path
import csv, re, sys, argparse

ROOT = Path(__file__).resolve().parents[1]
REG = ROOT / '02_REGISTRY'
LEAN = ROOT / '03_FORMALIZATION'

AMBITIOUS_WORDS = {
    'spectrum': re.compile(r'\b(spectrum|eigenvalues?|spectral)\b', re.I),
    'kernel': re.compile(r'\b(kernel|nullspace|zero[- ]modes?)\b', re.I),
    'lie': re.compile(r'\b(Lie bracket|Lie algebra|intertwining|commutator)\b', re.I),
    'convergence': re.compile(r'\b(convergen(ce|t)|limit|propinquity|Cauchy)\b', re.I),
    'unique': re.compile(r'\b(unique|uniqueness|uniquely minimal)\b', re.I),
    'direct_sum': re.compile(r'\b(direct[- ]sum|linearly independent|independent families)\b', re.I),
}

TRIVIAL_PROOFS = re.compile(r':=\s*(by\s+)?(rfl|decide|simp|ring|norm_num)\s*$', re.M)

def module_path(m: str) -> Path:
    return LEAN / (m.replace('.', '/') + '.lean')

def inspect_claim(row: dict) -> list[str]:
    cid = row.get('claim_id', '').strip()
    module_name = row.get('lean_module', '').strip()
    theorem_names = [t.strip() for t in row.get('lean_theorem', '').split(';') if t.strip()]
    status = row.get('lean_status', '').strip()
    release = row.get('release_status', '').strip()
    notes = row.get('notes', '')

    if not module_name or not theorem_names:
        return []
    
    p = module_path(module_name)
    if not p.exists():
        return []
    
    warnings = []
    text = p.read_text(encoding='utf-8', errors='ignore')

    # Heuristic 1: Rfl/trivial proof body with ambitious narrative keywords
    if status == 'LEAN_PROVED' and release in {'CORE-FORMALIZED', 'LEAN_PROVED'}:
        found_ambitious = [w for w, pat in AMBITIOUS_WORDS.items() if pat.search(notes)]
        if found_ambitious:
            # Check the theorems
            for thm in theorem_names:
                # Find definition of theorem
                thm_pat = re.compile(rf'theorem\s+{re.escape(thm)}\b[\s\S]*?:=\s*([\s\S]*?)(?=\n\w|\Z)')
                m = thm_pat.search(text)
                if m:
                    proof_body = m.group(1).strip()
                    if TRIVIAL_PROOFS.match(f':= {proof_body}') or proof_body in {'rfl', 'by rfl', 'by decide', '⟨rfl, rfl⟩'}:
                        warnings.append(
                            f"Heuristic-1: theorem '{thm}' has trivial proof body ({proof_body[:20]}), "
                            f"while note claims ambitious properties: {', '.join(found_ambitious)}"
                        )

    # Heuristic 2: Theorem target is a constant defined immediately above by reflexivity
    for thm in theorem_names:
        const_eq_pat = re.compile(rf'theorem\s+{re.escape(thm)}\b[^{{:]*:\s*([A-Za-z0-9_.]+)\s*=\s*\1\s*:=')
        if const_eq_pat.search(text):
            warnings.append(f"Heuristic-2: theorem '{thm}' proves reflexive tautology X = X")

    # Heuristic 3: Module header comments advertise operator equality absent from theorem signatures
    header_comment = text[:2000]
    operator_claims = re.findall(r'([A-Za-z0-9_]+(?:\^[0-9]+|\s*[*+^])\s*=\s*[^.\n]+)', header_comment)
    for op_claim in operator_claims:
        if 'D_L^2' in op_claim or 'Delta_L' in op_claim:
            if not any('D_L' in thm or 'square' in thm for thm in theorem_names):
                warnings.append(f"Heuristic-3: docstring advertises '{op_claim.strip()}', not matched in exported theorems")

    return warnings

def main():
    parser = argparse.ArgumentParser(description="Check registered claims for status inflation heuristics.")
    parser.add_argument('--strict', action='store_true', help="Fail with exit code 1 if warnings found.")
    parser.add_argument('--claim', type=str, help="Filter by specific claim ID.")
    args = parser.parse_args()

    claims_file = REG / 'claims.csv'
    with claims_file.open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))

    if args.claim:
        rows = [r for r in rows if r.get('claim_id') == args.claim]

    total_warnings = 0
    flagged_claims = 0

    print(f"Checking {len(rows)} claims for status-inflation patterns...")
    for r in rows:
        cid = r.get('claim_id', '')
        warns = inspect_claim(r)
        if warns:
            flagged_claims += 1
            total_warnings += len(warns)
            print(f"\n[WARN] {cid} ({r.get('lean_module')}) [{r.get('release_status')}]:")
            for w in warns:
                print(f"   • {w}")

    print("\n" + "=" * 60)
    print(f"Summary: {flagged_claims} claims flagged with {total_warnings} warnings.")
    if total_warnings > 0:
        print("Note: These warnings are non-authoritative lints for human reviewers.")
    else:
        print("PASS: No suspicious status-inflation patterns detected.")
    print("=" * 60)

    if args.strict and total_warnings > 0:
        sys.exit(1)

if __name__ == '__main__':
    main()
