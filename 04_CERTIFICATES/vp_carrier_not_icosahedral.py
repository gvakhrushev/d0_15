#!/usr/bin/env python3
"""D0-CARRIER-NOT-ICOSAHEDRAL-001. Distinguish vertices from zone labels."""
from itertools import combinations, permutations, product


def size_preserving_perms(sizes):
    return sum(tuple(sizes[i] for i in p) == sizes for p in permutations(range(len(sizes))))


def main():
    sizes = (9, 11, 13)
    zone = tuple(i for i, n in enumerate(sizes) for _ in range(n))
    vertices = range(len(zone))
    if (size_preserving_perms(sizes), size_preserving_perms((7, 7, 7))) != (1, 6):
        raise ArithmeticError("wrong permutation count on three labels")

    # A5 on the first five vertices, fixing all others. Check every product
    # and all vertex pairs, including nonedges. Every label remains fixed.
    def even(p):
        return sum(a > b for a, b in combinations(p, 2)) % 2 == 0

    actions = {p + tuple(vertices[5:]) for p in permutations(range(5)) if even(p)}
    if len(actions) != 60 or len(zone) != 33:
        raise ArithmeticError("extension must be faithful on 33 vertices")
    for p, q in product(actions, repeat=2):
        if tuple(p[j] for j in q) not in actions:
            raise ArithmeticError("not closed under composition")
    for p in actions:
        if tuple(zone[i] for i in p) != zone:
            raise ArithmeticError("action moved a zone")
        for i, j in combinations(vertices, 2):
            if (zone[p[i]] != zone[p[j]]) != (zone[i] != zone[j]):
                raise ArithmeticError("adjacency changed")
    print("PASS_CARRIER_NOT_ICOSAHEDRAL on zone labels only (60 > 6 >= 1)")
    print("PASS faithful A5 on vertices, trivial action on labels")


if __name__ == "__main__":
    main()
