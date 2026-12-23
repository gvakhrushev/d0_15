#!/usr/bin/env python3
"""Book 02 §02.34a. Recognize a simple graph by rank or short histories.

Run without arguments to check the two sharp thresholds, all comparison
partitions and all simple graphs through six vertices. The universal proofs
are in DenseOperatorSceneRigidity, WalkSceneRecognition and VerifiedScene.
"""
from __future__ import annotations

import argparse
import itertools
import json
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
            record = count_walks(a)
            # Independent count on unordered triples. B = 0 is equivalent
            # to comparison by distinct rows, including disconnected cases.
            one = sum(a[i][j]+a[j][k]+a[k][i] == 1 for i, j, k in triangles)
            full = all(a[i][j] == (a[i] != a[j]) for i, j in pairs)
            if (record["single_edge_triples"] != one or (one == 0) != full
                    or (record["witness"] is None) != full):
                raise ValueError(f"single-edge test at n={n}, mask={mask}")
            if n == 6:
                # Fixed parts {0,1}, {2,3}, {4,5}. No symmetry restriction.
                cross = all(any(a[i+p][j+q] for p, q in itertools.product(range(2), repeat=2))
                            for i, j in ((0, 2), (0, 4), (2, 4)))
                same = all(a[i] == a[i+1] for i in (0, 2, 4))
                if (cross and same) != all(a[i][j] == (i//2 != j//2) for i, j in pairs):
                    raise ValueError(f"fixed parts at mask={mask}")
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



def count_walks(a):
    """Independent count by endpoints. Rows are indexed from zero."""
    if not isinstance(a, list) or any(
            not isinstance(r, list) or len(r) != len(a)
            or any(type(b) is not int or b not in (0, 1) for b in r) for r in a):
        raise ValueError("expected a square matrix of zeros and ones")
    if any(r[i] or any(r[j] != a[j][i] for j in range(i)) for i, r in enumerate(a)):
        raise ValueError("expected a simple undirected graph")
    sites = set(range(len(a)))
    neighbors = [{j for j, b in enumerate(row) if b} for row in a]
    steps = walks = closed = gaps = 0
    witness = None
    for i, left in enumerate(neighbors):
        for j in left:
            right = neighbors[j]
            steps += 1
            walks += len(right)
            closed += len(left & right)
            missed = sites - left - right
            gaps += len(missed)
            if missed and witness is None:
                witness = [i, j, min(missed)]
    if (gaps != len(a)*steps - 2*walks + closed
            or steps % 2 or closed % 6 or gaps % 2):
        raise AssertionError("inconsistent ordered counts")
    return dict(sites=len(a), edges=steps//2, triangles=closed//6, all_walks=walks,
                no_return=walks-steps, single_edge_triples=gaps//2, witness=witness)


def profile_sizes():
    """All sorted positive multiplicities with 1287 triples of distinct rows."""
    def extend(sizes, n, e, t):
        if t == 1287:
            yield sizes
            return
        # At least one more class is needed. It contributes k*e triangles.
        for k in range(sizes[-1], (1287-t)//e+1):
            yield from extend(sizes+(k,), n+k, e+n*k, t+e*k)

    # For the first three sizes a <= b <= c we have a^3 <= a*b^2 <= 1287.
    for a in itertools.count(1):
        if a**3 > 1287:
            break
        for b in range(a, math.isqrt(1287//a)+1):
            yield from extend((a, b), a+b, a*b, 0)


def profile_table():
    out = []
    for sizes in profile_sizes():
        n = sum(sizes)
        edges = sum(math.prod(c) for c in itertools.combinations(sizes, 2))
        triangles = sum(math.prod(c) for c in itertools.combinations(sizes, 3))
        walks = sum(k*(n-k)**2 for k in sizes)
        if triangles != 1287 or walks != n*edges+3*triangles:
            raise AssertionError(sizes)
        out.append(dict(sizes=sizes, sites=n, edges=edges, triangles=triangles,
                        no_return=walks-2*edges, all_walks=walks))
    return sorted(out, key=lambda r: r["edges"])


def compatible(table, lo, hi, *, walks):
    """Every nonreturn is counted once. Any subset of returns can be included."""
    if not 0 <= lo <= hi:
        raise ValueError("expected two ordered nonnegative integers")
    if walks:
        return [r for r in table if lo <= r["all_walks"] and r["no_return"] <= hi]
    return [r for r in table if lo <= r["edges"] <= hi]


def check_histories(scene, isolate, balanced):
    observed = count_walks(scene)
    if observed != dict(sites=33, edges=359, triangles=1287, all_walks=15708,
                        no_return=14990, single_edge_triples=0, witness=None):
        raise AssertionError(observed)
    # Keep both other readings when one is removed. At exactly 18 missed
    # ordered walks the third graph defeats both lower bounds.
    rival = tripartite((10, 10, 13))
    rival[0][10] = rival[10][0] = 0
    for i, a in enumerate((isolate, balanced, rival)):
        r = count_walks(a)
        for key, bound in (("all_walks", 15691), ("no_return", 14973)):
            holds = (r["sites"] <= 33, r["triangles"] <= 1287, r[key] >= bound)
            if holds != tuple(j != i for j in range(3)):
                raise AssertionError((r, holds))
    r = count_walks(rival)
    if (r["edges"], r["triangles"], r["all_walks"], r["no_return"],
            r["single_edge_triples"]) != (359, 1287, 15690, 14972, 18):
        raise AssertionError(r)
    x, y, z = r["witness"]
    if not (rival[x][y] and not rival[x][z] and not rival[y][z]):
        raise AssertionError("bad rejection witness")
    # A repeated path must never move 15690 distinct paths past 15691.
    sample = [(i, j, k) for i, row in enumerate(rival) for j, left in enumerate(row)
              if left for k, right in enumerate(rival[j]) if right]
    sample.append(sample[0])
    if (len(sample), len(set(sample))) != (15691, 15690):
        raise AssertionError("distinct walks")
    print("PASS 17 missing ordered walks allowed, 18 admit a rival", r)

    table = profile_table()
    if len(table) != 20 or len({q["sizes"] for q in table}) != 20:
        raise AssertionError("profile count")
    target = (9, 11, 13)
    for walks, lo, hi in ((False, 330, 362), (True, 14719, 16565)):
        def sizes(l, h):
            return [q["sizes"] for q in compatible(table, l, h, walks=walks)]
        if (sizes(lo, hi) != [target] or sizes(lo-1, lo-1) != [(3, 5, 6, 19)]
                or sizes(hi+1, hi+1) != [(3, 3, 7, 24)]):
            raise AssertionError((walks, lo, hi))
    print("PASS full comparison, 20 partitions, four sharp endpoints")


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--mutate", action="store_true", help="remove one edge, must fail")
    mode.add_argument("--matrix", type=argparse.FileType(), help="JSON adjacency matrix, - for stdin")
    mode.add_argument("--edges", type=int, nargs=2, metavar=("LOW", "HIGH"),
                      help="full comparison, 1287 triangles, inclusive edge count bounds")
    mode.add_argument("--walks", type=int, nargs=2, metavar=("LOW", "HIGH"),
                      help="same, with bounds on walks counting any subset of returns")
    args = parser.parse_args()
    if args.matrix or args.edges or args.walks:
        try:
            if args.matrix:
                result = count_walks(json.load(args.matrix))
            else:
                matches = compatible(profile_table(), *(args.edges or args.walks),
                                     walks=args.walks is not None)
                result = dict(assumptions="full profile comparison, exactly 1287 triangles",
                              matches=matches)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result))
        return 0
    scene = tripartite((9, 11, 13))
    if args.mutate:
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

    check_histories(scene, isolate, balanced)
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
