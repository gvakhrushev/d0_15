"""One fixed query, both orderings, every admitted signature and polarity."""

from fractions import Fraction as Q
from itertools import product, permutations
from collections import Counter

from check_words import mul as mul_q8
from check_after import dic


def matrix(n, mul):
    g = range(n)
    table = [[mul(a, b) for b in g] for a in g]
    assert all(table[a][0] == a == table[0][a] for a in g)
    assert all(table[table[a][b]][c] == table[a][table[b][c]] for a, b, c in product(g, repeat=3))
    inv = [row.index(0) for row in table]
    return table, inv


def records(n, mul):
    table, inv = matrix(n, mul)

    # The ordinary identity has label 0. The absence of a loss is stored as None.
    def old(a, c, d):
        left = table[c][inv[a]]
        other = table[d][inv[a]]
        direct = table[left][d]
        return None if direct == table[other][c] else direct

    return {(a, c, d): (old(a, c, d), old(c, a, d)) for a, c, d in product(range(n), repeat=3)}


def dihedral(x, y):
    j, i = divmod(x, 4)
    t, k = divmod(y, 4)
    return (i + (-1) ** j * k) % 4 + 4 * (j ^ t)


def alternating():
    group = [
        p
        for p in permutations(range(4))
        if sum(x > y for i, x in enumerate(p) for y in p[i + 1 :]) % 2 == 0
    ]
    assert len(group) == 12
    return lambda x, y: group.index(tuple(group[x][k] for k in group[y]))


def verify(label, n, mul, expected):
    rows = records(n, mul)
    g = range(n)
    ok = sum(1 - Q(sum(mul(p, r) == mul(r, p) for r in g), n) for p in g if mul(p, p) != 0)
    assert 2 * ok / n**2 == expected
    active = sum(x is not None for x, _ in rows.values())
    assert all((x is None) == (y is None) for x, y in rows.values())
    for mark in g:
        matches = Counter()
        adj = [set() for _ in g]
        for (a, c, d), (x, y) in rows.items():
            first, second = x == mark, y == mark
            matches[first, second] += 1
            if first:
                adj[a].add(c)
                adj[c].add(a)
            for b, oldbit in product(range(2), repeat=2):
                returned = b ^ oldbit ^ first
                switched = b ^ oldbit ^ second
                assert (returned == first) == (b == oldbit) == (switched == second)
                assert (returned != switched) == (first != second)
        assert Q(matches[True, False], n**3) == expected / 2 == Q(matches[False, True], n**3)
        if label == "Q8":
            assert [i for i in g if not adj[i]] == sorted((mark, mark ^ 4))
            assert all((adj[i] == adj[j]) == (i % 4 == j % 4) for i, j in product(g, repeat=2))
    print(
        f"{label}: each of {n} fixed questions, {int(n**3 * expected)}/{n**3} flips = {expected}, active={active}"
    )


if __name__ == "__main__":
    verify("Q8", 8, mul_q8, Q(3, 32))
    verify("dihedral", 8, dihedral, Q(1, 32))
    verify("Dic3", 12, dic, Q(1, 12))
    verify("A4", 12, alternating(), Q(1, 12))
    verify("Q8 x C2", 16, mul_q8, Q(3, 64))
    assert Q(1, 12) + Q(1, 192) == Q(17, 192) == Q(3, 32) - Q(1, 192)
    assert 24 * 19 * 17 < 20**3 and 24 * 16 * 15 < 18**3
    print("Q8: all eight graphs recover four pairs, threshold midpoint 17/192")
