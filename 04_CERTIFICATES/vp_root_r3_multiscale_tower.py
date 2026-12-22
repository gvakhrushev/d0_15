#!/usr/bin/env python3
"""D0-SCENE-NATIVE-MULTISCALE-TOWER-NOGO-001. Full graph, unweighted adjacency."""
from fractions import Fraction as F

from golden_arithmetic import positive, powphi


def scene():
    labels = [0]*9 + [1]*11 + [2]*13
    return [{j for j, other in enumerate(labels) if label != other} for label in labels]


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    graph = scene()
    degrees = list(map(len, graph))
    mean = F(sum(degrees), len(graph))
    a, b = powphi(3)
    assert mean == F(718, 33) and mean > 21
    assert positive((mean-a, -b))
    print(f"PASS_RAYLEIGH  full adjacency, constant-vector quotient={mean} > phi^3")
    # This induced two-vertex graph has spectral radius 1.
    pair = {0, 9}
    assert all(graph[i] & pair == pair - {i} for i in pair)
    assert positive((a-1, b))
    print("PASS_RESTRICTION_CONTROL  a principal restriction can lose the bound")
    assert sum(d*d for d in degrees) == 15708
    assert sum(d*(d-1) for d in degrees) == 14990
    print("PASS_ROOT_R3_MULTISCALE_TOWER")


if __name__ == "__main__":
    main()
