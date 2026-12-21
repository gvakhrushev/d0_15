#!/usr/bin/env python3
"""D0-P-INVARIANT-MINIMAL-001. Finite controls for fixed versus stable algebras."""
from itertools import permutations, product

from bridge_invariant_generation_check import (
    orbits_from_generators, rank, route_C_orbit_average, scene, within_zone_generators,
    zone_blocks,
)


def check_labellings(sizes):
    # For all n ≥ 2 an invariant bijection would give the same label to
    # points 0 and 1. See Foundation/CanonicalSelectorNoGo.lean.
    for size in sizes:
        swap = [1, 0, *range(2, size)]
        if sorted(swap) != list(range(size)) or swap[0] == 0:
            raise ValueError("transposition witness")
    for n in range(1, 5):
        bijections = list(permutations(range(n)))
        fixed = 0
        for b in bijections:
            orbit = {tuple(b[i] for i in p) for p in bijections}
            if orbit != set(bijections) or len(orbit) != len(bijections):
                raise ValueError(("regular action on labellings", n))
            fixed += orbit == {b}
        if fixed != int(n == 1):
            raise ValueError(("fixed labellings", n, fixed))


def check_algebras():
    sizes = 9, 11, 13
    zone, adjacency = scene(sizes)
    n = len(zone)
    gens = within_zone_generators(zone)
    average, basis, orbits = route_C_orbit_average(gens, n)
    if n != 33 or len(gens) != 30 or orbits != zone_blocks(zone):
        raise ValueError("generator orbits")
    if rank(average) != 3 or rank(basis) != 3 or any(sum(row) != 1 for row in average):
        raise ValueError("orbit average")
    degree = list(map(sum, adjacency))
    if set(degree) != {20, 22, 24}:
        raise ValueError("degree fibres")

    def fixed(f):
        return all(f[g[i]] == f[i] for g in gens for i in range(n))

    # Checking all basis products suffices by bilinearity.
    one = [1]*n
    powers = [one, degree, [x*x for x in degree]]
    if rank([one, one]) != 1 or rank(powers[:2]) != 2 or rank(powers) != 3:
        raise ValueError("independent degree powers")
    if rank(basis + powers) != 3 or not all(map(fixed, powers)):
        raise ValueError("degree and orbit spans")
    for f, g in product(basis, repeat=2):
        if not fixed([a+b for a, b in zip(f, g)]) or not fixed([a*b for a, b in zip(f, g)]):
            raise ValueError("class-function algebra")

    def separates(labels):
        return all(labels[i] != labels[j] or degree[i] == degree[j]
                   for i, j in product(range(n), repeat=2))

    # All five partitions of the three orbits. A coarser partition loses
    # some degree distinction. This is the fixed-function case.
    partitions = [(0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2)]
    survivors = [code for code in partitions if separates([code[z] for z in zone])]
    if survivors != [(0, 1, 2)] or separates(one):
        raise ValueError("separation is required")

    # A setwise stable algebra can separate individual vertices within a part.
    # Splitting any combination of the three parts gives eight stable examples.
    dimensions = set()
    for split in product((False, True), repeat=3):
        labels = [(z, i if split[z] else -1) for i, z in enumerate(zone)]
        classes = {frozenset(block) for block in zone_blocks(labels)}
        if not separates(labels) or fixed(labels) != (not any(split)):
            raise ValueError(("pointwise invariance", split))
        for g in gens:
            if {frozenset(g[i] for i in block) for block in classes} != classes:
                raise ValueError(("stability", split))
        dimensions.add(len(classes))
    if dimensions != {3, 11, 13, 15, 21, 23, 25, 33}:
        raise ValueError("stable refinement dimensions")

    marked = [int(i == 0) for i in range(n)]
    stabilizer = [g for g in gens if g[0] == 0]
    if fixed(marked) or [len(o) for o in orbits_from_generators(stabilizer, n)] != [1, 8, 11, 13]:
        raise ValueError("a marked vertex changes the orbit partition")
    check_labellings(sizes)
    print("Three generator orbits. The degree span has dimension three.")
    print("Larger stable algebras contain functions moved by a generator.")
    print("PASS_SELECTOR_MINIMAL")


if __name__ == "__main__":
    check_algebras()
