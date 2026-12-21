#!/usr/bin/env python3
"""Rank of the oriented vertex incidence via a spanning forest.

Every accepted row adds an independent difference. Rejected rows telescope
along the forest. The full CAR square is checked separately on the same
translations by vp_archive_car_dirac_square.py.
"""

from itertools import product

from vp_archive_car_relations import FOCK_DIM, ROLES


def incidence(side, disabled=None):
    sites = list(product(range(side), repeat=len(ROLES)))
    parent = {x: x for x in sites}

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    rank = edges = 0
    for x in sites:
        for r in ROLES:
            # The control zeroes one derivative without deleting its row.
            edges += 1
            if r == disabled:
                continue
            y = x[:r] + ((x[r]+1) % side,) + x[r+1:]
            a, b = root(x), root(y)
            if a != b:
                parent[a] = b
                rank += 1
    components = len({root(x) for x in sites})
    if len(sites) - rank != components:
        raise AssertionError("rank-nullity mismatch")
    return len(sites) + edges - 2*rank, components * FOCK_DIM


def main():
    for side in (2, 3, 4, 5, 8):
        truncated, full = incidence(side)
        if truncated != 3*side**4 + 2 or full != 16 or truncated <= full:
            raise AssertionError((side, truncated, full))
        broken = incidence(side, disabled=0)
        if broken != (truncated + 2*(side-1), side*full):
            raise AssertionError("disconnected slices went undetected")
        print(f"L={side} incidence kernel={truncated} full constant sections={full}")
    print("PASS_ARCHIVE_HODGE_ZERO_MODE_POLLUTION")


if __name__ == "__main__":
    main()
