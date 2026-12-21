#!/usr/bin/env python3
"""Keep the quadratic-field exclusion conditional and the unit comparison elementary."""
import csv
from pathlib import Path
from vp_root_r5_alpha_log_cesaro import check, reject

ROOT = Path(__file__).resolve().parents[1]


def read(path, key):
    with path.open(encoding="utf-8", newline="") as stream:
        return {r[key]: r for r in csv.DictReader(stream, strict=True)}


def valid(rows):
    if any(r["uses_bridge_assumptions"].lower() == "true" and r["release_status"] == "CORE-FORMALIZED"
           for r in rows.values()):
        return False
    unit = rows["D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001"]
    field = rows["D0-CVFT-F1"]
    return (unit["lean_status"] == "LEAN_PROVED" and not unit["assumption_ids"]
            and unit["uses_bridge_assumptions"] == "False"
            and field["uses_bridge_assumptions"] == "True"
            and field["lean_status"] == "LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS"
            and "ASSUMP-LINDEMANN-LNPHI" in field["assumption_ids"].split(";"))


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Separate unit inequality, field exclusion and physical trace.")
    rows = read(ROOT / "02_REGISTRY/claims.csv", "claim_id")
    check(valid(rows), "incorrect registry boundary")
    table = read(ROOT / "04_CERTIFICATES/data/alpha_analytic_candidate_class.csv", "candidate")
    check(table["quadratic field exclusion"]["external_assumption"] == "ASSUMP-LINDEMANN-LNPHI"
          and table["a=3 critical tower"]["external_assumption"] == "none"
          and table["external Wodzicki/Dixmier"]["external_assumption"] == "ASSUMP-DIXMIER-TRACE",
          "wrong scope for an input")
    print("PASS_NO_BRIDGE_AS_CORE")
    for change in ({"release_status": "CORE-FORMALIZED"}, {"assumption_ids": ""}):
        altered = dict(rows)
        altered["D0-CVFT-F1"] = dict(rows["D0-CVFT-F1"], **change)
        check(not valid(altered), "false field exclusion passed")
    print("FAIL_TRANSCENDENCE_AS_CORE_REJECTED")
    reject(trace="chosen to reach mu2")
    print("FAIL_TRACE_CHOSEN_FOR_MU2_REJECTED")
    print("PASS_RAW_ALPHA_NO_BRIDGE_AS_CORE")


if __name__ == "__main__":
    main()
