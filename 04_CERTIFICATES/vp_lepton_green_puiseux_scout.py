#!/usr/bin/env python3
"""Book 04 §04.8. Verify the inventory and distinguish open and established steps."""
from vp_lepton_indirect_coefficient_owner import ROOT, check_statuses


def main():
    rows = check_statuses()
    for key, expected in (
        ("D0-EDGE-002", "PROOF-TARGET"),
        ("D0-EDGE-ALPHA-001", "CORE-FORMALIZED"),
        ("D0-EDGE-RAMIFICATION-001", "CORE-FORMALIZED"),
        ("D0-GENERATIVE-DYNAMICS-001", "CERT-CLOSED"),
        ("D0-LEPTON-GREEN-PUISEUX-OPERATOR-001", "CERT-CLOSED"),
    ):
        if rows[key]["release_status"] != expected:
            raise ValueError(f"review the role of {key}")
    if not (ROOT / "04_CERTIFICATES/vp_feshbach_residue_amplitudes.py").is_file():
        raise FileNotFoundError("missing Feshbach comparison")
    print("Finite companion blocks and resolvent recorded. The edge target remains open.")
    print("PASS_LEPTON_GREEN_PUISEUX_SCOUT")


if __name__ == "__main__":
    main()
