#!/usr/bin/env python3
"""Check the two embeddings and the rank witness. The general models are in Lean."""
from itertools import permutations, product
from math import perm
from sympy import Matrix

from vp_m1_repair_observational_quotient import quotient_classes


def injection_exists(domain, target):
    return next(permutations(target, len(domain)), None) is not None


def main():
    classes = tuple(quotient_classes())
    if len(classes) != 3:
        raise AssertionError("the specified classification should have three kinds")
    for k in range(1, 7):
        zones = range(k)
        # Independently enumerate all assignments of the kinds to labelled zones.
        images = sum(len(set(f)) == len(classes) for f in product(zones, repeat=len(classes)))
        if images != perm(k, len(classes)) or bool(images) != (k >= 3):
            raise AssertionError("lower embedding")
        lower = injection_exists(classes, zones)
        upper = injection_exists(zones, classes)
        if lower != bool(images) or upper != (k <= 3) or (lower and upper) != (k == 3):
            raise AssertionError(f"incorrect two-sided test for {k} zones")
    glued = {"reading": 0, "history": 1, "op_pair": 1}
    if set(glued) != set(classes) or len(set(glued.values())) != 2:
        raise AssertionError("expected a collision after removing injectivity")
    hollow = Matrix.ones(4) - Matrix.eye(4)
    broken = hollow.copy()
    broken[3, :] = broken[2, :]
    if hollow.rank() != 4 or broken.rank() != 3:
        raise AssertionError("rank or duplicate-row control")
    print("Two zones admit only the upper injection. Four admit only the lower.")
    print("PASS_M1_CASCADE_SCENE_NOGO")


if __name__ == "__main__":
    main()
