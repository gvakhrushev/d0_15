"""Finite controls for DIRECTION and INTERVALS. No calls to a simulator of limits."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from one_bit import d8_module
import mpmath as mp


def rates():
    for r in (3, 5, 9, 10):
        a, b = 2**r, 2 ** (r + 1)
        h = sum(Q(1, j) for j in range(a, b))
        low = sum(Q(1, j) for j in range(r * r, (r + 1) ** 2))
        assert Q(1, 2) < h < 1 and low < Q(2 * r + 1, r**2)
        # Test (7), a tent of height 1 despite a uniformly small edge bound.
        c = Q(1, 8)
        left = Q()
        last = Q()
        peak = Q()
        for j in range(a, b + 1):
            t = min(1, left / c, (h - left) / c)
            if j > a:
                assert abs(t - last) <= Q(1, j - 1) / c
            peak = max(peak, t)
            last = t
            left += Q(1, j)
        assert peak == 1 and last == 0
        print(
            "r",
            r,
            "harmonic gaps square, geometric %.7f %.7f" % (low, h),
            "hidden peak",
            peak,
        )
    old = 1
    j = 24
    d = 2
    for _ in range(71):
        # Lambda grows as j^2. Frequency update used in ROTATING, section 3.
        if 2 ** (4 * (d + 1)) <= j * j and 10 * (d + 1) <= j:
            d += 1
        f = 2 ** (j - d)
        for n in range(j, j + d + 1):
            s = Q(2 ** ((n * n).bit_length() - 1), 2**n)
            assert f * s >= 1 and (f * s).denominator == 1
            if old > 1:
                assert old * s >= 1 and (old * s).denominator == 1
        old = f
        j += d
    print("dyadic endpoint periods, 71 blocks checked")


def transfer():
    # Exact check of all fine cells of the difference in (4).
    for p in (2, 4, 8):
        grid = range(4 * p)
        for v in (-3, -1, 1, 3):
            u = lambda i: Q(((i % (4 * p)) ** 2 + 5 * i) % (4 * p), p)
            a = lambda i: p * (u(i + v) - u(i))
            coarse = lambda i: u(p * (i // p))
            for i in grid:
                diff = a(i) - (coarse(i + p * v) - coarse(i))
                corr = (u(i + p * v) - coarse(i + p * v)) - (u(i) - coarse(i))
                shifted = a(i) - sum(a(i + l * v) for l in range(p)) / p
                assert diff == shifted + corr
    print("signed transfer identity across 2,4,8 fine cells and V=+-1,+-3")


def data(n, frequency, center, correct):
    # Rotate the mean to the second field.  atan is taken on the principal
    # branch after removal of complete periods. The sampled stencils stay
    # in the open central quarter of the remaining period.
    M = n**6

    @lru_cache(None)
    def sample(i, digits):
        with mp.workdps(digits):
            c, A, s = mp.mpf(1) / 4, mp.mpf(3) / 4, mp.mpf(5) / 4
            u = mp.mpf(i) / n
            N = int(mp.nint(frequency * u))
            w = 2 * mp.pi * (frequency * u - N)
            assert abs(w) < mp.pi / 2
            t = A * mp.sin(w)
            z = c * (1 + mp.j * t) / (1 - mp.j * t)
            real = 2 / s * mp.atan(s * mp.tan(w)) - w + N * 2 * mp.pi * (2 / s - 1)
            imag = 2 / s * (mp.atanh(A / s) - mp.atanh(A * mp.cos(w) / s))
            phi = (
                c * imag / (2 * mp.pi * frequency),
                c * real / (2 * mp.pi * frequency),
            )
            y = (mp.im(z), mp.re(z))
            b = mp.cos(mp.sqrt(mp.mpf(3) / 2) * c * u)
            return b, phi, y

    @lru_cache(None)
    def issue(j, digits):
        with mp.workdps(digits):
            b, phi, l = sample(j, digits)

            def slope(e, a):
                return sample(j + e, digits)[2][a]

            nearest = lambda x: int(mp.nint(M * x))
            row = [0] * 74
            row[0:2] = M, M // 2
            row[4:6] = -M, M // 2
            row[10] = row[15] = nearest(b)
            db = (sample(j + 1, digits)[0] - sample(j - 1, digits)[0]) / 2
            for a in (0, 1):
                lo = 16 + 24 * a
                row[64 + a] = nearest(mp.exp(phi[a]))
                row[66 + 4 * a : 68 + 4 * a] = [nearest(2 * l[a])] * 2
                longitudinal = (l[a] + slope(1, a)) / 2
                transverse = l[a]
                if correct:
                    lap = lambda q: slope(q - 1, a) + slope(q + 1, a) - 2 * slope(q, a)
                    longitudinal -= 3 * (lap(0) + lap(1)) / 8
                    transverse += lap(0) / 2
                row[lo] = nearest(-longitudinal / n)
                w = nearest((db + b * transverse / n) / 2)
                for r in (2, 3):
                    pos = lo + 6 * r + r - 1
                    row[pos], row[pos + 2] = w, -w
            assert max(map(abs, row)) + 1 < 8 * M
            return tuple(row)

    def read(x):
        j = center + x[0] // 2
        a = issue(j, 64)
        assert a == issue(j, 91)
        return a

    return read


def prices():
    rec = d8_module("check_record")
    markers = rec.original.late_marker_table()
    assert 2 / Q(5, 4) - 1 == Q(3, 5)
    assert (Q(3, 16) / (3 * Q(3, 20) ** 2)) == Q(25, 9)
    print("Ric_uu=3/16 T_uu=27/400 kappa=25/9")
    for n, f in ((4**7, 16), (4**9, 32), (4**10, 64)):
        for child, where in product((False, True), (0, 1)):
            width = n * (4 if child else 1)
            k = f * (1 + int(child))
            base = width // 16
            offset = where * (width // (32 * k))
            raw = data(width, k, base + offset, True)
            rows, slots, _, missed = rec.issued(width, markers, raw)
            ratio = max(abs(w) for p in rows for w in p) / slots
            assert not any(missed), (width, k, where, ratio, missed)
            if not where:
                for d in (-1, 0, 1):
                    assert raw((2 * d * width // f, 0, 0, 0))[64] == width**6
            else:
                assert raw(rec.zero)[64] != width**6
            print(
                "n",
                width,
                "frequency",
                k,
                "offset",
                where,
                "max/tol %.9f" % ratio,
                "148/148",
            )
        raw = data(n, f, n // 16, False)
        missed = rec.issued(n, markers, raw)[3]
        assert missed == [[46, 53, 55, 60, 62]] * 2
        print(" uncorrected angles refused", missed)


if __name__ == "__main__":
    rates()
    transfer()
    prices()
