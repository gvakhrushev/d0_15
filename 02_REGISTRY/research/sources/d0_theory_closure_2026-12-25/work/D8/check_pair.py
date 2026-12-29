"""PAIR_RU. Exact reversible two-address experiments, Python 3 standard library."""

from fractions import Fraction as Q
from itertools import combinations, product


def bits(g):
    return tuple((g >> k) & 1 for k in range(4))


def dot(x, y):
    a, b, c, d = bits(x)
    A, B, C, D = bits(y)
    return x ^ y ^ ((a * (A ^ B ^ D) ^ b * B) << 2)


def second(x):
    a, b, c, d = bits(x)
    inv = dot(x, dot(x, x))
    return dot(4 * (1 ^ d) ^ 8 * (b ^ d), inv)


def build(m):
    group = list(product(range(16), range(m)))

    def mul(x, y):
        return dot(x[0], y[0]), (x[1] + y[1]) % m

    def side(x):
        return 1 ^ (x[0] >> 3)

    def beta(x):
        return second(x[0]), (-x[1]) % m

    def bit(x):
        return (x[0] >> 2) & 1

    return group, mul, (0, 0), (4, 0), side, beta, bit


def dic():
    group = list(product(range(6), range(2)))

    def mul(x, y):
        i, j = x
        k, side = y
        return (i + (-1) ** j * k + 3 * j * side) % 6, j ^ side

    def side(x):
        return 1

    z = (3, 0)

    def beta(x):
        u = next(y for y in group if mul(x, y) == (0, 0))
        return mul(z, u)

    def bit(x):
        return int(x[0] >= 3)

    return group, mul, (0, 0), z, side, beta, bit


def Q8(side_outside):
    group = list(range(8))

    def side(q):
        return 1 if q in (0, 4) else side_outside

    def beta(q):
        return q if side(q) and q not in (0, 4) else q ^ 4

    def bit(q):
        return (q >> 2) & 1

    return group, dot, 0, 4, side, beta, bit


def run(data, label, family):
    group, mul, one, z, side, beta, bit = data
    n = len(group)
    # Independent check of composition, inverse action, pairing and old difference.
    prod = {(a, b): mul(a, b) for a, b in product(group, repeat=2)}
    assert all(prod[prod[a, b], c] == prod[a, prod[b, c]] for a, b, c in product(group, repeat=3))
    assert all(prod[one, a] == prod[a, one] == a for a in group)
    assert all(any(prod[x, y] == prod[y, x] == one for y in group) for x in group)
    assert any(bit(prod[x, y]) != bit(prod[y, x]) for x, y in product(group, repeat=2))
    partner = {q: prod[z, q] for q in group}
    assert all(partner[partner[q]] == q and bit(partner[q]) != bit(q) for q in group)
    places = list(product(range(2), group))
    U = {q: {(i, g): (i ^ side(q), prod[beta(q) if i else q, g]) for i, g in places} for q in group}
    back = {q: {y: x for x, y in U[q].items()} for q in group}
    assert all(len(back[q]) == 2 * n and U[q][0, one][1] == q for q in group)
    assert all(len({U[q][x] for q in group}) == n for x in places)
    for q, (i, g) in product(group, places):
        j, h = U[q][i, g]
        assert U[partner[q]][i, g] == (j, partner[h])
        assert U[one][U[one][i, g]] == (i, partner[g])
        assert all(U[q][i, prod[g, a]] == (j, prod[h, a]) for a in group)
    eq_inv = all(U[partner[q]] == back[q] for q in group)
    assert eq_inv == (family != "counterexample")
    if family == "counterexample":
        assert U[z] == back[one]
        assert back[(9, 0)][0, one][1] != (9 ^ 4, 0)
    if family == "counterexample" and n == 16:

        def code(x):
            return x[1][0] + 16 * x[0]

        for q in group:
            A = {code(x): code(U[q][x]) for x in places}
            assert all(A[x ^ y] ^ A[x] ^ A[y] ^ A[0] == 0 for x, y in product(A, repeat=2))
    errors = []
    for q, r in combinations(group, 2):
        if r == partner[q]:
            continue

        def path(x):
            return back[r][U[q][x]]

        def reverse(x):
            return back[q][U[r][x]]

        assert all(reverse(path(x)) == path(reverse(x)) == x for x in places)
        # Actual received data before and after the path, both orientations.
        forward = {(bit(g), path((0, g))) for g in group}
        backward = {(bit(g), reverse((0, g))) for g in group}
        assert len(forward) == len(backward) == n
        hits = len(forward & backward)
        a, t = path(path((0, one)))
        assert a == 0 and hits == sum(bit(g) == bit(prod[t, g]) for g in group)
        if family == "counterexample":
            assert t[0] in (0, 4, 12)
            assert hits == n * int(t[0] == 0)
        errors.append(Q(hits, 2 * n))
    assert len(errors) == n * (n - 2) // 2
    mean = sum(errors) / len(errors)
    if family == "counterexample":
        assert mean == Q(n - 16, 16 * (n - 2))
    elif family == "sharp":
        assert set(errors) == {Q(0), Q(1, 6)} and mean == Q(1, 15)
    else:
        assert not any(errors)
    print(
        label,
        "n",
        n,
        "tests",
        len(errors),
        "inverse",
        eq_inv,
        "max error",
        max(errors),
        "mean",
        mean,
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O and PYTHONOPTIMIZE")
    for m in [1, 2, 3]:
        run(build(m), "extension", "counterexample")
    run(dic(), "dicyclic", "sharp")
    for sign in (0, 1):
        run(Q8(sign), "quaternion", "exact")
    assert min(Q(n - 4, 2 * n * (n - 2)) for n in [6, 10, 14]) > Q(1, 128)
    assert min(Q(1, 120), Q(1, 90), Q(1, 112)) > Q(1, 128)
    assert Q(18 - 16, 16 * (18 - 2)) == Q(1, 128)
