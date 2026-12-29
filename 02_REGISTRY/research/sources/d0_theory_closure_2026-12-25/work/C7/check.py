"""C7. Independent oriented-square check. Only Python's standard library."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, permutations, product

AX = range(4)
PAIRS = list(combinations(AX, 2))
ZERO = (0,) * 4


def step(x, i, a):
    return tuple(v + a * int(t == i) for t, v in enumerate(x))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


# Keys: (test, component of z, metric entry or (), doubled exponent).
def record(table, test, j, a, x, bg=None):
    if bg is None:
        table[test, j, (), x] += a
        return
    # (B g)_{row,col} for a test B_{uv}=+1, B_{vu}=-1.
    row, col = bg
    for u, v in PAIRS:
        if row == u or row == v:
            entry = tuple(sorted((v if row == u else u, col)))
            table[test + (u, v), j, entry, x] += a if row == u else -a


def loops():
    out = defaultdict(Q)
    for r, t in permutations(AX, 2):
        for s, u in product((1, -1), repeat=2):
            x = ZERO
            for d, sign in ((r, s), (t, u), (r, -s), (t, -u)):
                end = step(x, d, 2 * sign)
                mid = step(x, d, sign)
                for i, j, direction in ((r, t, 1), (t, r, -1)):
                    factor = Q(s * u * direction, 8)  # 4 times the row
                    for node, p in ((x, 1), (end, -1)):
                        record(out, ('e', i, d), j, factor * sign / 2, node)
                        record(out, ('P',), j, factor * p * mid[i] / 2, node)
                    for l in AX:
                        if mid[l]:
                            record(out, ('K', d), j, -factor * sign * mid[l] / 2, mid, (i, l))
                x = end
            assert x == ZERO
    return {k: a for k, a in out.items() if a}


def symbol():
    out = defaultdict(Q)
    # i*sin(k_i), i*sin(k_i/2), cos^2(k_i/2), cos(k_i), cos(k_i/2)
    def trig(i, order, odd):
        return [(step(ZERO, i, a*order), Q(a if odd else 1, 2)) for a in (-1, 1)]

    def times(left, right):
        return [(add(x, y), a*b) for x, a in left for y, b in right]

    def c2(i):
        return [(ZERO, Q(1, 2))] + [(x, a/2) for x, a in trig(i, 2, False)]

    for r, q in product(AX, repeat=2):
        for x, a in times(trig(r, 2, True), c2(q)):
            record(out, ('e', r, q), q, a, x)
            record(out, ('e', q, q), r, -a, x)
            if r != q:
                record(out, ('P',), r, -a, x)
        for x, a in times(trig(r, 1, False), trig(q, 2, False)):
            record(out, ('K', r), q, a, x, (r, q))
            record(out, ('K', r), r, -a, x, (q, q))
        for x, a in times(trig(r, 1, True), trig(q, 2, True)):
            record(out, ('K', r), q, a/2, x, (r, r))
            record(out, ('K', r), r, -a/2, x, (q, r))
    return {k: a for k, a in out.items() if a}


def check_wave(table, z, g, k, cosine):
    # All exponents of exp(i*q) are integers after moving K to its starting node.
    # Evaluate in the basis (1, i*sin(q)).
    def phase(n):
        a, b = Q(1), Q(0)
        for _ in range(abs(n)):
            a, b = cosine*a - (1 - cosine**2)*b, a + cosine*b
        return (a, b if n >= 0 else -b)

    rows = defaultdict(Q)
    for (test, j, entry, x), a in table.items():
        if test[0] == 'K':
            x = step(x, test[1], -1)
        assert all(v % 2 == 0 for v in x)
        n = sum(v*w for v, w in zip(x, k)) // 2
        for i, b in enumerate(phase(n)):
            rows[test, i] += a * z[j] * (g[entry[0]][entry[1]] if entry else 1) * b
    return {r: a for r, a in rows.items() if a}


def visible(k, j):
    # 'a' is any angle except 0 and pi. Only active axes branch.
    return k[j] != 'p' and (any(k[i] == 'a' for i in AX if i != j)
                            or (k[j] == 'a' and any(k[i] != 'p' for i in AX if i != j)))


def delay(k, j, d, depth=0):
    if visible(k, j):
        return depth
    assert depth < 2
    choices = ['0p' if x == '0' else 'a' for x in k[:d]]
    return max(delay(q + k[d:], j, d, depth + 1) for q in product(*choices))


def full_delay(k, d, depth=0):
    # Without retention of e, stop only where the entire vector is visible.
    if 'a' in k and 'p' not in k:
        return depth
    assert depth < d
    choices = ['0p' if x == '0' else 'a' for x in k[:d]]
    return max(full_delay(q + k[d:], d, depth + 1) for q in product(*choices))


def band_storage():
    # C6, (12). Compare the same two old nodes, separated by 16h.
    def b(t):
        z = min(1, max(0, 16*abs(t) - 1))
        return 1 - z**5*(126 + z*(-420 + z*(540 + z*(-315 + 70*z))))

    for j in (-1, 1):
        x = (24 + Q(j, 3))/256
        discrepancy = sum(2*b(x-Q(2*i+1, 256)) - b(x-Q(4*i+1, 512))
                          - b(x-Q(4*i+3, 512)) for i in range(8))
        assert discrepancy > Q(19, 1000)
        print("C6: x/s", x, "difference of midpoint rules / h", discrepancy)


def main():
    band_storage()
    table = loops()
    assert table == symbol()
    print("Laurent coefficients from 48 loops agree:", len(table))
    for d in range(1, 5):
        levels = [delay(k + ('0',)*(4-d), j, d)
                  for k in product('0pa', repeat=d) if any(x != '0' for x in k) for j in AX]
        whole = max(full_delay(k + ('0',)*(4-d), d)
                    for k in product('0pa', repeat=d) if any(x != '0' for x in k))
        assert whole == d
        print("active axes", d, "cases", len(levels), "max depth", max(levels), "whole vector", whole)
    assert not visible('p000', 1) and not visible('ap00', 1)
    z = [Q(1)] + [Q(-1, 3)]*3
    for shift in (Q(0), Q(1, 4), Q(-1, 8)):
        g = [[shift + (1/z[r] if r == q else Q(0)) for q in AX] for r in AX]
        assert all(sum(row[i]*z[i] for i in AX) == 1 for row in g)
        result = check_wave(table, z, g, (1,)*4, Q(1, 3))
        assert all(test[0] == 'e' for test, i in result) and result
        print("cos(q)=1/3, shift", shift, "nonzero K,P coefficients 0; e cancels across sectors")
        control = check_wave(table, z, g, (1,)*4, Q(1, 2))
        assert any(test[0] == 'K' for test, i in control)
    g = [[int(r == q) * (1 if q == 0 else -1) for q in AX] for r in AX]
    partial = check_wave(table, (1, 0, 0, 0), g, (1, 0, 0, 0), Q(0))
    assert not any(test[0] == 'K' for test, i in partial)
    assert partial[(('P',), 1)] == -3
    print("axis pi/2: K zero, Phi nonzero. Changing cos(q) to 1/2 restores K response.")


if __name__ == '__main__':
    main()
