"""Old addresses. Exact checks of (4), (7)–(9), lists and prefix lengths."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from random import Random


def means(line, m, shift):
    """Include the two ends of a zero extended line."""
    start = shift - m if shift else 0
    return [Q(sum(line[max(0, j) : j + m]), m) for j in range(start, len(line), m)]


def sq(seq):
    return sum((x * x for x in seq), Q(0))


def jump(seq):
    return sq([x - y for x, y in zip([Q(0), *seq], [*seq, Q(0)])])


def prefix_code(costs):
    n = len(costs)
    harmonic = sum(Q(1, k) for k in range(1, n + 1))
    weights, lengths = [], []
    for f in costs:
        last = sum(int(r) >= int(f) for r in costs)
        p = 1 / (last * harmonic)
        ell = 0
        while Q(1, 2**ell) > p:
            ell += 1
        weights.append(p)
        lengths.append(ell)
    assert sum(weights) <= 1
    end = Q(0)
    for ell in sorted(lengths):
        assert (end * 2**ell).denominator == 1
        end += Q(1, 2**ell)
    assert end <= 1
    return lengths


def all_transverse(lines, L):
    """One transverse coordinate. No assumption that the minimizing phases agree."""
    n = 4**L
    assert len(lines) == n
    H = Q(1, n**2)
    energies, shifts, jumps = [], [], []
    for b in range(L + 1):
        m = 4**b
        per_line = [[means(v, m, t) for t in range(m)] for v in lines]
        energies.append([[sq(x) for x in row] for row in per_line])
        jumps.append([[jump(x) for x in row] for row in per_line])
        shifts.append(
            [
                min(
                    range(m),
                    key=lambda s: sum(energies[b][p][s] for p in range(c, n, m)),
                )
                for c in range(m)
            ]
        )
    for p, line in enumerate(lines):
        assert sum(4**r * max(jumps[r][p]) for r in range(L + 1)) <= 576 * sq(line)

    @lru_cache(None)
    def e(b, r, u):
        s = shifts[b][u % 4**b]
        return H * 4 ** (b + r) * sum(energies[b][p][s] for p in range(u, n, 4**r))

    @lru_cache(None)
    def d(r, u, s):
        return H * 4 ** (2 * r) * sum(jumps[r][p][s] for p in range(u, n, 4**r))

    def restricted(a, r, u):
        t = shifts[a][u % 4**a]
        return max(d(r, u, s) for s in range(t, 4**r, 4**a))

    comparisons = 0
    inconsistent = 0
    for a in range(L + 1):
        for z in range(4**a):
            if a and shifts[a][z] % 4 ** (a - 1) != shifts[a - 1][z % 4 ** (a - 1)]:
                inconsistent += 1
            total = Q(0)
            for r in range(a + 1, L + 1):
                children = range(z, 4**r, 4**a)
                assert sum(e(a, r, u) for u in children) == len(children) * e(a, a, z)
                total += sum(restricted(a, r, u) for u in children) / len(children)
                for u in children:
                    # Upper bound on the left, lower bound on the right of (9).
                    from math import isqrt

                    scale = 2**48

                    def lo(x):
                        return isqrt(int(x * scale * scale))

                    big = restricted(0, r, u)
                    small = restricted(a, r, u)
                    if big > small:
                        rhs = lo(small) + 8 * sum(
                            lo(Q(2 ** (a + b), 4**r) * e(b, r, u)) for b in range(a + 1)
                        )
                        assert lo(big) + 1 <= rhs
                    comparisons += 1
            assert total <= 576 * e(a, a, z)

    scores = [
        sum(min(1, restricted(0, r, u % 4**r)) for r in range(1, L + 1))
        / (1 + max(e(b, b, u % 4**b) for b in range(L + 1)))
        for u in range(n)
    ]
    return scores, inconsistent, comparisons


def check_partitions():
    cases = 0
    rng = Random(9109)
    for a in range(1, 8):
        for _ in range(128):
            s = [rng.randrange(4**b) for b in range(a + 1)]
            low = rng.randrange(-(4**a), 4**a)
            high = low + rng.randrange(1, 4**a + 1)
            fragments = [(low, high)]
            length = 0
            for b in range(a, -1, -1):
                m = 4**b
                rest, count = [], 0
                for begin, h in fragments:
                    assert 0 < h - begin <= 4 * m
                    boundary = min(begin + (s[b] - begin) % m, h)
                    if begin < boundary:
                        rest.append((begin, boundary))
                    blocks = (h - boundary) // m
                    if blocks:
                        assert boundary % m == s[b]
                    count += blocks
                    boundary += blocks * m
                    if boundary < h:
                        rest.append((boundary, h))
                assert count <= 4 * 2 ** (a - b)
                assert all(h - begin < m for begin, h in rest)
                length += count * m
                fragments = rest
            assert not fragments and length == high - low
            cases += 1
    print("integer partitions, arbitrary shifts", cases)


def check_graph(L, d):
    m = 4**L
    graph = [(*u, (-sum(u)) % m) for u in product(range(m), repeat=d - 1)]
    projection_sizes = [len({w[:i] + w[i + 1 :] for w in graph}) for i in range(d)]
    assert projection_sizes == [m ** (d - 1)] * d
    fixed = [(*w[:-1], 0) for w in graph]
    assert len({w[1:] for w in fixed}) == m ** (d - 2)
    print("d, L, projections, fixed last", d, L, projection_sizes, m ** (d - 2))


def counter():
    # Exact periodic line and zero transverse residue of the fourth axis.
    L = 4
    count = 4**L
    for r in range(1, L + 1):
        n = 4**r
        v = [(-1) ** (r + j // n) for j in range(4 * count)]
        line = means(v, n, 0)
        assert sq(line) == len(line)
        assert sq([x - y for x, y in zip(line, line[1:] + line[:1])]) == 4 * len(line)
        places = list(range(0, count, n))
        good = [p for p in places if p % (4 * n) or r == L]
        assert 4 * len(good) >= 3 * len(places)
    print("fixed transverse coordinate, F/L >=", Q(1, 2))


def main():
    check_partitions()
    rng = Random(301)
    L = 3
    n = 4**L
    v = [[rng.randrange(-3, 4) for j in range(n)] for p in range(n)]
    scores, bad, tests = all_transverse(v, L)
    assert bad > 0
    print("incompatible phases, checks of (9)", bad, tests)
    print("F range", min(scores), max(scores))

    def v4(p):
        return sum(p % 4**b == 0 for b in range(1, L + 1))

    keep = [[(-1) ** (j // 4 ** v4(p)) for j in range(2 * n)] for p in range(n)]
    scores, _, _ = all_transverse(keep, L)
    lengths = prefix_code(scores)
    assert scores[0] == 1 and lengths[0] == 3 and max(lengths) == 9
    print("prefix lengths", min(lengths), max(lengths))
    assert len(set(prefix_code([Q(0)] * n))) == 1
    assert prefix_code([Q(0)]) == [0]
    check_graph(2, 4)
    check_graph(3, 3)
    counter()


if __name__ == "__main__":
    main()
