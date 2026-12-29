"""Fixed source, arbitrary orientation and the three sharp comparisons."""

from fractions import Fraction as F
from itertools import product, combinations
from math import prod


def group(n, half_turn, extra=False):
    """Normal form a^i b^j x^k. b a b^{-1}=a^{-1}."""
    G = tuple(product(range(n), range(2), range(2 if extra else 1)))

    def mul(g, h):
        i, j, k = g
        r, s, t = h
        return ((i+(-1)**j*r+half_turn*j*s) % n, j ^ s, k ^ t)

    for x, y, z in product(G, repeat=3):
        assert mul(mul(x, y), z) == mul(x, mul(y, z))
    assert all(mul(G[0], x) == x == mul(x, G[0]) for x in G)
    inv = {x: next(y for y in G if mul(x, y) == mul(y, x) == G[0]) for x in G}
    return G, mul, inv


def thresholds(gr, means, case):
    G, mul, inv = gr
    probe = (0, 1, 0)
    active = [(mul(x, y), mul(y, x), mul(inv[y], inv[x]))
              for x, y in product(G, repeat=2) if mul(x, y) != mul(y, x)]
    noncentral = {x for x in G if any(mul(x, y) != mul(y, x) for y in G)}
    assert {x for x, y, z in active} == noncentral
    assert {(x, y) for x, y, z in active} == {
        (x, mul(inv[h], mul(x, h))) for x, h in product(G, repeat=2)
        if mul(h, x) != mul(x, h)}
    assert all(inv[x] == z for x, y, z in active)

    def profile(x):
        return tuple(mul(x, y) == mul(y, x) for y in G)

    same = [x for x in G if x in noncentral and profile(x) == profile(probe)]
    plus = {x: (1+F(means(x)))/2 for x in G}

    def same_probability(x, y):
        return plus[x]*plus[y]+(1-plus[x])*(1-plus[y])

    def delta(x, y):
        p = same_probability
        gap = (p(x, x)+p(y, y)-p(x, y)-p(y, x))/2
        assert gap == (plus[x]-plus[y])**2
        return gap

    a = min(delta(x, y) for x, y, z in active)
    b = min(delta(x, z) for x, y, z in active)
    c = min(delta(x, y) for x, y in combinations(same, 2))
    print(f"{case}: exchange={a}, reverse={b}, repeat={c}, class={len(same)}")
    return a, b, c


def boundaries():
    q = group(4, 2)
    sign = lambda x: 1 if x[0] < 2 else -1
    assert thresholds(q, sign, "8") == (1, 1, 1)
    assert thresholds(group(4, 0), sign, "square") == (1, 0, 1)
    assert thresholds(group(4, 2, True),
                      lambda g: F(-3+4*(g[0]//2)+2*g[2], 3),
                      "16") == (F(4, 9), F(4, 9), F(1, 9))
    labels = ((0, -1, -1, 0, 1, 1), (-1, 0, 0, 1, 1, -1))
    assert thresholds(group(6, 3), lambda g: labels[g[1]][g[0]],
                      "12") == (F(1, 4), F(1, 4), 1)
    for a, b, c, d in product((F(i, 3) for i in range(-3, 4)), repeat=4):
        gap = (a-b)*(c-d)/4
        assert ((a+c-b-d)/2)**2 >= 4*gap
    return q


def readings(gr):
    G, mul, inv = gr
    one, z = G[0], (2, 0, 0)
    names = [one, (1, 0, 0), (0, 1, 0), (1, 1, 0)]
    axis = {mul(x, s): j for j, x in enumerate(names) for s in (one, z)}
    value = {mul(x, s): (1 if s == one else -1)
             for x in names for s in (one, z)}

    def outcome(a, c, d):
        x, y = mul(c, mul(inv[a], d)), mul(d, mul(inv[a], c))
        return x if x != y else None

    def scalar(x):
        return value[x] if axis[x] == 0 else 0

    active = order_axis = 0
    per_source = {a: 0 for a in G}
    for a, c, d in product(G, repeat=3):
        u = outcome(a, c, d)
        cc, dd = mul(c, inv[a]), mul(d, inv[a])
        v = outcome(one, cc, dd)
        assert (u is None) == (v is None)
        triple = {axis[x] for x in (a, c, d)}
        assert (u is not None) == (len(triple) == 3)
        if u is None:
            continue
        active += 1
        assert mul(v, a) == u
        back = outcome(a, mul(a, mul(inv[d], a)), mul(a, mul(inv[c], a)))
        assert back == mul(inv[v], a) == mul(z, u) == outcome(a, d, c)
        assert (axis[u] == 0) == (0 not in triple)
        order_axis += axis[u] == 0
        per_source[a] += axis[u] == 0
        basis = (a, c, d, u)
        for i, j in product(range(4), repeat=2):
            observed = scalar(mul(basis[i], basis[j]))
            expected = (1 if axis[basis[i]] == 0 else -1) if i == j else 0
            assert observed == expected
    assert (active, order_axis) == (192, 48)
    assert all(per_source[a] == (0 if axis[a] == 0 else 8) for a in G)
    assert outcome(*names[1:]) == z
    assert outcome(*names[:3]) == names[3]
    print("512 triples, 192 active, 48 with order on the unique positive axis")

    def determinant(values):
        if len(set(values)) != 4:
            return 0
        count = sum(x > y for i, x in enumerate(values) for y in values[i+1:])
        return (-1)**count

    # Standard tuple of columns A,B,C,D oriented by (1,p,q,pq).
    directions = []
    for a, b, c, d in product(G, repeat=4):
        u = outcome(a, c, d)
        charge = int(u == b)-int(u == mul(z, b))
        entries = [a, b, c, d]
        expected = prod(value[x] for x in entries)*determinant([axis[x] for x in entries])
        directions.append((charge, expected))
    ratios = {x*y for x, y in directions if y}
    assert len(ratios) == 1 and 0 not in ratios
    orientation = ratios.pop()
    assert all(x == orientation*y for x, y in directions)
    print(f"4096 signed comparisons, orientation factor {orientation} for (A,B,C,D)")


if __name__ == "__main__":
    readings(boundaries())
