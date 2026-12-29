"""Д8. Независимая проверка золотой подготовки, выбора пар и двух таблиц встреч."""

from itertools import product
from check_words import mul

S, P, A = 10**9, 618033989, 485868272
P3 = (P, -P, A)
P4 = (A, -A, P, P - S)


def partial_maps(n, images):
    if len(images) == n:
        yield images
        return
    for t in range(-1, n):
        if t == -1 or t not in images:
            yield from partial_maps(n, images + (t,))


def overlap(weights, f):
    return sum(weights[i] * weights[t] for i, t in enumerate(f) if t != -1)


def gap(weights, first, bound):
    trials = [
        abs(overlap(weights, f))
        for f in partial_maps(len(weights), (first,))
        if first != 2 or f[2] != 1
    ]
    low = min(trials)
    assert low * 10000 > bound * S**2
    return len(trials), low * 10**6 // S**2


def local():
    assert (P - 1) ** 2 + S * (P - 1) < S**2 < (P + 1) ** 2 + S * (P + 1)
    # a^2 = p^3 = 2p-1. Compare bounds on p at 10^(-12).
    t, u = 10**12, 618033988749
    assert u * (t + u) < t * t < (u + 1) * (t + u + 1)
    assert (A - 1) ** 2 * t < (2 * u - t) * S**2 and (2 * u + 2 - t) * S**2 < (A + 1) ** 2 * t
    for weights in (P3, P4):
        assert (
            overlap(weights, (2, -1, 1)) == 0
            if weights == P3
            else overlap(weights, (2, 3, 1, 0)) == 0
        )
        assert abs(sum(x * x for x in weights) - S * S) < 10 * S
    for weights, first, bnd in (
        (P3, 0, 816),
        (P3, 1, 816),
        (P3, 2, 816),
        (P4, 1, 137),
        (P4, 2, 137),
    ):
        n, low = gap(weights, first, bnd)
        print(f"slots={len(weights)} Vx={first} wrong returns={n} gap>={low}/10^6 before rounding")


def matchings(left):
    if not left:
        yield {}
    else:
        x = left[0]
        for y in left[1:]:
            for pairs in matchings([k for k in left if k != x and k != y]):
                yield {x: y, y: x, **pairs}


def rule(q, b, s, n=8, table=mul):
    return tuple((side ^ s) * n + table((q, b)[side], g) for side in range(2) for g in range(n))


def probe(weights, z, first, second):
    # Leftmost letter is the known command. Compare the two actual outputs.
    y = first.index(second[0])
    if y in (0, z[0]):
        y = 1
    slots = (0, z[0], y, z[y])[: len(weights)]
    assert len(set(slots)) == len(weights)
    f = {first[x]: c for x, c in zip(slots, weights)}
    value = sum(f.get(second[x], 0) * c for x, c in zip(slots, weights))
    # Outward bounds, including the two vector errors.
    lim = 66 if weights == P3 else 12
    if abs(value) * 1000 <= lim * S * S:
        assert abs(value) < 10 * S
        return True
    return False


def count(weights):
    identity = tuple(range(16))
    rules = [[rule(q, b, s) for b in range(8) for s in range(2)] for q in range(8)]
    tried = 0
    passed = []
    for pair in matchings([1, 2, 3, 5, 6, 7]):
        pair.update({0: 4, 4: 0})
        z = tuple(8 * i + pair[g] for i, g in product(range(2), range(8)))
        alive = [[p for p in kinds if probe(weights, z, identity, p)] for kinds in rules]
        for u0 in alive[0]:
            pools = [[u0]] + [
                [v for v in alive[q] if q == 4 or probe(weights, z, u0, v)] for q in range(1, 8)
            ]
            for us in product(*pools):
                tried += 1
                if all(
                    probe(weights, z, us[i], us[j])
                    for i in range(1, 8)
                    for j in range(1, i)
                    if pair[i] != j
                ):
                    assert all(pair[i] == i ^ 4 for i in range(8))
                    assert all(us[i ^ 4][us[i][x]] == x for i in range(8) for x in identity)
                    for i, j, x in product(range(8), range(8), identity):
                        assert us[i][us[i][x]] == z[x]
                        if i % 4 != j % 4:
                            assert us[i][us[j][x]] == z[us[j][us[i][x]]]
                    passed.append(us)
    expected = [
        [rule(q, q ^ 4 if q % 4 == 0 or not s else q, 1 if q % 4 == 0 else s) for q in range(8)]
        for s in range(2)
    ]
    assert sorted(passed) == sorted(map(tuple, expected))
    for us in passed:
        # Every known gate on the winning tables is affine in the four bits.
        assert all(u[x ^ y] == u[x] ^ u[y] ^ u[0] for u in us for x in identity for y in identity)
    print(
        f"slots={len(weights)} pairings=15 surviving anchor checks={tried} all checks={len(passed)}"
    )


def memory():
    n = 16
    # Q8 x C2 with the last bit the extra central generator.
    names = [x for x in range(n) if not (x & 4)]

    def f(s):
        return names[s.bit_length() - 1] if s and s & (s - 1) == 0 else 0

    def U(i, v):
        s, g = v
        old = f(s)
        t = s ^ (1 << i)
        bit = (bin(s & ((2 << i) - 1)).count("1") % 2) * 4
        inv = old ^ 4 if old & 3 else old
        return t, mul(bit ^ f(t), mul(inv, g))

    def z(v):
        return v[0], v[1] ^ 4

    m = len(names)
    assert all(U(i, (0, 0))[1] == names[i] for i in range(m))
    states = list(product(range(1 << m), range(n)))
    for v in states:
        for i in range(m):
            assert U(i, U(i, v)) == z(v)
            for j in range(i):
                assert U(i, U(j, v)) == z(U(j, U(i, v)))
    assert mul(1, 2) != mul(2, 1)
    assert mul(8, 8) == 0
    for wt in (P3, P4):
        assert not probe(
            wt, tuple(k ^ 4 for k in range(n)), tuple(range(n)), tuple(mul(8, k) for k in range(n))
        )
    print(
        f"extra memory: {m} roles, {len(states)} starts; post-loss central generator fails both tests"
    )


if __name__ == "__main__":
    local()
    for wt in (P3, P4):
        count(wt)
    memory()
