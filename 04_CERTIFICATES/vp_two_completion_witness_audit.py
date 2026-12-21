#!/usr/bin/env python3
"""Replay the four comparisons. Each has its own preserved data and observable."""
from itertools import product
from sympy import Rational, simplify

from golden_arithmetic import powphi
from scene_history import check, counts
from vp_lepton_raw_graph_coefficient_nogo import A, B, cover_class
from vp_logdet_window_scale_owner import LOWER, UPPER
from vp_phason_thawing import archive
from vp_postcore_e1_representation_extension import grading_counts
from vp_raw_self_reading_actual_aut_group import invariants
from vp_raw_self_reading_functor_naturality import DATA, rows, valid


def compare():
    sizes, _, dim, trace = invariants()
    check((sum(sizes), dim, trace) == (33,12,718), "graph input")
    check(set(grading_counts().values()) == {8,12}, "signature")
    w, b = counts()
    check(w-b == trace, "reversals")
    roles = ((LOWER, UPPER), (UPPER, LOWER))
    ticks = (archive(1), powphi(0))
    check(all(simplify(a*b) == Rational(359,160) for a,b in roles), "window product")
    options = {(simplify(a/b), t) for (a,b),t in product(roles,ticks)}
    check(len(options) == 4 and ticks[0] == powphi(-1), "two roles and two clocks")
    cycle = cover_class()
    check(A[3] != B[3] and {Rational(1,n) for n in cycle} == {Rational(1,4),Rational(1,3)},
          "labelled examples and orbit exponents")
    return {"E1", "E2", "E3", "E4"}


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the named graph, window and cover.")
    print("PASS_DISPUTED_DIFFER", sorted(compare()))
    table = rows(DATA / "self_reading_functor_candidates.csv")
    check(valid(table), "functor requirements")
    for item in ("S0 extends to total functor", "graph counts from the adjacency"):
        replacement = "proved" if item.startswith("S0") else "disputed"
        check(not valid([dict(r, status=replacement) if r["condition"] == item else r for r in table]),
              "accepted incorrect scope")
    print("FAIL_OUTCOME_A_REJECTED  functor construction is separate")
    print("FAIL_FORCED_AS_DISPUTED_REJECTED  graph counts are computed")
    print("PASS_TWO_COMPLETION_WITNESS_AUDIT")


if __name__ == "__main__":
    main()
