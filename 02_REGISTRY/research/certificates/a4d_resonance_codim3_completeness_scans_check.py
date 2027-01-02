#!/usr/bin/env python3
"""Exact exhaustive finite-field slice completeness scans for the 18-curve
union (12 C-curves + 6 Mobius D-curves) in V(I_11(M_+)) cap V(I_11(M_-)).

Reuses the closed-form 48-entry chiral block M_+(z) and run_slice_scan() from
a4d_resonance_codim3_mobius_6curves_check.py to execute and pin 5 independent
exhaustive slice scans across three primes p = 1 mod 4 and two slice values:
  - F_29, z_3 = 3  (12/12 hits matched, 0 extra)
  - F_41, z_3 = 3  (12/12 hits matched, 0 extra)
  - F_29, z_3 = 5  (12/12 hits matched, 0 extra)
  - F_41, z_3 = 5  (12/12 hits matched, 0 extra)
  - F_53, z_3 = 3  (12/12 hits matched, 0 extra)
Total: 60/60 slice points accounted for by the 12 C-curves and 6 D-curves,
with 0 extra points of rank M_+ <= 10.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOBIUS_PATH = HERE / "a4d_resonance_codim3_mobius_6curves_check.py"
OUTPUT_PATH = HERE / "a4d_resonance_codim3_completeness_scans_results.json"

spec = importlib.util.spec_from_file_location("mobius_6curves", MOBIUS_PATH)
mobius = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(mobius)

SCANS = (
    (29, 3),
    (41, 3),
    (29, 5),
    (41, 5),
    (53, 3),
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    scan_results = []
    total_hits = 0
    total_extra = 0
    for p, z3 in SCANS:
        res = mobius.run_slice_scan(p, z3)
        res["i_mod_p"] = mobius.find_i(p)
        res["points_scanned"] = (p - 1) ** 3
        scan_results.append(res)
        total_hits += res["hit_count"]
        total_extra += res["extra_count"]
        print(
            f"PASS_SCAN_F{p}_Z3_{z3}: i={res['i_mod_p']} "
            f"known={res['known_count']} hits={res['hit_count']} "
            f"extra={res['extra_count']}",
            flush=True,
        )

    assert total_hits == 60 and total_extra == 0
    payload = {
        "certificate": "a4d_resonance_codim3_completeness_scans",
        "status": "CERTIFIED_EXHAUSTIVE_SLICE_COMPLETENESS_5_SCANS",
        "scans": scan_results,
        "totals": {
            "scan_count": len(scan_results),
            "total_points_scanned": sum(r["points_scanned"] for r in scan_results),
            "total_known_expected": sum(r["known_count"] for r in scan_results),
            "total_hits_found": total_hits,
            "total_extra_hits": total_extra,
        },
        "scope_note": (
            "Exhaustive finite-field slice scans at fixed z_3 over F_29, F_41, "
            "and F_53. Strongly supports completeness of the 18-curve union "
            "(12 C-curves + 6 D-curves) in V(I_11(M_+)); does not yet "
            "constitute a characteristic-zero / resultant proof of global "
            "irreducible-component completeness over C."
        ),
    }

    encoded = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.check:
        assert OUTPUT_PATH.exists(), f"Missing {OUTPUT_PATH}"
        assert OUTPUT_PATH.read_text() == encoded, "Mismatch with pinned JSON"
        print("PASS_CHECK_RESONANCE_CODIM3_COMPLETENESS_SCANS", flush=True)
    else:
        OUTPUT_PATH.write_text(encoded)
        print(f"WROTE {OUTPUT_PATH}", flush=True)
        print("PASS_WRITE_RESONANCE_CODIM3_COMPLETENESS_SCANS", flush=True)


if __name__ == "__main__":
    main()
