#!/usr/bin/env python3
"""D0-FOURCOLOR-HORIZON-CAPACITY-001. Compare a complete graph and the scene."""
from itertools import combinations, product

from vp_g_a2_einstein_obstruction import N, scene_edges, zone_of


def proper(colors, edges):
    return all(colors[i] != colors[j] for i, j in edges)


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    k4 = list(combinations(range(4), 2))
    assert proper(range(4), k4)
    assert not any(proper(c, k4) for c in product(range(3), repeat=4))
    colors = [zone_of(i) for i in range(N)]
    edges = set(scene_edges())
    assert len(set(colors)) == 3 and proper(colors, edges)
    assert set(combinations((0, 9, 20), 2)) <= edges
    assert 2**2 == 4  # two bits identify any one of four colors
    print("K4 needs four colors. The scene needs three. No entropy coefficient follows.")
    print("PASS_FOURCOLOR_HORIZON_CAPACITY")


if __name__ == "__main__":
    main()
