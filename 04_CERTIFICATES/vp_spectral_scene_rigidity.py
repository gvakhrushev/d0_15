#!/usr/bin/env python3
"""Exact finite controls for the Lean spectral scene recognition theorem.

The strongest universal proof is D0.Synthesis.DenseOperatorSceneRigidity. This independent
integer-arithmetic certificate exhausts all labelled simple graphs through six
vertices, checks the scene under relabelling, and supplies a 33-vertex rival
with the same second and third moments but higher rank. It does not use data
fitting or floating-point eigenvalue thresholds.
"""
from __future__ import annotations

import argparse
import itertools
import math
import random


def rank(matrix: list[list[int]]) -> int:
    """Exact rational rank by fraction-free elimination and row gcd reduction."""
    a = [row[:] for row in matrix]
    r = 0
    for c in range(len(a)):
        pivot = next((i for i in range(r, len(a)) if a[i][c]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        for i in range(r + 1, len(a)):
            if a[i][c]:
                p, q = a[r][c], a[i][c]
                a[i] = [p*x - q*y for x, y in zip(a[i], a[r])]
                divisor = math.gcd(*a[i])
                if divisor:
                    a[i] = [x // divisor for x in a[i]]
        r += 1
    return r


def tripartite(sizes: tuple[int, int, int]) -> list[list[int]]:
    labels = [i for i, count in enumerate(sizes) for _ in range(count)]
    return [[int(i != j) for j in labels] for i in labels]


def moments(a: list[list[int]]) -> tuple[int, int]:
    n = len(a)
    return (
        sum(a[i][j] * a[j][i] for i in range(n) for j in range(n)),
        sum(a[i][j] * a[j][k] * a[k][i]
            for i in range(n) for j in range(n) for k in range(n)),
    )


def check_scene(a, triangle, sizes):
    """Reconstruct every adjacency from the three anchor columns."""
    if not all(a[i][j] == int(i != j) for i in triangle for j in triangle):
        raise ValueError("invalid triangle")
    labels = []
    for row in a:
        profile = [row[i] for i in triangle]
        if sorted(profile) != [0, 1, 1]:
            raise ValueError(f"bad profile {profile}")
        labels.append(profile.index(0))
    if a != [[int(i != j) for j in labels] for i in labels]:
        raise ValueError("different adjacency")
    if sizes and sorted(labels.count(i) for i in range(3)) != sorted(sizes):
        raise ValueError("different part sizes")


def exhaustive_small_graphs():
    tested = recognized = 0
    for n in range(1, 7):
        pairs = list(itertools.combinations(range(n), 2))
        triangles = list(itertools.combinations(range(n), 3))
        count = 0
        for mask in range(1 << len(pairs)):
            a = [[0] * n for _ in range(n)]
            for bit, (i, j) in enumerate(pairs):
                a[i][j] = a[j][i] = (mask >> bit) & 1
            tested += 1
            if not all(map(any, a)):
                continue
            triangle = next(((i, j, k) for i, j, k in triangles
                             if a[i][j] and a[j][k] and a[k][i]), None)
            if triangle and rank(a) <= 3:
                check_scene(a, triangle, None)
                count += 1
        # Exactly one graph for each partition into three nonempty parts.
        if count != (3**n - 3*2**n + 3) // 6:
            raise ValueError(f"partition count at n={n}: {count}")
        recognized += count
    return tested, recognized


def readings(a):
    return len(a), rank(a), *moments(a)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", action="store_true", help="Remove one edge. Must fail.")
    scene = tripartite((9, 11, 13))
    if parser.parse_args().mutate:
        scene[0][9] = scene[9][0] = 0
    if readings(scene) != (33, 3, 718, 7722):
        raise ValueError("wrong scene rank or moments")
    rng = random.Random(3591287)
    check_scene(scene, (0, 9, 20), (9, 11, 13))
    for _ in range(12):
        order = list(range(33))
        rng.shuffle(order)
        a = [[scene[i][j] for j in order] for i in order]
        anchor = [order.index(i) for i in (0, 9, 20)]
        rng.shuffle(anchor)
        check_scene(a, anchor, (9, 11, 13))
    print("PASS scene, exact moments, 12 vertex/anchor relabellings")

    twin = tripartite((12, 12, 9))
    twin[0][12] = twin[12][0] = 0
    isolate = [row + [0] for row in scene] + [[0] * 34]
    balanced = tripartite((11, 11, 11))
    for omitted, rival, expected in (
        ("rank", twin, (33, 5, 718, 7722)),
        ("carrier size", isolate, (34, 3, 718, 7722)),
        ("quadratic moment", balanced, (33, 3, 726, 7986)),
    ):
        measured = readings(rival)
        if measured != expected or sorted(map(sum, rival)) == sorted(map(sum, scene)):
            raise ValueError(f"{omitted} control: {measured}")
        print(f"PASS removing {omitted} admits {measured}")

    triples = [t for t in itertools.combinations_with_replacement(range(1, 34), 3)
               if sum(t) <= 33 and sum(i*j for i, j in itertools.combinations(t, 2)) == 359]
    if triples != [(9, 11, 13)] or not (33**2 // 4 < 359 and 32**2 // 3 < 359):
        raise ValueError(f"integer reduction: {triples}")
    tested, recognized = exhaustive_small_graphs()
    if (tested, recognized) != (33867, 122):
        raise ValueError((tested, recognized))
    print(f"PASS exhaustive simple graphs n<=6: tested={tested}, recognized={recognized}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
