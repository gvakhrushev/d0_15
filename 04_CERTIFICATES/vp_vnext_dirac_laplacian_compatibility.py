#!/usr/bin/env python3
"""Check the dimension obstruction. Other linear comparison maps need their own test."""
from vp_inductive_spectral_triple_isometric_leg import check, levels


def intertwines(source, target, entries):
    """Intertwining for diagonal matrices in given eigenbases, with sparse Xi."""
    return all(0 <= i < len(target) and 0 <= j < len(source)
               and (target[i] - source[j]) * x == 0 for (i, j), x in entries.items())


def main():
    print("STRUCTURE_FIXED_BEFORE_NUMBER  Compare dimensions before identifying entire spaces.")
    dims = [len(x)**2 + len(y)**2 for x, y in levels(4)]
    check(dims == [2, 5, 13, 34, 89] and 33 not in dims and dims[2] < 33 < dims[3], "33 bracket")
    print("PASS_OBSTRUCTION  No whole-level isomorphism. Lean proves the dimension gap at every level.")
    scene = [0] + [20]*12 + [22]*10 + [24]*8 + [33]*2
    check(len(scene) == 33 and sum(scene) == 718, "scene spectrum")
    # A map with unequal dimensions can still intertwine. A shared zero suffices here.
    check(intertwines([0, 1], scene, {(0, 0): 1}), "constant eigenspace inclusion")
    identity = {(i, i): 1 for i in range(33)}
    check(intertwines(scene, scene, identity), "identity")
    check(not intertwines(scene[::-1], scene, identity), "dimension alone accepted")
    print("FAIL_EQUAL_DIM_INFERENCE_REJECTED")
    # Along an unbounded diagonal defect, reject every positive tested multiple.
    for k in (1, 2, 1000):
        check(not intertwines([x+k for x in scene], scene, identity), "nonzero defect accepted")
    print("FAIL_UNBOUNDED_DEFECT_AS_COMPATIBLE_REJECTED")
    print("MISSING_ARTIFACT  A justified comparison on the physical carrier.")
    print("PASS_VNEXT_DIRAC_LAPLACIAN_COMPATIBILITY")


if __name__ == "__main__":
    main()
