#!/usr/bin/env python3
"""D0-LEPTON-BRANCH-ROW-MINIMAL-EXTENSION-001. Placements and row data."""

from collections import Counter
from fractions import Fraction
from itertools import permutations

from vp_lepton_raw_graph_coefficient_nogo import A, B, cycles, order_twelve


def main():
    order12 = order_twelve(permutations(range(7)))
    placements = Counter()
    for p in order12:
        small, large = cycles(p)
        if (len(small), len(large)) != (3, 4):
            raise ArithmeticError("wrong cycle type")
        placements[large] += 1
    if len(placements) != 35 or set(placements.values()) != {12}:
        raise ArithmeticError("expected 35 placements with 12 orientations each")
    marked = [count for placement, count in placements.items() if 0 in placement]
    if len(marked) != 20 or sum(marked) != 240:
        raise ArithmeticError("point membership leaves multiple placements")

    c = (1, 2, 3, 0, 6, 4, 5)
    if not {A, B, c} <= set(order12) or A == c or cycles(A) != cycles(c):
        raise ArithmeticError("even full orbit placement leaves distinct permutations")
    if 0 not in cycles(A)[1] or 0 in cycles(B)[1]:
        raise ArithmeticError("point zero should separate A from B")

    # The extra constant and the ranks-to-exponents rule are supplied.
    ranks = (1, 4, 3)
    exponents = (0, Fraction(1, 4), Fraction(1, 3))
    assignments = list(permutations(exponents))
    matching = [row for row in assignments if all(
        exp == (0 if rank == 1 else Fraction(1, rank)) for rank, exp in zip(ranks, row))]
    if len(assignments) != 6 or matching != [exponents]:
        raise ArithmeticError("assignment under the given rule")
    print("PASS_BRANCH_ROW_MINIMAL_EXTENSION 420 permutations, 35 placements, 20 marked. "
          "The supplied three-block rule selects one exponent assignment.")


if __name__ == "__main__":
    main()
