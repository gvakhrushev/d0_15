#!/usr/bin/env python3
"""Scope of the D0 toral obstruction. The partition itself is still open."""

from vp_toral_integral_conjugacy import C, M, conjugate, require
from vp_toral_lucas_periodic_seed import act, seed


def adjacency(a):
    return a.is_square and all(x.is_integer and x >= 0 for x in a)


def main():
    c = conjugate(C)
    require(c == -M and not adjacency(c), "negative entry lost")
    require(adjacency(M) and not adjacency(M/2), "transition counts")
    points = seed()
    image = frozenset(map(act, points))
    require(image == points and len(points) == 3, "unordered orbit")
    # An equivariant choice from this invariant set would be fixed by T.
    require(all(act(x) != x for x in points), "a fixed mark exists")
    require(act((0, 0)) == (0, 0), "fixed singleton control")
    print("PASS_TORAL_CANONICAL_MARKOV_PARTITION_NOGO  negative sign, no equivariant mark")
    print("OPEN  derive rectangles, coding and boundary identifications")


if __name__ == "__main__":
    main()
