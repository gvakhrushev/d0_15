"""Active-only indicator, the null-response classes, and the obstruction at length seven."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product, combinations

from check_one_question import dic, dihedral, matrix, mul_q8, records


def counts(label, n, mul, best):
    g = range(n)
    rows = records(n, mul)
    m, inv = matrix(n, mul)
    z = [c for c in g if all(m[c][d] == m[d][c] for d in g)]
    null = [tuple(rows[a, c, d][0] is None for a, d in product(g, repeat=2)) for c in g]
    assert all((null[a] == null[b]) == (m[a][inv[b]] in z) for a, b in product(g, repeat=2))
    edges = Counter()
    weight = Counter()
    for (a, c, d), (x, y) in rows.items():
        if x is None:
            continue
        p = m[c][inv[a]]
        assert m[m[p][p]][y] == x
        edges[x, y] += 1
        weight[p] += 1
    assert all(weight[p] == n * sum(m[p][r] != m[r][p] for r in g) for p in g)
    if n <= 12:
        score = min(
            sum(count for (x, y), count in edges.items() if f[x] == f[y])
            for f in product(range(2), repeat=n)
        )
    else:
        score = sum(v for (x, y), v in edges.items() if (x & 4) == (y & 4))
    assert Q(score, sum(edges.values())) == best
    print(
        f"{label}: classes={len(set(null))}, center={len(z)}, minimum={best}, edge occurrences={sum(edges.values())}"
    )
    if n == 16:
        assert z == [0, 4, 8, 12]
        half = list(combinations(z, 2))
        for x, y in combinations(z, 2):
            same = sum((x in group) == (y in group) for group in half)
            assert Q(same, 2 * len(half)) == Q(1, 6)
        assert all(Q(sum(b == x for b in g if null[b] == null[x]), len(z)) == Q(1, 4) for x in g)
        changed = sum(v for (x, y), v in edges.items() if x ^ 8 != x)
        assert changed == sum(edges.values())
        assert all((x ^ 8) % 8 == x % 8 and (x ^ 8) != x for x, y in edges)


def seven():
    pairs = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]

    def extra(x, y):
        return sum((((x >> i) & (y >> j)) & 1) << k for k, (i, j) in enumerate(pairs))

    def mul(x, y):
        return x ^ y ^ (extra(x, y) << 3)

    assert all(mul(mul(a, b), c) == mul(a, mul(b, c)) for a, b, c in product(range(8), repeat=3))
    g = range(512)
    center = {c for c in g if all(mul(c, u) == mul(u, c) for u in g)}
    moves = {mul(c, c) for c in g if c not in center}
    assert len(center) == 64 and len(moves) == 7
    assert all(mul(a, x) == a ^ x for x in g for a in moves)

    def dependent(subset):
        h = 0
        for a in subset:
            h ^= a
        return h == 0

    assert [sum(map(dependent, combinations(moves, k))) for k in range(1, 8)] == [0] * 6 + [1]
    current = {0}
    for i in range(1, 8):
        current = {mul(x, a) for x in current for a in moves}
        if i % 2:
            assert (0 in current) == (i == 7)
    for s in moves:
        x = next(c for c in g if mul(c, c) == s)
        r = next(r for r in g if mul(x, r) != mul(r, x))
        ix = next(c for c in g if mul(x, c) == 0)
        edges = {(mul(mul(ix, r), a), mul(mul(x, r), a)) for a in g}
        assert edges == {(a, s ^ a) for a in g}
    print("512 signatures, 8 classes, 7 shifts on every signature, shortest odd walk = 7")


if __name__ == "__main__":
    counts("Q8", 8, mul_q8, Q(0))
    counts("dihedral", 8, dihedral, Q(2, 3))
    counts("Dic3", 12, dic, Q(1, 9))
    counts("Q8 x C2", 16, mul_q8, Q(0))
    seven()
