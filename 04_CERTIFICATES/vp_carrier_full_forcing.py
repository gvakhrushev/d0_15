#!/usr/bin/env python3
"""Book 01 §01.8. Distinguish site loops from edges within one block."""
from fractions import Fraction
from itertools import combinations, product


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def lucas(n):
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def invariant_relations():
    # On three pairs, the full product group independently swaps each pair.
    sites = list(product(range(3), range(2)))
    group = list(product(range(2), repeat=3))

    def move(s, g):
        i, bit = s
        return i, bit ^ g[i]

    def orbit(x, y):
        return frozenset((move(x, g), move(y, g)) for g in group)

    ordered = {orbit(x, y) for x, y in product(sites, repeat=2)}
    check(len(group) == 8 and len(ordered) == 12, "ordered pair orbits")
    units = {orbit(x, y) | orbit(y, x) for x, y in combinations(sites, 2)}
    check(len(units) == 6, "six unordered nonloop orbits")
    for choice in product((False, True), repeat=len(units)):
        relation = set().union(*(s for s, keep in zip(units, choice) if keep))
        table = {}
        for x, y in product(sites, repeat=2):
            if x == y:
                check((x, y) not in relation, "site loop")
                continue
            value = (x, y) in relation
            key = tuple(sorted((x[0], y[0])))
            check(table.setdefault(key, value) == value, "nonconstant block")
        yield table


def main():
    check(len(set(product((0, 1), repeat=2))) == 4, "two binary coordinates")
    cases = list(invariant_relations())
    cross = [t for t in cases if all(t[i, j] for i, j in combinations(range(3), 2))]
    complete = [t for t in cross if all(not t[i, i] for i in range(3))]
    check((len(cases), len(cross), len(complete)) == (64, 8, 1), "block hypotheses")
    check(any(all(t.values()) for t in cross), "site looplessness allows the complete graph")

    ladder = tuple(4 + 5 + 2 * j for j in range(3))
    check(ladder == (9, 11, 13) and sum(ladder) == 33, "three supplied steps")
    edges = sum(a * b for a, b in combinations(ladder, 2))
    check(edges == 359 and 9 * 11 + 9 * 15 + 11 * 15 != edges, "edge count")
    t = ((0, 1), (1, -1))
    check(sum(t[i][j] * t[j][i] for i, j in product(range(2), repeat=2)) == 3,
          "trace of the square")

    ratios = {n: Fraction(lucas(n), 9 * n) for n in range(1, 18)}
    check([next(n for n, ratio in ratios.items() if ratio > b) for b in (1, 10)] == [10, 15],
          "different budgets in Book 04 §04.4.1")
    check((lucas(13), lucas(15)) == (521, 1364), "Lucas values")
    check(all(ratios[n] < ratios[n + 1] for n in range(13, 17)), "Lucas ratios")
    print("PASS_CARRIER_FULL_FORCING  64 invariant graphs, 8 cross-complete, 1 without internal edges")


if __name__ == "__main__":
    main()
