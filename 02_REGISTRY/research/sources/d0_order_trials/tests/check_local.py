#!/usr/bin/env python3
"""Exact orientation control and local connectivity, with independent small-tree tests."""
from collections import defaultdict
from itertools import product
from check_carry import check
from check_joint import cap

# Transition to each vertex carries weight 4 clockwise and 1 otherwise.
ZONES = (9, 11, 13)
A = range(3)


def direction(x, y):
    check(x != y, "loop")
    return 1 if (y - x) % 3 == 1 else -1


def spectral():
    # Evaluate the eigenvector identities exactly at X^3 = 1436 X + 83655.
    matrix = [[0 if x == y else ZONES[y] * 2**(1+direction(x, y)) for y in A] for x in A]
    check(matrix == [[0, 44, 13], [9, 0, 52], [36, 11, 0]], "incidence")
    f = lambda t: t**3 - 1436*t - 83655
    check(f(54) < 0 < f(56) and 3*54**2 > 1436, "positive simple root")
    for rows, v in ((matrix, [(-572, 0, 1), (1872, 9, 0), (99, 36, 0)]),
                    (list(zip(*matrix)), [(-572, 0, 1), (143, 44, 0), (2288, 13, 0)])):
        for row, (a, b, c) in zip(rows, v):
            check(b >= 0 and c >= 0 and a + 54*b + 54**2*c > 0, "positive vector")
            lhs = tuple(sum(n * q[i] for n, q in zip(row, v)) for i in A)
            check(lhs == (83655*c, a + 1436*c, b), "eigenvector identity")
    pairs = 0
    for x in A:
        for n in (1, 2):
            dest = defaultdict(set)
            for word in product(A, repeat=n):
                edges = list(zip((x,) + word, word))
                if all(u != v for u, v in edges):
                    dest[word[-1]].add(sum(direction(u, v) for u, v in edges))
                    pairs += 1
            check(all(len(z) == 1 for z in dest.values()), "two-site invariance")
    forward = sum(direction(i, (i+1) % 3) for i in A)
    reverse = sum(direction(i, (i-1) % 3) for i in A)
    check(2**(forward - reverse) == 64, "triangle orientation")
    print("tilted stationary law:", pairs, "short routes, named triangle ratio 64")


def connectivity(n, allow_three):
    # Generate all zone paths. Vertex names are handled by the arbitrary
    # labels in LocalMoves.Jump, here we test the zone obstruction alone.
    groups = defaultdict(list)
    bins = defaultdict(list)
    for turns in product((-1, 1), repeat=n):
        path = [0]
        for h in turns:
            path.append((path[-1]+h) % 3)
        path = tuple(path)
        groups[path[-1]].append(path)
        k = 3 if allow_three else 2
        bins[("end", path[:-k], path[-1])].append(path)
        for j in range(1, n):
            if path[j-1] == path[j+1]:
                bins[(j, path[:j], path[j+1:])].append(path)
    parent = {p: p for paths in groups.values() for p in paths}

    def find(p):
        while p != parent[p]:
            p = parent[p]
        return p

    for paths in bins.values():
        for q in paths[1:]:
            parent[find(q)] = find(paths[0])
    return sum(len({find(p) for p in paths}) for paths in groups.values())


def padded():
    # Leaves at H and H-L with one reader. Replace a final ordinary 0
    # by its parent so no unused 10 extends the tree beyond H.
    def codewords(b):
        if b == 0:
            yield ""
        if b >= 1:
            for tail in codewords(b-1):
                yield "0" + tail
        if b >= 2:
            for tail in codewords(b-2):
                yield "10" + tail

    for h in range(2, 13):
        all_words = set(codewords(h))
        for b in range(1, h):
            early = list(codewords(b))
            for s in range(len(early)+1):
                short = set(early[:s])
                late = {w for w in all_words if w[:b] not in short}
                check(len(late) == cap(h)-s*cap(h-b), "remaining ordinary words")
                used = short | {w[:-1] if w.endswith("0") and
                                not w.endswith("10") else w for w in late}
                check(len(used) == len(short)+len(late), "leaf collision")
                check(all(w[:i] not in used for w in used for i in range(len(w))), "prefix")
                check(all(len(w) >= h-1 for w in used-short), "ordinary floor")
                nodes = {v[:i] for v in used for i in range(len(v)) if not v[:i].endswith("1")}
                check(all(len(w) + 2 <= h for w in nodes), "unused child")
    print("ordinary leaves at H or H-1, tagged decoder depth checked through H=12")


if __name__ == "__main__":
    spectral()
    for length in range(3, 13):
        check(connectivity(length, True) == 3, "missing local bridge")
        check(connectivity(length, False) == length + 1, "lost winding split")
    print("three endpoint components vs n+1 orientation components, depths 3..12")
    padded()
