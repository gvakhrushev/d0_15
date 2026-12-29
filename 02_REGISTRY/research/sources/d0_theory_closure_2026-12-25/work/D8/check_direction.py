"""Д8. Направление каждого обхода. Счёт по обоим спискам выходов."""

from collections import Counter
from functools import lru_cache
from itertools import product

from check_golden import matchings, rule


@lru_cache(None)
def inverse(word):
    assert sorted(word) == list(range(len(word)))
    return tuple(word.index(g) for g in range(len(word)))


@lru_cache(None)
def circuit(left, right):
    back = inverse(left)
    return tuple(back[h] for h in right)


def rows(commands, bar):
    return list(commands) + [
        circuit(commands[r], commands[q])
        for r in range(len(commands))
        for q in range(r)
        if q != bar[r]
    ]


def loss(f, word, readout=None):
    # Optimal number of errors on both uniformly weighted directions together.
    # The receiver has the old mark and the returned address (or a coarsening).
    if readout is None:
        readout = range(2 * len(f))
    forward = Counter((f[g], readout[word[g]]) for g in range(len(f)))
    back = inverse(word)
    reverse = Counter((f[g], readout[back[g]]) for g in range(len(f)))
    return sum((forward & reverse).values())


def enumerate_q8():
    # Both sides and all second names, even when the input sign pairing is wrong.
    candidates = [[rule(q, b, i) for b in range(8) for i in range(2)] for q in range(8)]
    pairs = []
    for z in range(1, 8):
        for p in matchings([q for q in range(1, 8) if q != z]):
            p.update({0: z, z: 0})
            pairs.append(tuple(p[q] for q in range(8)))

    winners = Counter()
    perfect = Counter()
    for f in product(range(2), repeat=8):

        @lru_cache(None)
        def good(p):
            return loss(f, p) * 6 < 16

        viable = [[p for p in row if good(p)] for row in candidates]
        for u in viable[0]:
            shortlist = [[v for v in row if good(circuit(u, v))] for row in viable]
            for bar in pairs:
                pools = [[u]] + [viable[q] if bar[q] == 0 else shortlist[q] for q in range(1, 8)]
                if not all(pools):
                    continue
                for choices in product(*pools):
                    if any(
                        not good(circuit(choices[i], choices[j]))
                        for i in range(1, 8)
                        for j in range(1, i)
                        if j != bar[i]
                    ):
                        continue
                    assert bar == tuple(q ^ 4 for q in range(8))
                    winners[choices] += 1
                    if all(loss(f, p) == 0 for p in rows(choices, bar)):
                        perfect[choices] += 1

    expected = {
        tuple(rule(q, q ^ 4 if q % 4 == 0 or not s else q, s if q % 4 else 1) for q in range(8))
        for s in range(2)
    }
    assert len(pairs) == 105
    assert set(winners) == set(perfect) == expected
    assert set(winners.values()) == {80} and set(perfect.values()) == {16}
    print("Q8: 105 pairings, 256 marks, 2 tables, each with 80 marks below 1/6, 16 exact")
    return sorted(winners)


def terminals(tables):
    plain = tuple(g // 4 for g in range(8))
    first = tuple(x ^ int(g % 4 == 0) for g, x in enumerate(plain))
    for commands in tables:
        paths = rows(commands, [q ^ 4 for q in range(8)])
        assert len(paths) == 32
        assert {loss(first, p, plain + plain) for p in paths} == {4}
        h_forms = set()
        for p in paths:
            assert all(p[p[g]] == g ^ 4 for g in range(16))
            if p[0] < 8:
                continue
            bit = tuple(plain[inverse(p)[h + 8]] for h in range(8))
            h_forms.add(tuple(v ^ bit[0] for v in bit))
        assert len(h_forms) == 4 and len(set(zip(*sorted(h_forms)))) == 8
        assert h_forms == {
            tuple((h >> 2) ^ (u & h & 1) ^ (v & (h >> 1) & 1) for h in range(8))
            for u, v in product(range(2), repeat=2)
        }
    print("fixed binary readers: loss 4/16 on each of 64 trials, 4 settings, 8 distinct names")


def dicyclic(m):
    period = 2 * m
    n = 4 * m

    def mul(x, y):
        j, i = divmod(x, period)
        side, k = divmod(y, period)
        return (i + (-1) ** j * k + m * j * side) % period + period * (j ^ side)

    assert all(mul(x, mul(y, z)) == mul(mul(x, y), z) for x, y, z in product(range(n), repeat=3))
    assert mul(1, period) != mul(period, 1)
    bar = [mul(m, q) for q in range(n)]
    commands = []
    for q in range(n):
        q_inv = next(x for x in range(n) if mul(x, q) == 0)
        commands.append(rule(q, bar[q_inv], 1, n, mul))
    assert all(inverse(commands[g]) == commands[bar[g]] for g in range(n))
    paths = rows(commands, bar)
    shifts = {p[p[0]] for p in paths}
    assert all(p[p[x]] == mul(p[p[0]], x) for p in paths for x in range(n))
    if m == 3:
        assert shifts == {2, 3, 4}
        ternary = tuple((i + i % 2) % 3 for i in range(n))
        bit = tuple(i % period >= 3 for i in range(n))
        assert set(Counter(ternary).values()) == {4}
        for p in paths:
            assert loss(ternary, p) == 0
            assert loss(bit, p) == (0 if p[p[0]] == 3 else 4)
            # Coordinates (u/2, sqrt(3)*v/2, 0) of the six pure qubit states.
            coords = ((2, 0), (1, 1), (-1, 1), (-2, 0), (-1, -1), (1, -1))
            for g in range(n):
                u, v = coords[g % 6]
                x, y = coords[p[p[g]] % 6]
                assert u * u + 3 * v * v == 4
                assert (u - x) ** 2 + 3 * (v - y) ** 2 == (16 if p[p[0]] == 3 else 12)
        print(
            f"Dic3: {len(paths)} paths, 3 marks exact, bit loss 4/24, max qubit loss (2-sqrt(3))/4"
        )
    else:
        assert m == 4 and shifts == {2, 4, 6}
        for p in paths:
            bit = tuple((i // (4 if p[p[0]] == 4 else 2)) % 2 for i in range(n))
            assert loss(bit, p) == 0
        print(f"Dic4: {len(paths)} paths, zero errors with a mark chosen after seeing the path")


if __name__ == "__main__":
    terminals(enumerate_q8())
    dicyclic(3)
    dicyclic(4)
    # For delta=1/16, r=1/8 the RHS of (7) is strictly above 1 bit.
    assert (3 * 64) ** 8 > 2**11 * 73**8
