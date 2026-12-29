"""First V.  All tests use finite permutations; no probability cutoff."""

from itertools import product


AA, AB, BA, BB = range(4)
BITS = range(2)
H = tuple(product(range(4), repeat=2))
Y = tuple(product(BITS, H))
WORDS = tuple(product(Y, BITS))


def switch(a, c, h, m, armed):
    return (c, a) if armed and h[m] == BA else (a, c)


def change(h, i):
    assert h[i] in (AB, BA)
    ans = list(h)
    ans[i] ^= 3
    return tuple(ans)


def run(word, m, inside, z, lam, tau, feed, table, enabled, sabotage=False):
    """Perform W, correction on barred bits, C_* and W. Direct and inverse
    assignments cancel. The four table bits allow arbitrary other B values
    as a function of holder and feed, including on invalid claims.
    """
    (a, h), c = word
    valid = enabled and all(pair in (AB, BA) for pair in h)
    armed = valid and inside and z == 0
    beta, carried = switch(a, c, h, m, armed)
    turned = z ^ tau[beta] ^ lam
    b = (table >> (2 * beta + feed)) & 1
    if armed and not turned:
        b = m ^ int(sabotage)
    if valid and not turned:
        h = change(h, 1 - b)
    a, c = switch(beta, carried, h, m, armed)
    return (a, h), c


def relative(y, m, inside, z, lam, tau, enabled):
    """Prediction from the two physical barred orders only."""
    a, h = y
    if (enabled and inside and z == 0 and h[m] == BA
            and h[1 - m] in (AB, BA)
            and ((lam == tau[0]) != (lam == tau[1]))):
        return a, change(h, 1 - m)
    return y


def inspect():
    total = defects = whole = 0
    for m, inside, z, lam, tau, table, enabled in product(
            BITS, BITS, range(4), range(4), product(range(4), repeat=2),
            range(16), BITS):
        rel = {y: relative(y, m, inside, z, lam, tau, enabled) for y in Y}
        for feed in BITS:
            v = {x: run(x, m, inside, z, lam, tau, feed, table, enabled)
                 for x in WORDS}
            assert all(v[v[x]] == x for x in WORDS)
            assert all(u[0] == y[0] and d == c for (y, c), (u, d) in v.items())
            # Pair inverse images after deleting the output c.
            inv = {out: x for x, out in v.items()}
            moved = 0
            for u in Y:
                y, c = inv[u, 0]
                other, d = inv[u, 1]
                assert (c, d) == (0, 1) and other == rel[y]
                moved += (y != other)
            assert moved == 4 * int(enabled and inside and z == 0 and
                                    ((lam == tau[0]) != (lam == tau[1])))
            if tau[0] == tau[1]:
                assert all(v[y, 0][0] == v[y, 1][0] for y in Y)
                whole += 1
            total += 1
            defects += moved
    print("blocks", total, "basis inputs", total * len(WORDS),
          "common order blocks", whole, "changed visible pairs", defects)


def small_block():
    # First: two disjoint transpositions on 32 visible basis names.
    # Count matrix-unit orbits in the full operator space and in its diagonal.
    tau = (1, 2)
    left = {y: run((y, 0), 0, True, 0, 1, tau, 0, 7, True)[0] for y in Y}
    right = {y: run((y, 1), 0, True, 0, 1, tau, 0, 7, True)[0] for y in Y}
    diff = {y: left[right[y]] for y in Y}
    assert all(diff[y] == relative(y, 0, True, 0, 1, tau, True) for y in Y)
    pairs = {(min(y, diff[y]), max(y, diff[y])) for y in Y}
    entries = {min((y, x), (diff[y], diff[x])) for y in Y for x in Y}
    assert len(pairs) == 30 and len(entries) == 30**2 + 2**2
    print("unequal orders: diagonal dimension", len(pairs),
          "matrix dimension", len(entries))

    # Second: with a common order only the timing of the borrowed cell
    # can simulate an arbitrary externally supplied predicate.
    x = ((1, (AB, AB)), 0)
    for bit in BITS:
        v = [run(x, 0, True, feed * bit, 1, (1, 1), feed, 0, True)
             for feed in BITS]
        assert all(out[0][0] == 1 for out in v)
        assert int(v[0][0][1][1] != v[1][0][1][1]) == bit
        assert all(run(out, 0, True, feed * bit, 1, (1, 1), feed, 0, True)
                   == x for feed, out in enumerate(v))
    bad = run(x, 0, True, 0, 1, (1, 1), 0, 0, True, sabotage=True)
    assert bad[0][0] != x[0][0] and bad[1] == x[0][0]
    print("two feeds: original error 0, premature h difference 0 or 1,"
          " returned h difference 0, sabotaged old letter error 1")


def signs_and_midpoints():
    from fractions import Fraction as F

    # Two allowed omissions see all three positions of a current copy.
    mask = 7
    def same_pair(a, b):
        return all(((a ^ b) & (mask ^ (1 << j))) == 0 for j in (0, 1))

    for a, b in product(range(8), repeat=2):
        assert same_pair(a, b) == (a == b)
        for k in range(3):
            assert not (same_pair(a, b) and same_pair(a ^ (1 << k), b))

    # Spatial edges in the preparation with d_0=1/4, f(0)=1.
    n = 64
    h = F(1, n)
    delta = h / 4

    def ell(sign):
        f = 1 + sign * delta
        w = f**-2 + 7 * delta**2 * f**-4
        return F(int(n**6 * w), n**6)

    def basis(i):
        return [F(i == j) for j in range(4)]

    def linear(i, sign, u, inverse=False):
        # M_sign, or its inverse. Time has the additional frame factor.
        scale = ell(sign) / ell(0)
        f = 1 + sign * delta
        if inverse:
            scale, f, sign = 1 / scale, 1 / f, -sign
        v = [scale * f * u[0], 0, 0, 0]
        for j in range(1, 4):
            k = 1 + (j - 1 + sign) % 3
            factor = 1 if (j == i) == (k == i) else -1
            v[k] = scale * factor * u[j]
        return v

    for i in range(1, 4):
        r = basis(i)
        gap = [F(0)] * 4
        test = [-2 * t for t in r]
        for sign in (-1, 1):
            for j in range(4):
                u = linear(i, sign, basis(j), True)
                assert linear(i, sign, u) == basis(j)
            col = linear(i, sign, r)
            point = linear(i, sign, [-sign * h * t / 2 for t in r])
            for k in range(4):
                shift = sign * h * (r[k] + col[k]) / 2
                assert shift + point[k] == sign * h * r[k] / 2
                gap[k] += sign * shift
                test[k] += col[k]
        assert test[i] == -2
        assert all(gap[k] - 2 * h * r[k] == h * test[k] / 2 for k in range(4))
    print("two omissions: 192 changed endpoints; 6 exact midpoints,"
          " 24 inverse columns, longitudinal responses -2 -2 -2")


if __name__ == "__main__":
    inspect()
    small_block()
    signs_and_midpoints()
