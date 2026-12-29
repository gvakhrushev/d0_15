#!/usr/bin/env python3
"""D0 critical-collapse DSS echo-lattice bridge — INTERPRETIVE cross-reference to an external GR result.

This one-directional bridge (CORE_BRIDGE_SPLIT) records a D0 interpretation of
the large-D solutions cited as arXiv:2601.14358. Check the local citation and
scope fields offline. The program makes no request to a publisher, checks no
external notebook and draws no inference from measurements.

(Earlier this cert printed `arXiv source pinned: hash=<sha256 of a self-typed "(simulated fetch)"
string>` for three artifacts -- fabricated provenance, since each hash depended on nothing real. Those
fake-pinning lines were removed. The source remains an external reference.)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from cert_runtime import output_path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "05_EXPERIMENTS" / "CriticalCollapseDSS" / "dss_prl2026_manifest.json"

ARXIV_ID = "2601.14358"
DOI = "10.1103/qgl5-5l3t"
NOTEBOOK = "NNNLOLargeD.nb"
EXPECTED_TITLE = "Analytic discrete self-similar solutions of Einstein-Klein-Gordon at large D"

STATUS = "BRIDGE_RECORDED_CRITICAL_COLLAPSE_DSS_ECHO_LATTICE"
SKIP = "SKIP_DSS_NOTEBOOK_REPRODUCTION_TOOL_REQUIRED"

# These statements belong to the external paper.
CITED_CLAIMS = [
    "closed analytic infinite family of DSS solutions",
    "Einstein-massless-Klein-Gordon system",
    "large-D expansion",
    "self-similar horizon (SSH) as null surface",
    "spacetime-crystal interpretation (lattice vector timelike / spacelike / lightlike)",
    "NLO consistency / convexity / SSH constraints filter periodic functions",
    "echoing period Delta appears; not all LO functions survive NLO",
]
# D0-side interpretive readings (the bridge content; no numeric prediction)
D0_READINGS = [
    "echo lattice at critical threshold -> finite log-time recurrence (D0)",
    "SSH = capacity-null boundary (D0 terminal archive boundary)",
    "NLO admissibility = no-go filter on illegal critical readout modes",
]


def read_manifest(path: Path) -> dict:
    """Compare individual fields. Reject ambiguity even under -O and -OO."""
    def unique(items):
        result = dict(items)
        if len(items) != len(result):
            raise ValueError("duplicate DSS field")
        return result

    def reject_constant(value):
        raise ValueError(f"invalid JSON constant {value}")

    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique,
                     parse_constant=reject_constant)
    if not isinstance(doc, dict):
        raise ValueError("expected a DSS manifest object")
    expected = {
        "passport_id": "D0-GRAV-DSS-001",
        "claim_id": "D0-CRITICAL-COLLAPSE-001",
        "cert_script": "04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py",
        "arxiv": ARXIV_ID, "doi": DOI, "title": EXPECTED_TITLE, "notebook": NOTEBOOK,
        "authors": ["Christian Ecker", "Florian Ecker", "Daniel Grumiller"],
        "journal": "Phys. Rev. Lett. 136, 191401 (2026)", "year": 2026,
        "lean_owners": ["D0.Gravity.CriticalCollapseDSS"],
        "source_type": "external reference", "pinned_artifacts": [],
        "status": STATUS, "notebook_repro": SKIP,
    }
    for key, value in expected.items():
        if type(doc.get(key)) is not type(value) or doc[key] != value:
            raise ValueError(f"missing or incorrect DSS field {key}")
    return doc


def run_certificate() -> int:
    read_manifest(MANIFEST)
    print("--- D0 CRITICAL-COLLAPSE DSS ECHO-LATTICE BRIDGE (interpretive cross-reference, not a data passport) ---")
    print(f"CITES (not fetched/pinned): arXiv:{ARXIV_ID}  DOI:{DOI}  notebook:{NOTEBOOK}")
    print(f"  title: {EXPECTED_TITLE}")

    print(f"PASS_MANIFEST_CITES_SOURCE  local citation fields checked for arXiv:{ARXIV_ID}")

    print("[external, CITED -- the paper's stated claims, not independently re-derived here]:")
    for c in CITED_CLAIMS:
        print(f"  - {c}")
    print("[D0 reading -- interpretive bridge, no numeric prediction]:")
    for d in D0_READINGS:
        print(f"  - {d}")
    print("  D0-GRAV-DSS-001/002/003/004 bridges recorded.")

    print(f"{SKIP}  no notebook evaluation in this program")

    results = {
        "status": STATUS,
        "external_owner": {"arxiv": ARXIV_ID, "doi": DOI, "title": EXPECTED_TITLE, "notebook": NOTEBOOK,
                           "provenance": "CITED, not fetched/hash-pinned"},
        "cited_claims": CITED_CLAIMS,
        "d0_readings": D0_READINGS,
        "notebook_repro": SKIP,
    }
    (output_path(__file__, Path(__file__).with_suffix(".results.json").name)).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("PASS_CRITICAL_COLLAPSE_DSS_ECHO_LATTICE_BRIDGE")  # the interpretive bridge is recorded honestly
    return 0


if __name__ == "__main__":
    raise SystemExit(run_certificate())
