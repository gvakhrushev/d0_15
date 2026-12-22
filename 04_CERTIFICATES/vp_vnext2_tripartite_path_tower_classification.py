#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import check, counts, edges, rows, vertices


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    difference = sum(len(a)-len(b) for a,b in zip(rows(True), rows(False)))
    check(difference == len(edges) == 2*359, "backtracking count")
    check(len(vertices) != len(edges), "state dimension")
    print("PASS_FIRST_DISAGREEMENT  15708 - 14990 = 718.")
    check(all((v,u) in edges for u,v in edges), "missing reverse orientation")
    print("FAIL_CHOSEN_ORIENTATION_REJECTED  Every reverse edge is present.")
    print("FAIL_NB_AS_PHYSICAL_REJECTED  The two counting rules give different totals.")
    print("PASS_VNEXT2_TRIPARTITE_PATH_TOWER_CLASSIFICATION")


if __name__ == "__main__":
    main()
