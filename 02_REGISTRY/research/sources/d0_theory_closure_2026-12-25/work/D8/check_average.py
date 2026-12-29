"""Exact finite controls for AVERAGE_RU.md. Python 3 standard library only."""

from fractions import Fraction as Q
from itertools import product
from functools import lru_cache

Z = 4  # q^i r^j z^k, bits i,j,k in that order
W = 8  # first auxiliary bit


def mul(x, y):
    i, j = x & 1, (x >> 1) & 1
    u, v = y & 1, (y >> 1) & 1
    return x ^ y ^ (Z * ((i * u + j * u + j * v) & 1))


def inv(x):
    return x ^ (Z if x & 3 else 0)


def command(q, t, a, x):
    s, b = t
    return a ^ s, mul(q if a == 0 else b, x)


def square(q, t):
    a, x = command(q, t, 0, 0)
    a, x = command(q, t, a, x)
    assert a == 0
    return x


def compose(q, t, r, u):
    a, x = command(r, u, t[0] ^ u[0], 0)
    a, x = command(q, t, a, x)
    assert a == 0
    return x


@lru_cache(None)
def exchange(q, t, r, u):
    return mul(compose(q, t, r, u), inv(compose(r, u, q, t)))


def test_sizes():
    def R(n):
        return Q(n - 8, 4) if n >= 10 else Q(1)

    def bt(n):
        return 2 * R(n) / (n * n * (n - 2))

    def bb(n):
        return 2 * R(n) / (n * (n - 2))

    assert min((bt(n), n) for n in range(6, 26, 2)) == (Q(1, 1584), 24)
    assert min((bb(n), n) for n in range(6, 30, 2)) == (Q(1, 80), 10)
    assert Q(1, 12) - Q(2, 26) == Q(1, 156) > Q(1, 1584)
    assert Q(30 - 24, 12 * (30 - 2)) == Q(1, 56) > Q(1, 80)
    print("Sharp endpoints of the two finite intervals: 24, 10")


def test_failure():
    for m in [1, 2, 4, 6]:
        n = 8 << m
        G = range(n)
        H = {0, Z, W, Z ^ W}
        t = [(1, mul(Z if q in H else W, inv(q))) for q in G]
        f = [(-1 if x & W else 1) for x in G]
        assert len({b for s, b in t}) == n
        assert all(t[q ^ Z][1] == (t[q][1] ^ Z) for q in G)
        assert all(mul(q, inv(q)) == 0 for q in G)

        def equal(x):
            return sum(f[mul(x, g)] == f[g] for g in G)

        a = sum(equal(square(q, t[q])) for q in G)
        b = sum(equal(exchange(0, t[0], q, t[q])) for q in G if q not in (0, Z))
        assert a == 4 * n and b == 2 * n
        print("Counterexample n =", n, "square and exchange errors", Q(a, n * n), Q(b, n * (n - 2)))


def matchings(vertices):
    if not vertices:
        yield {}
        return
    q = vertices[0]
    for r in vertices[1:]:
        for matching in matchings(
            [second_side for second_side in vertices if second_side not in (q, r)]
        ):
            yield {**matching, q: r, r: q}


def test_full_table():
    n = 8
    G = range(n)
    variants = list(product(range(2), G))
    pairs = list(matchings(list(G)))
    assert len(pairs) == 105
    assert all(mul(mul(x, y), z) == mul(x, mul(y, z)) for x, y, z in product(G, repeat=3))
    assert all(mul(x, inv(x)) == 0 for x in G)
    passes = set()
    for mask in range(256):
        f = [-1 if (mask >> g) & 1 else 1 for g in G]
        good = {t for t in G if all(f[mul(t, g)] != f[g] for g in G)}
        sq = [[t for t in variants if square(q, t) in good] for q in G]
        if not all(sq):
            continue
        for pivot in sq[0]:
            allowed = [[t for t in sq[q] if exchange(0, pivot, q, t) in good] for q in G]
            for pair in pairs:
                z = pair[0]
                if any(not allowed[q] for q in G if q not in (0, z)):
                    continue

                def visit(q, choices):
                    if q == n:
                        assert good == {Z}
                        assert all(pair[x] == (x ^ Z) for x in G)
                        assert choices[0] == (1, Z) and choices[Z] == (1, 0)
                        s = choices[1][0]
                        assert all(
                            choices[x] == (s, x if s else x ^ Z) for x in G if x not in (0, Z)
                        )
                        passes.add((mask, s))
                        return
                    for t in sq[q] if q == z else allowed[q]:
                        if all(
                            exchange(r, choices[r], q, t) in good for r in range(q) if r != pair[q]
                        ):
                            visit(q + 1, choices + [t])

                visit(1, [pivot])
    assert len(passes) == 32
    print("Q8 exhaustive, 256 bits x 105 pairings, 16 colorings x 2 exact tables")


def matmul(A, B):
    C = list(zip(*B))
    return [[sum(x * y for x, y in zip(a, c)) for c in C] for a in A]


def shift(A, t):
    return [[v + t * (i == j) for j, v in enumerate(row)] for i, row in enumerate(A)]


def test_operator():
    n = 8
    G = range(n)
    H = list(product(G, repeat=2))
    # n K on the full left regular representation in coordinates (q,g).
    K = [[int(y == mul(mul(q, inv(r)), x)) for r, y in H] for q, x in H]
    assert K == list(map(list, zip(*K)))
    # -384 times the projector for eigenvalue -4.
    P = matmul(matmul(K, shift(K, -4)), shift(K, -8))
    assert not any(any(row) for row in matmul(shift(K, 4), P))
    assert sum(P[i][i] for i in range(n * n)) == -384 * 4
    for q in G:
        indices = range(n * q, n * (q + 1))
        for i, j in product(range(n * n), repeat=2):
            assert n * sum(P[i][k] * P[k][j] for k in indices) == -384 * P[i][j]
    print("Negative eigenspace of the exchange operator, exact compression at all eight addresses")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O and PYTHONOPTIMIZE")
    test_sizes()
    test_failure()
    test_full_table()
    test_operator()
