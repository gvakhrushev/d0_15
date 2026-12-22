#!/usr/bin/env python3
"""D0-CONNES-GRAPH-DISTANCE-OWNER-001. Enumerate the integer unit ball.

The metric in Book 07 §07.26 uses a direct sum of edge swaps. Check that
specific commutator independently using full matrices for the four-vertex
examples. Compare with the vertex adjacency operator, which differs already
on a three-vertex path. Neither construction specifies propagation in time.
"""
from itertools import combinations, product

import numpy as np

from vp_connes_distance_geodesic import distances, norm_squared, path_edges


def check(edges):
    d = list(distances(4, edges))
    diameter = max(map(max, d))
    indices = np.asarray(edges).ravel()
    swap = np.kron(np.eye(len(edges), dtype=int), [[0, 1], [1, 0]])
    admissible = []
    for tail in product(range(-diameter, diameter+1), repeat=3):
        f = (0, *tail)
        diagonal = np.diag(np.asarray(f)[indices])
        comm = swap @ diagonal - diagonal @ swap
        square = comm.T @ comm
        assert np.array_equal(square, np.diag(square.diagonal()))
        assert square.max() == norm_squared(f, edges)
        if square.max() <= 1:
            admissible.append(f)
    for i, j in combinations(range(4), 2):
        assert max(abs(f[i]-f[j]) for f in admissible) == d[i][j]
    print(f"PASS_CONNES_EQ_GEODESIC  edges={len(edges)}, normalized integer functions={len(admissible)}")


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    check(path_edges(4))
    check(path_edges(4) + [(3, 0)])
    # The same f has norm one for edge blocks and sqrt(2) for adjacency.
    adjacency = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]])
    f = np.diag([0, 1, 2])
    comm = adjacency @ f - f @ adjacency
    assert np.array_equal(comm.T @ comm, [[1, 0, -1], [0, 2, 0], [-1, 0, 1]])
    assert norm_squared(f.diagonal(), path_edges(3)) == 1
    print("PASS_CONNES_GRAPH_DISTANCE_OWNER")


if __name__ == "__main__":
    main()
