#!/usr/bin/env python3
"""Classify subsets of registered histories modulo permutations of the labels."""
from itertools import combinations, permutations


def supports(budget):
    return [frozenset(s) for n in range(budget+1)
            for s in combinations(range(budget), n)]


def orbit(s, budget):
    return {frozenset(p[i] for i in s) for p in permutations(range(budget))}


def main():
    for budget in range(5):
        all_sets = supports(budget)
        classes = {frozenset(orbit(s, budget)) for s in all_sets}
        if len(all_sets) != 2**budget or len(classes) != budget+1:
            raise AssertionError(f"unexpected count at budget {budget}")
        for s in all_sets:
            if orbit(s, budget) != {t for t in all_sets if len(t) == len(s)}:
                raise AssertionError("arity and orbit differ")
        if any(len(s) > budget for s in all_sets):
            raise AssertionError("support exceeds budget")
    if len(supports(2)) == 3 or len({len(s) for s in supports(3)}) == 3:
        raise AssertionError("label or budget mutation missed")
    print("At budget two there are four labelled supports and three orbits.")
    print("PASS_INDEPENDENT_DETECTION_REPAIR_GRAMMAR")


if __name__ == "__main__":
    main()
