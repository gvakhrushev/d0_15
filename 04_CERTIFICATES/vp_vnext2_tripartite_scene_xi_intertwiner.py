#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import F, average, check, counts, degree, edges, lift, step, vertex_step


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    g = [int(d == 22) for d in degree]
    weights = [F(1, degree[u]) for u, v in edges]
    same_edges = step(lift(g), False)
    p = vertex_step(g)
    check(average(same_edges) == p, "uniform incoming edges")
    check(average(same_edges, weights)[0] == F(243, 529) != p[0], "changed conditional law")
    check(average(step(lift(g), True), weights) == p, "all-walks control")
    print("FAIL_DIMENSION_ONLY_REJECTED  Same input space, two invariant edge measures.")
    print("PASS_SAME_RULE_DIFFERENT_COMPRESSION  11/24 versus 243/529.")
    print("PASS_VNEXT2_TRIPARTITE_SCENE_XI_INTERTWINER")


if __name__ == "__main__":
    main()
