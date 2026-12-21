#!/usr/bin/env python3
"""Check each comparison in its stated class. E5 excludes a target by a limit."""
from vp_raw_hist_input_provenance import DATA, rows
from vp_root_r5_alpha_log_cesaro import unit_coefficient, MU2
from vp_two_completion_witness_audit import compare

METHODS = {"E1":"exhaustion", "E2":"two examples", "E3":"exhaustion",
           "E4":"two examples", "E5":"limit exclusion"}


def valid(table, owners):
    if len(table) != len(METHODS) or {r["frontier"] for r in table} != set(METHODS):
        return False
    for r in table:
        method = METHODS[r["frontier"]]
        level = "TWO-COMPLETION-WITNESS-ONLY" if method == "two examples" else "CLASS-SCOPED-NOGO"
        if (r["owner"] not in owners or not all(v.strip() for v in r.values())
                or r["classification"] != level or r["method"] != method):
            return False
    return True


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check the method of each of the five entries.")
    table = rows(DATA / "two_completion_witnesses.csv")
    owners = {r["claim_id"] for r in rows(DATA.parents[1] / "02_REGISTRY/claims.csv")}
    if not valid(table, owners) or compare() != METHODS.keys() - {"E5"} or not unit_coefficient() < 1 < MU2:
        raise ValueError("incorrect exclusion or missing evidence")
    for change in (dict(classification="FULL-MAXIMALITY-NOGO"), dict(owner="D0-FAKE-999"),
                   dict(method="none"), dict(preserved="")):
        if valid(table[:-1] + [dict(table[-1], **change)], owners):
            raise AssertionError("incorrect strength accepted")
    print("PASS_NOGO_STRENGTH  Two finite classes, two example pairs and one excluded target")
    print("FAIL_WHOLE_CLASS_REJECTED")
    print("PASS_POSTCORE_NOGO_STRENGTH")
