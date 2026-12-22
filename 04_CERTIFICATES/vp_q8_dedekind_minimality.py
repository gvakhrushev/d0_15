#!/usr/bin/env python3
"""D0-Q8-DEDEKIND-MINIMALITY-001. Subgroup counts for four explicit groups.

Book 01 §01.7.1A gives the general conditional proof using a common square.
Here we check the counts and the two hypotheses independently. In particular,
the cyclic group of order eight meets normality but fails the order test.
"""
from itertools import combinations, permutations, product

from vp_omega8_center_collapse import ONE, Q8, check_center, qmul


def subgroups(elements, mul, identity, expected):
    group = frozenset(elements)
    if identity not in group or any(mul(a, b) not in group for a, b in product(group, repeat=2)):
        raise AssertionError("Closure or identity missing")
    if any(mul(identity, x) != x or mul(x, identity) != x for x in group):
        raise AssertionError("Invalid identity")
    if any(mul(mul(x, y), z) != mul(x, mul(y, z)) for x, y, z in product(group, repeat=3)):
        raise AssertionError("Associativity failed")
    inv = {x: y for x, y in product(group, repeat=2) if mul(x, y) == mul(y, x) == identity}
    if inv.keys() != group:
        raise AssertionError("Missing inverse")
    # Exhaust every subset containing the identity, with no generator bound.
    subs = []
    for size in range(len(group)):
        for rest in combinations(group - {identity}, size):
            h = frozenset(rest) | {identity}
            if all(inv[x] in h for x in h) and all(mul(x, y) in h for x, y in product(h, repeat=2)):
                subs.append(h)
    nonnormal = sum(any(mul(mul(g, x), inv[g]) not in h for x in h for g in group) for h in subs)
    records_order = any(mul(x, y) != mul(y, x) for x, y in product(group, repeat=2))
    observed = len(group), len(subs), nonnormal, records_order
    if observed != expected:
        raise AssertionError((observed, expected))
    return [h for h in subs if h != group]


def compose(p, q):
    return tuple(p[i] for i in q)


def main():
    square = [tuple((a + b*i) % 4 for i in range(4)) for a in range(4) for b in (-1, 1)]
    subgroups(permutations(range(3)), compose, (0, 1, 2), (6, 6, 3, True))
    subgroups(square, compose, (0, 1, 2, 3), (8, 10, 4, True))
    subgroups(range(8), lambda x, y: (x+y) % 8, 0, (8, 4, 0, False))
    proper = subgroups(Q8, qmul, ONE, (8, 6, 0, True))
    maximal = [h for h in proper if not any(h < other for other in proper)]
    if sorted(map(len, maximal)) != [4, 4, 4] or frozenset.intersection(*maximal) != check_center():
        raise AssertionError("The intersection of the maximal subgroups must equal the centre")
    print("Non-normal subgroups S3=3, D4=4, C8=0, Q8=0")
    print("PASS_Q8_DEDEKIND_MINIMALITY")


if __name__ == "__main__":
    main()
