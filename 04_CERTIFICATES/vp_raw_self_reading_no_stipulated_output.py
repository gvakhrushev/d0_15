#!/usr/bin/env python3
"""Compute the seven displayed values instead of accepting seven provenance flags."""
import json

from vp_raw_hist_input_provenance import DATA, lean, rows
from vp_raw_self_reading_actual_aut_group import invariants
from vp_root_r1_representation_reconstruction import decomposition
from vp_scene_laplacian_spectrum_forced import build_laplacian
from scene_history import A, check, degree, zone


def compute():
    sizes, degrees, dim, trace = invariants()
    n = sum(sizes)
    mult, _ = decomposition()
    # On a zero-sum vector supported within a part the adjacency vanishes.
    # The part-constant complement has the constant line and k-1 modes at n.
    adjacency, deg, _, labels = build_laplacian()
    check((adjacency, deg, labels) == (A, degree, zone), "mismatched spectrum carrier")
    spec = {0:1, n:len(sizes)-1, **{d:m-1 for d,m in degrees.items()}}
    check(sum(spec.values()) == n and sum(k*v for k,v in spec.items()) == sum(degree), "multiplicities")
    return {"carrier dim":str(n), "degrees":"{" + ",".join(map(str, sorted(degrees, reverse=True))) + "}",
            "2|E|":str(sum(degree)), "trace(A^2)":str(trace), "commutant dim":str(dim),
            "isotypic multiplicities":str(mult).replace(" ", ""),
            "Laplacian spectrum":str(dict(sorted(spec.items()))).replace(" ", "")}


def valid(records, expected):
    return (len(records) == len(expected) and all(r["is_literal"] == "no" and r["provenance_chain"]
            and r["source"] and r["value"] == expected.get(r["output"]) for r in records)
            and {r["output"] for r in records} == set(expected))


if __name__ == "__main__":
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compute the expected fields from the input graph.")
    table = rows(DATA / "self_reading_output_provenance.csv")
    expected = compute()
    check(valid(table, expected), "raw outputs disagree")
    src = lean("D0.SelfReading.SelfReadingNoStipulation")
    check("commutantDim = (Finset.univ.image pairClass).card := rfl" in src, "pair definition")
    meta = json.loads((DATA / "self_reading_no_stipulated_output.json").read_text(encoding="utf-8"))
    check(meta["stipulated_outputs"] == 0 and meta["all_outputs_have_provenance"] is True, "output flags")
    for r in table:
        for change in (dict(value="0"), dict(is_literal="yes")):
            check(not valid([dict(v, **change) if v is r else v for v in table], expected), "mutation accepted")
    print("FAIL_STIPULATED_OUTPUT_REJECTED")
    print("PASS_RAW_SELF_READING_NO_STIPULATED_OUTPUT")
