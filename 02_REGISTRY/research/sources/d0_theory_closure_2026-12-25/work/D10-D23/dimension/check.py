"""Д10–12. Списки, точные знаки обеих секущих и полный возврат.

Стандартная библиотека. В формулах полей до округления используются
точные рациональные интервалы. Все вердикты и границы проверены в Q.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
from math import factorial, isqrt


def threshold(d, n):
    roots = (n // 16) ** d
    c = d * (d - 1) * factorial(d) * 8 ** (d - 1) // 2
    trial = F(8 * c * roots * n ** 8 * isqrt(n), 9)
    assert isqrt(n) ** 2 == n and trial.denominator == 1
    T = int(trial)
    G = 16 * d * (d - 1) * factorial(d) * (16 * T) ** (d - 1) * roots
    gain = F(16 * (2 * T) ** d, n ** 8)
    assert gain.denominator == 1 and G / gain == F(9, 8 * isqrt(n))
    # Ложная единица при сдвиге h²/4 и реальном шаге 1/M.
    assert T % (4 * n ** 8) == 0
    rho = F(T, 8 ** d * d * factorial(d) * roots * n ** 8)
    assert rho == F((d - 1) * isqrt(n), 18) and rho > 1
    # Ненулевой проходящий отклик той же величины при d=4 и d=9.
    alpha = F(3, 4 * (d - 1))
    assert (alpha * n ** 4).denominator == 1
    assert (alpha * T / n ** 9).denominator == 1
    raw = (d - 1) * alpha / (4 * n)
    assert raw * gain / G == F(1, 6 * isqrt(n))
    return T


def schedule():
    n = 256
    for d, multiplier in ((4, 1), (9, 2835)):
        T = threshold(d, n)
        assert T == multiplier * n ** (d + 8) * isqrt(n)
        print("schedule", "d", d, "T/(n^(d+8) sqrt(n))", multiplier,
              "false", F((d - 1) * isqrt(n), 18), "cap", F(9, 8 * isqrt(n)),
              "pulse", F(1, 6 * isqrt(n)))


def deficit(columns, z):
    counts = [Counter(zip(z, col)) for col in columns]
    return sum(max(c[t, 1] for c in counts) - min(c[t, 1] for c in counts)
               for t in set(z))


def matching():
    # Прямой перебор всех таблиц при 3 версиях, размеры классов 2 и 2.
    z = (0, 0, 1, 1)
    freedom = [p for p in permutations(range(4)) if tuple(z[j] for j in p) == z]
    rows = list(product((0, 1), repeat=4))
    for a, b, c in product(rows, repeat=3):
        optimum = min(sum(len({a[j], b[p[j]], c[q[j]]}) > 1 for j in range(4))
                      for p, q in product(freedom, repeat=2))
        assert optimum == deficit((a, b, c), z)
    # Пример, где всякая пара укладывается в G, все версии вместе — нет.
    z = (0, 0, 1, 1, 2, 2)
    cases = ([1, 0, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0],
             [0, 0, 0, 0, 1, 0])
    assert all(deficit(pair, z) == 2 for pair in combinations(cases, 2))
    assert deficit(cases, z) == 3
    print("joint matching", len(rows) ** 3, "tables; pairwise 2, jointly 3")


ROLES = ((0, 1), (0, 0), (1, 0), (1, 1))
SIGNS = (-1, 1)
AXES = range(4)
ETA = ((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1))


def mark(i, j, s, t):
    return ROLES[i][(1 + s) // 2] == ROLES[j][(1 - t) // 2]


def colors():
    dist = Counter()
    for i, j in permutations(AXES, 2):
        c = {}
        for s, t in product(SIGNS, repeat=2):
            flag = mark(i, j, s, t)
            dist[flag] += 1
            c[s, t] = int(flag) + int(mark(j, i, t, s))
        if i in (0, 2):
            assert sum(c.values()) == 4
            assert all(c[s, t] == c[-s, -t] for s, t in c)
    assert dist == {True: 20, False: 28}
    print("MARK paths", dist[True], "of", sum(dist.values()))


def nearest(x, n):
    return F((2 * n * x.numerator + x.denominator) // (2 * x.denominator), n)


def root_bound(x, scale, upper):
    k = isqrt(x.numerator * scale * scale // x.denominator)
    return F(k + upper, scale)


def interval(a, b, f, M, radical=False):
    """Округлить a+b√f либо √(a+b√f), доказав единственность разряда."""
    width = M * 10 ** 14
    lo, hi = sorted(a + b * root_bound(f, width, side) for side in (0, 1))
    if radical:
        lo, hi = root_bound(lo, width, 0), root_bound(hi, width, 1)
    assert nearest(lo, M) == nearest(hi, M)
    return nearest(lo, M)


def matrix(rule):
    return tuple(tuple(rule(i, j) for j in AXES) for i in AXES)


ID = matrix(lambda i, j: int(i == j))
ZERO = matrix(lambda i, j: 0)
U2 = matrix(lambda i, j: int(i == j) + 2 * int((i, j) == (0, 1)))


def transpose(m):
    return tuple(zip(*m))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b) if x and y)


def multiply(a, b):
    bt = transpose(b)
    return tuple(tuple(dot(row, col) for col in bt) for row in a)


@lru_cache(None)
def inverse_det(mat):
    a = [[F(x) for x in line + basis] for line, basis in zip(mat, ID)]
    det = F(1)
    for j in AXES:
        k = next(k for k in range(j, 4) if a[k][j])
        if k != j:
            a[k], a[j] = a[j], a[k]
            det = -det
        pivot = a[j][j]
        det *= pivot
        a[j] = [x / pivot for x in a[j]]
        for i in AXES:
            if i != j and a[i][j]:
                a[i] = [x - a[i][j] * y for x, y in zip(a[i], a[j])]
    return tuple(tuple(row[4:]) for row in a), det


def skew(i, j):
    return matrix(lambda r, c: int((r, c) == (i, j)) - int((r, c) == (j, i)))


def plus(a, factor, b):
    return matrix(lambda i, j: a[i][j] + factor * b[i][j])


def shift(x, i, s):
    return tuple(z + s * (k == i) for k, z in enumerate(x))


ORIGIN = (0,) * 4


class Record:
    """Формулы (Ск21–23, 35) в базисе 01,00,10,11. Угловая буква Kη."""

    def __init__(self, n, layer, profile=1, meter=0, active=False, original=False):
        self.n, self.M, self.T = n, n ** 6, threshold(4, n)
        self.layer, self.profile, self.meter = layer, profile, meter
        self.active = active
        self.eta = matrix(lambda i, j: int(i == j) * (1 if i == 0 else -1)) if original else ETA

    def coord(self, x):
        if self.profile == 3:
            return F(2 * (self.layer + x[0] + x[1]) - x[2], 2 * self.n)
        return F(self.layer + x[0] + (2 * x[1] if self.active else 0), self.n)

    @lru_cache(None)
    def wave(self, t):
        if self.profile == 3:
            u, b = t, F(1)
        elif self.profile == 1:
            u, b = t + t * abs(t) / 2, 1 + abs(t)
        else:
            u, b = t + abs(t) ** 3 / 3, 1 + t * abs(t)
        v = max(F(0), 12 * (abs(u) - F(1, 64)))
        assert not v or self.eta == ETA
        f = 1 + v ** 16
        odd = 1 if (u >= 0) == (self.meter == 0) else 3
        # Φ = odd/2 asinh(v^8). Величины ниже до округления.
        multiplier = odd * (1 if u >= 0 else -1) * 48 * v ** 7
        dsigma = -(1 if u >= 0 else -1) * 192 * v ** 15 / f
        return b, v, f, odd, multiplier, dsigma

    @lru_cache(None)
    def node(self, x):
        n, M = self.n, self.M
        t = self.coord(x)
        if self.profile == 0:
            # Плоский контроль Y^0=t+t²x¹. Начало имеет x¹=0.
            e = plus(ID, t ** 2, matrix(lambda i, j: int(i == 0 and j == 1)))
            e = plus(e, 2 * t * x[1] / n, matrix(lambda i, j: int(i == j == 0)))
            return e, F(1), ORIGIN
        b, v, f, odd, multiplier, _ = self.wave(t)
        e = matrix(lambda i, j: nearest((b if i == 0 else 1) / f, M) if i == j else 0)
        if self.active:
            assert not v
            e = multiply(e, U2)
        # exp(2Φ) = (v⁸+√f)^odd.
        a, c = (v ** 8, 1) if odd == 1 else (3 * f * v ** 8 + v ** 24, f + 3 * v ** 16)
        ell = interval(a, c, f, M, True)
        if self.meter == 0 and abs(t) == F(1, n):
            ell += F(1 if t > 0 else -1, 4 * n * n)
        dual = (F(-1, 2), 1, 1, 0) if self.profile == 3 else (0, 0, 1, 0)
        y = tuple(interval(0, 4 * multiplier * c, f, M) for c in dual)
        return e, ell, y

    @lru_cache(None)
    def connection(self, x, i):
        if self.profile == 0 or self.active:
            return ZERO
        t = (self.coord(x) + self.coord(shift(x, i, 1))) / 2
        b, _, f, _, multiplier, dsigma = self.wave(t)
        weight = (b if i == 0 else F(1)) / self.n
        dual = (F(-1, 2), 1, 1, 0) if self.profile == 3 else (0, 0, 1, 0)
        angle = ZERO
        for j, c in enumerate(dual):
            if j != i and c:
                c *= 1 if i < j else -1  # округляем именно верхний треугольник
                coeff = interval(weight * dsigma * c, weight * multiplier * c / f, f, self.M)
                angle = plus(angle, coeff, skew(min(i, j), max(i, j)))
        return angle

    @lru_cache(None)
    def edge(self, x, i, s, W):
        y = shift(x, i, s)
        ex, a, _ = self.node(x)
        ey, b, _ = self.node(y)
        K = multiply(W, self.eta)
        left = plus(ID, F(-s, 2), K)
        right = plus(ID, F(s, 2), K)
        R = multiply(inverse_det(left)[0], right)
        B = plus(ZERO, b / a, R)
        d = tuple(row[i] for row in ey)
        return tuple(B[k] + (F(s, 2 * self.n) * (ex[k][i] + dot(B[k], d)),)
                     for k in AXES) + ((0, 0, 0, 0, 1),)

    @lru_cache(None)
    def loop(self, x, i, j, s, t, change, delta):
        """Произведение двух путей. change=(ось, r, c) или (−1, компонент, 0) для y."""
        e, _, y = self.node(x)
        beta, det = inverse_det(e)
        H = None
        start = x
        touched = 0
        for k, sign in ((i, s), (j, t), (i, -s), (j, -t)):
            low = x if sign == 1 else shift(x, k, -1)
            W = self.connection(low, k)
            if low == ORIGIN and k == change[0]:
                W = plus(W, F(delta, self.M), skew(*change[1:]))
                touched += 1
            G = self.edge(x, k, sign, W)
            H = G if H is None else multiply(H, G)
            x = shift(x, k, sign)
        assert x == start
        if change[0] == -1:
            assert start == ORIGIN
            y = tuple(y[k] + F(delta * (k == change[1]), self.M) for k in AXES)
        else:
            assert touched == 1
        Z = multiply(self.eta + (y,), transpose(beta))
        V = multiply(H[:4], Z)
        assert all(abs(x) < 8 for row in V for x in row)
        hat = matrix(lambda a, b: nearest(V[a][b], self.T))
        answer = dot(beta[i], transpose(hat)[j]) - dot(beta[j], transpose(hat)[i])
        return s * t * det * answer

    def response(self, change, delta):
        i0 = change[0]
        terms = Counter()
        if i0 == -1:
            pairs = combinations(AXES, 2)
        else:
            pairs = ((i0, j) for j in AXES if i0 != j)
        for i, j in pairs:
            for s, t in product(SIGNS, repeat=2):
                p = shift(ORIGIN, i, int(s < 0))
                starts = (ORIGIN,) if i0 == -1 else (p, shift(p, j, -t))
                for word in ((i, j, s, t), (j, i, t, s)):
                    for x in starts:
                        old = self.loop(x, *word, change, 0)
                        new = self.loop(x, *word, change, delta)
                        raw = (new - old) * self.M * self.n ** 2 / 32
                        terms["full"] += raw
                        if mark(*word):
                            terms["mark"] += raw
                        if t == 1:
                            terms["one_sign"] += raw
                        if j == 0:
                            terms["plane"] += raw
        return terms

    def clear(self):
        for method in (self.wave, self.node, self.connection, self.edge, self.loop, inverse_det):
            method.cache_clear()


def pulse_and_shear():
    for profile in (1, 2):
        for n in (256, 1024):
            old = Record(n, 0, profile)
            cap = F(9, 8 * isqrt(n))
            rho = F(1, 6 * isqrt(n))
            for side in SIGNS:
                y = old.response((-1, 0, 0), side)["full"]
                assert abs(y) == F(3, 16 * n) and abs(y) / cap == rho < 1
                assert (1 + F(old.T, old.M)) / rho == 6 * (isqrt(n) + n ** 7)
                for i in AXES:
                    for a, b in combinations(AXES, 2):
                        rows = old.response((i, a, b), side)
                        assert abs(rows["full"]) < cap
                        if i in (0, 2):
                            assert 12 * abs(rows["mark"]) < 5 * cap
                            assert 12 * abs(rows["full"] - rows["mark"]) < 7 * cap
            old.clear()
            start = int(profile == 1)
            changed = Record(n, start, profile, active=True)
            plus_value = -F(n, 2) if profile == 1 else F(1)
            for side in SIGNS:
                raw = changed.response((2, 2, 1), side)["full"]
                assert raw == side * plus_value and abs(raw) > cap
            changed.clear()
            diag = Record(n, start, profile, active=True, original=True)
            for side in SIGNS:
                assert diag.response((2, 2, 1), side)["full"] == side * plus_value
            diag.clear()
            print("profile", profile, "n", n, "rho", rho, "U2 positive K", plus_value,
                  "omega", plus_value / n)


def smooth_colors():
    n = 1024
    flat = Record(n, n // 64, 0)
    for side in SIGNS:
        r = flat.response((2, 2, 1), side)
        error = F(1, n ** 3)
        assert abs(r["one_sign"] - F(side, 4)) < error
        assert abs(r["plane"] + side * n // 64) < error
        assert abs(r["full"]) + abs(r["mark"]) < error
    print("flat n", n, "one sign", round(float(r["one_sign"]), 8),
          "one plane", round(float(r["plane"]), 8))
    flat.clear()
    for n, profile in ((4096, 1), (16384, 3), (65536, 3)):
        cap = F(9, 8 * isqrt(n))
        worst = F(0)
        error = F(0)
        for meter in (0, 15):
            wave = Record(n, n * 7 // 256, profile, meter)
            for i in (0, 2):
                for a, b in combinations(AXES, 2):
                    for side in SIGNS:
                        r = wave.response((i, a, b), side)
                        diff = abs(r["mark"] - r["full"] / 2)
                        worst = max(worst, abs(r["mark"]) * 12 / (5 * cap),
                                    abs(r["full"] - r["mark"]) * 12 / (7 * cap))
                        error = max(error, n * diff)
            wave.clear()
        print("wave", profile, "n", n, "largest quota used", f"{float(worst):.8f}",
              "n |mark-full/2|", f"{float(error):.8f}")
        assert worst < 1
        if profile == 3:
            assert 8 < error < 10


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    schedule()
    matching()
    colors()
    pulse_and_shear()
    smooth_colors()
