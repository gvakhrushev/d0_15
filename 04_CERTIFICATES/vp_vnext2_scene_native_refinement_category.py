#!/usr/bin/env python3
"""Book 02 §02.15.4. Finite test on the given directed edges."""
from scene_history import check, counts, edges, rows, vertices, zone


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Use the same K(9,11,13) edges for both rules.")
    counts()
    index = {e:i for i,e in enumerate(edges)}
    # Adjacent transpositions within each part generate the relabeling group.
    for i in vertices:
        if i+1 == len(zone) or zone[i] != zone[i+1]:
            continue
        swap = {i:i+1, i+1:i}
        perm = [index[swap.get(u,u), swap.get(v,v)] for u,v in edges]
        for rule in (True, False):
            transfer = rows(rule)
            for j, successors in enumerate(transfer):
                check({perm[k] for k in successors} == set(transfer[perm[j]]), "relabeling")
    print("PASS_FAMILIES_DIFFER  Both rules commute with all generators.")
    print("PASS_VERTEX_VS_EDGE  33 versus 718 states.")
    check(rows(True) != rows(False), "empty control")
    print("FAIL_ALLWALKS_BY_CONVENIENCE_REJECTED  Equivariance alone admits both.")
    # Exhibit a third invariant local filter. This is a control against exhaustiveness.
    third = {j for j in rows(True)[0] if zone[edges[j][1]] != zone[edges[0][0]]}
    check(0 < len(third) < len(rows(False)[0]), "third invariant filter")
    print("FAIL_PARTIAL_LIST_AS_EXHAUSTIVE_REJECTED")
    print("PASS_VNEXT2_SCENE_NATIVE_REFINEMENT_CATEGORY")


if __name__ == "__main__":
    main()
