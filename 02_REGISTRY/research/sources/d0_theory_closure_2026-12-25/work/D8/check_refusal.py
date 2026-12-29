"""Exact checks of REFUSAL_RU.md on signed group examples. Python 3.9+."""

from fractions import Fraction as F
from itertools import product, permutations
from math import prod
from collections import Counter

one = (0, 0)
Z = (0, 1)


def mul8(g, h, square_p=1, square_r=1):
    v, s = g
    w, t = h
    i, j = v & 1, v >> 1
    k, last = w & 1, w >> 1
    return v ^ w, s ^ t ^ (i * k * square_p) ^ (j * last * square_r) ^ (j * k)


def cycle(*entries):
    out = list(range(4))
    for a, b in zip(entries, entries[1:] + entries[:1]):
        out[a] = b
    return tuple(out)


def mul_perm(g, h):
    return tuple(g[i] for i in h)


def direct(g, h):
    return mul8(g[0], h[0]), mul_perm(g[1], h[1])


def sign(p):
    return (-1) ** sum(a > b for i, a in enumerate(p) for b in p[i + 1 :])


class Register:
    def __init__(self, name, mul, one, z, names):
        self.name = name
        self.mul, self.one, self.z = mul, one, z
        self.names = names
        self.n = len(names)
        self.neg = {a: mul(z, a) for a in names}
        self.inv = {}
        for a in names:
            x = one
            for _ in range(100):
                y = mul(a, x)
                if y == one:
                    self.inv[a] = x
                    break
                x = y
            assert a in self.inv
        self.third = {
            (a, c, d): mul(mul(c, self.inv[a]), d) for a, c, d in product(names, repeat=3)
        }

    def W(self, a, c, d, b):
        f = self.third[a, c, d]
        if f == self.third[a, d, c]:
            return 0
        return int(f == b) - int(f == self.neg[b])

    def table(self):
        table = {u: self.W(*(self.names[i] for i in u)) for u in product(range(self.n), repeat=4)}
        return {u: w for u, w in table.items() if w}

    def unit(self, a, b):
        x = self.mul(a, b)
        return (x == self.one) - (x == self.z)

    def verify(self):
        table = self.table()
        for (a, c, d, b), w in table.items():
            assert len({a, c, d, b}) == 4
            assert table[b, d, c, a] == table[c, a, b, d] == table[d, b, a, c] == w
            assert table.get((b, c, d, a), 0) in (0, -w)
            if a != 0:
                continue
            args = [self.names[i] for i in (a, c, d, b)]
            weights = [3, 1, 2, 2]
            scalar = sum(
                x * y * self.unit(i, j)
                for x, i in zip(weights, args)
                for y, j in zip(weights, args)
            )
            assert 0 <= scalar <= 18
            if scalar == 0:
                for p in permutations(range(4)):
                    assert self.W(*(args[i] for i in p)) == w * sign(p)
        return len(table), len(set(i for u in table for i in u))


def monitor(n, P, slope, W=1):
    # Exact integer powers. q, D_2, m_c, j(1), 2l-4 cancel on both sides.
    root = 1
    while root * root < n:
        root += 1
    assert root * root == n
    M, T, N = n**6, n**12 * root, (n // 16) ** 4
    L = 16 * T
    q, D2 = 32, 3432
    capacity = 192 * q * D2 * N * L**3 * P
    lprime = F(32 * q * D2 * (2 * T) ** 4, n**8)
    jump = F(T, n**2 * M) * slope
    assert jump.denominator == 1
    step = 24 * q * D2 * (2 * T) ** 3 * (2 * jump) * W
    assert step.denominator == 1
    assert step / lprime == F(3, 4) * slope * W
    assert 2 * capacity / lprime == F(3 * P, 64 * root)
    return step > 2 * capacity


def examples():
    base = [(v, 0) for v in range(4)]
    yield Register("Q8", mul8, one, Z, base), 24
    yield Register("D8", lambda a, b: mul8(a, b, 0, 0), one, Z, base), 24
    x = cycle(0, 1)
    y = cycle(0, 1, 2)
    e = cycle()
    s = [e, x, y, mul_perm(y, y), mul_perm(x, y), mul_perm(y, x)]
    yield Register("S3 x C2", direct, (one, e), (Z, e), [(one, g) for g in s]), 108
    full = [(g, k) for g in base for k in (e, x)]
    yield Register("Q8 x C2", direct, (one, e), (Z, e), full), 192
    two = [(g, e) for g in base] + [((1, 0), x), ((2, 0), x)]
    yield Register("two Q8 triples", direct, (one, e), (Z, e), two), 48
    shift = [(g, e if i < 3 else x) for i, g in enumerate(base)]
    yield Register("central shift", direct, (one, e), (Z, e), shift), 0
    p, r = cycle(0, 1, 2), cycle(0, 3, 1)
    extra = [(g, e) for g in base] + [(one, k) for k in (p, r, mul_perm(p, r))]
    yield Register("Q8 and three A4 names", direct, (one, e), (Z, e), extra), 28


def controls_from_table(register, standard):
    """Assemble all 192 acting positions per origin.

    Row 0 is transferred into the coframe at place j. Only the difference
    in this row survives. The old position encoding moves i to B=3 by xor.
    No alternating identity is assumed.
    """
    T, M, n = 64**12 * 8, 64**6, 64
    weighted = 0
    placements = changed = 0
    for meter, (r, t), a, b, choice in product(
        range(2), permutations(range(4), 2), (-1, 1), (-1, 1), range(2)
    ):
        placements += 1
        target, incoming = (r, t) if choice == 0 else (t, r)
        if meter or incoming != 0:
            continue
        changed += 1
        j = target
        # V0 = e0 + d_j y0 e_j, d_j = +/- ab lambda h^2.
        # J e_r = ab e_t, J e_t = -ab e_r.
        j_sign = a * b if choice == 0 else -a * b
        sweep = a * b if r == 0 else -a * b
        delta = F(2 * T * j_sign * sweep, 4 * n**2 * M)
        assert delta.denominator == 1
        mask = j ^ 3
        args = tuple(standard[i ^ mask] for i in range(4))
        assert args[-1] == standard[j]
        weighted += (2 * T) ** 3 * delta * register.W(*args)
    assert placements == 192 and changed == 24
    assert -weighted * n**8 / (32 * (2 * T) ** 4) == F(3, 16) * register.W(*standard)


def check_signed_counts():
    """A full-window aggregate with an independent right origin.

    Use 32 right origins for the first examples of cardinality 8 and 16.
    A,C,D,B have all L old numbers. T here is small to enumerate the colours.
    """
    e, x = cycle(), cycle(0, 1)
    axes = [((v, 0), t) for v in range(4) for t in (e, x)]
    G = Register("colours", direct, (one, e), (Z, e), axes)
    table = G.table()
    L, T = 64, 4
    all_g = axes + [G.neg[a] for a in axes]
    origins = all_g * 2
    for mode in ("all", "split"):

        def count(j, base):
            n = Counter()
            for v, k in product(range(4), range(L)):
                # In A,C,D thresholds yield identical counts in the two colours
                # in split mode. B has an odd threshold in the second test.
                end = L // 2 + (T if v == j and j != 3 else 0)
                end += int(j == v == 3 and not base)
                slots = [2 * v + (k % 2)] if mode == "split" else [2 * v, 2 * v + 1]
                for r in slots:
                    n[r, int(k >= end)] += 1
            return n

        survivors = [count(j, True) for j in range(3)]
        B0, B1 = count(3, True), count(3, False)
        quota = Counter()
        dif = Counter()
        P = 0
        dk = 0
        for (a, c, d, b), w in table.items():
            for sa, sc, sd in product(range(2), repeat=3):
                n = survivors[0][a, sa] * survivors[1][c, sc] * survivors[2][d, sd]
                sb = sa ^ sc ^ sd ^ int(w == -1)
                N = n * (B0[b, 0] + B0[b, 1])
                change = n * (B1[b, sb] - B0[b, sb])
                P += N
                dk += 2 * change
                F0 = G.neg[axes[b]] if sb else axes[b]
                for right in origins:
                    c0 = direct(F0, right)
                    quota[c0] += N
                    dif[c0] += change
        assert sum(dif.values()) * 2 == dk * len(origins)
        assert sum(quota.values()) == P * len(origins)
        assert len(set(dif.values())) == len(set(quota.values())) == 1
        if mode == "all":
            assert P == 192 * L**4
        else:
            assert P == 12 * L**4
            assert dk == (2 * T) ** 3  # One half of the unsplit 2*(2*T)^3.


def check_one_channel():
    """All names, only common signs h and zh. The starts need not be uniform."""
    L, T = 16, 1
    for register, P in examples():
        if register.name not in ("Q8", "D8", "S3 x C2", "Q8 x C2"):
            continue
        if register.name == "Q8 x C2":
            # Pick the Q8 section by a permutation of the unsigned rows.
            indices = [0, 2, 4, 6]
        else:
            indices = [0, 1, 2, 3]
        nx = register.n
        table = register.table()
        count = Counter()
        for a, c, d, b in table:
            count[b] += 1
        assert all(count[b] * nx == P for b in range(nx))
        # Compute total positive receipts for each sign c using the two actual
        # starts, with each survivor exactly an axis at e=I.
        for j in (1, 2, 3):
            mask = j ^ 3
            active = [indices[v ^ mask] for v in range(4)]
            total = Counter()
            diff = Counter()
            for (a, c, d, b), w in table.items():
                for sa, sc, sd in product((0, 1), repeat=3):
                    n = prod(
                        L // 2 + (-1) ** s * T * int(active[i] == v)
                        for i, (v, s) in enumerate(zip((a, c, d), (sa, sc, sd)))
                    )
                    sf = sa ^ sc ^ sd ^ int(w == -1)
                    for joint in (0, 1):
                        claim = b, sf ^ joint
                        total[claim] += n * L
                        if b == indices[j]:
                            diff[claim] += n * (-1) ** sf
            for b in range(nx):
                for sc in (0, 1):
                    assert total[b, sc] == P * L**4 // nx
                    expected = (2 * T) ** 3 * table.get(tuple(active), 0) if b == indices[j] else 0
                    assert diff[b, sc] == expected
        if nx >= 6:
            assert F(256, 9 * nx**2) < 1


def run():
    check_one_channel()
    check_signed_counts()
    for register, expected in examples():
        P, used = register.verify()
        controls_from_table(register, register.names[:4])
        assert P == expected, (register.name, P)
        assert P == 0 or used == register.n
        outcomes = [
            monitor(n, P, slope, int(P != 0))
            for n, slope in [(64, F(1, 4)), (64, F(7, 32)), (256, F(1, 4))]
        ]
        assert outcomes == [0 < P < 32, 0 < P < 28, 0 < P < 64]
        print(
            f"{register.name:24} d={register.n} P={P:3} "
            + " ".join("reject" if v else "pass" for v in outcomes)
        )
    print("Exact checks passed.")


if __name__ == "__main__":
    run()
