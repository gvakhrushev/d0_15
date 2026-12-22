#!/usr/bin/env python3
"""D0-CONNES-DISTANCE-GEODESIC-001. Unit graphs and one edge-block Dirac operator.

On the two copies of the endpoints of each edge, D swaps the entries and f
acts diagonally. The commutator is skew with squared norm (f(i)-f(j))**2.
The direct sum has norm equal to the maximum over edges. Telescoping on a
shortest path gives the upper bound and distance from a vertex attains it.
This representation has no clock or dynamics. See Book 07 §07.26.
"""

from collections import deque
from itertools import combinations
from random import Random


def distances(n, edges):
    adj = [[] for _ in range(n)]
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    for start in range(n):
        row = [None]*n
        row[start] = 0
        queue = deque([start])
        while queue:
            i = queue.popleft()
            for j in adj[i]:
                if row[j] is None:
                    row[j] = row[i]+1
                    queue.append(j)
        if None in row:
            raise ValueError("The test needs a connected graph.")
        yield row


def norm_squared(values, edges, scale=1):
    """Compute (D f - f D)^T (D f - f D) blockwise, in exact arithmetic."""
    maximum = 0
    for i, j in edges:
        a, b = values[i], values[j]
        # D = [[0,scale],[scale,0]]. The two diagonal entries vanish.
        upper = scale*b - a*scale
        lower = scale*a - b*scale
        assert upper == -lower
        maximum = max(maximum, upper**2, lower**2)
    return maximum


def path_edges(n):
    return [(i, i+1) for i in range(n-1)]


def tripartite(a, b, c):
    zones = [0]*a + [1]*b + [2]*c
    return [(i, j) for i, j in combinations(range(len(zones)), 2) if zones[i] != zones[j]]


def check(n, edges):
    d = list(distances(n, edges))
    for p, fp in enumerate(d):
        assert norm_squared(fp, edges) == 1
        assert norm_squared(fp, edges, scale=2) == 4
        for q in range(n):
            assert abs(fp[p]-fp[q]) == d[p][q] == d[q][p]
    # Lower envelopes of distance functions plus offsets are 1-Lipschitz.
    rng = Random(20260615)
    for _ in range(400):
        offsets = [rng.randrange(-10, 11) for _ in range(n)]
        f = [min(u+h for u, h in zip(row, offsets)) for row in d]
        assert norm_squared(f, edges) <= 1
        assert all(abs(f[i]-f[j]) <= d[i][j] for i, j in combinations(range(n), 2))
    print(f"PASS_CONNES_EQ_GEODESIC  vertices={n}, edges={len(edges)}")


def main():
    if not __debug__:
        raise RuntimeError("Run this certificate with assertions enabled.")
    check(5, path_edges(5))
    check(5, path_edges(5) + [(4, 0)])
    check(7, tripartite(2, 2, 3))
    scene = tripartite(9, 11, 13)
    assert len(scene) == 359
    check(33, scene)
    assert norm_squared([0, 2, 0, 0, 0], path_edges(5)) == 4
    print("PASS_CONNES_DISTANCE_GEODESIC")


if __name__ == "__main__":
    main()
