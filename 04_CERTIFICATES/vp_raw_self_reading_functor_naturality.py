#!/usr/bin/env python3
"""Check that the proposed naturality obligations remain distinct from graph counts."""
from vp_raw_hist_input_provenance import DATA, rows
from vp_raw_self_reading_actual_aut_group import invariants


def valid(table):
    required = {"functoriality", "readout naturality", "retained/archive naturality",
                "terminal naturality", "tripartite compatibility",
                "role equivariance (Q8/Omega8/ABCD)", "no-extra-catalog (raw only)"}
    expected = {k:"required" for k in required}
    expected["graph counts from the adjacency"] = "computed"
    expected["S0 unique on strict subcategory"] = "requires construction"
    expected["S0 extends to total functor"] = "requires construction"
    return len(table) == len(expected) and {r["condition"]:r["status"] for r in table} == expected


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Check recorded requirements and graph counts separately.")
    table = rows(DATA / "self_reading_functor_candidates.csv")
    if not valid(table) or invariants()[2:] != (12,718):
        raise ValueError("missing requirements or incorrect counts")
    for i in range(len(table)):
        if valid(table[:i] + [dict(table[i], status="proved")] + table[i+1:]):
            raise AssertionError("accepted unsupported proof")
    print("FAIL_TOTAL_FUNCTOR_CLAIMED_REJECTED")
    print("PASS_RAW_SELF_READING_FUNCTOR_NATURALITY")
