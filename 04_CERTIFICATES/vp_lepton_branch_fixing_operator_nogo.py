#!/usr/bin/env python3
"""D0-LEPTON-BRANCH-FIXING-OPERATOR-OWNER-001. A counting obstruction."""

from itertools import product

from vp_lepton_raw_graph_coefficient_nogo import A, cycles


def image_counts(source, target):
    return [len(set(f)) for f in product(range(target), repeat=source)]


def main():
    blocks = cycles(A)
    if tuple(map(len, blocks)) != (3, 4) or any(A[i] == i for i in range(len(A))):
        raise ArithmeticError("two orbits and no fixed point required")
    # No fixed point on the set does not rule out fixed vectors in its linear span.
    for block in blocks:
        v = [int(i in block) for i in range(len(A))]
        if v != [v[j] for j in A]:
            raise ArithmeticError("orbit indicator should be invariant")

    branches, labels = len(blocks), 3
    if labels in image_counts(branches, labels) or labels in image_counts(labels, branches):
        raise ArithmeticError("a two-element set cannot encode three distinct labels")
    if image_counts(3, 3).count(3) != 6 or image_counts(3, 2).count(2) != 6:
        raise ArithmeticError("positive injection or surjection control")
    print("PASS_LEPTON_BRANCH_FIXING_OPERATOR_NOGO two orbits for three given labels")


if __name__ == "__main__":
    main()
