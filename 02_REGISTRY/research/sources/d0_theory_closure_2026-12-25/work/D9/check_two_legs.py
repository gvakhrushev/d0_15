"""Д9. Сличение доставок через тот же детектор, без плавающих порогов."""

from fractions import Fraction as R
from functools import lru_cache
from itertools import product
from math import isqrt
from check_majority import Z, p, q, zero as z0
from issued_rows import original, issued, matrix_reader, unit, zero, add, identity
from check_open_loss import reader
from check_flux_tensor import dataset


def quotient(a, b):
    # (a0 + p*a1)/(b0 + p*b1) with positive denominator
    conjugate = Z(b.a - b.b, -b.b)
    norm = b * conjugate
    assert norm.b == 0 and norm.a
    sign = 1 if norm.a > 0 else -1
    return Z(sign) * a * conjugate, abs(norm.a)


@lru_cache(None)
def detector(sig, z):
    x, y = Z(z.numerator), Z(z.denominator)
    c, d = quotient((p * y + Z(sig) * q * x) ** 2, p * y * y + q * x * x)
    assert z0 <= c <= Z(d)
    # independent evaluation of linear and positive parts in (4)
    assert (y * y + p * x * x) * (c - p * Z(d)) == Z(d) * (Z(2 * sig) * q * x * y - q * q * x * x)
    return c, d


def cut(den, a, b):
    C = 2 * a.a - a.b
    B = a.b
    root = isqrt(5 * B * B)
    if B < 0:
        root = -root - 1
    k = (C + root) // (2 * b)
    assert Z(k * b) <= a and a < Z((k + 1) * b)
    assert 0 <= k <= den
    return k


@lru_cache(None)
def differences(n, ab, a, b):
    den = 16 * n**12 * isqrt(n)
    count = 0
    for sig in (1, -1):
        v, w = detector(sig, ab / 2)
        x, y = detector(sig, a)
        s, t = detector(sig, b)
        i = cut(den, v * Z(den), w)
        j = cut(den, (x * Z(t) + s * Z(y)) * Z(den), 2 * y * t)
        count += abs(i - j)
    return count


def bits(d):
    return 1 << (4 * (2 * d) ** 2 * (d * d + d + 1) - 1).bit_length()


def volume(n, d):
    return bits(d) * 16 * n**12 * isqrt(n)


def flat():
    for d in (3, 4, 5, 7, 9):
        a = bits(d)
        for n in (64, 256, 1024, 4**8, 4**12):
            pairs = list(product(range(d), (-1, 1)))
            total = 0
            for (i, r), (j, s) in product(pairs, repeat=2):
                for k in {i, j}:
                    x = R(r * (i == k), n)
                    y = R(s * (j == k), n)
                    total += 2 * differences(n, x + y, x, y)
            factor = R(total * n * n, volume(n, d))
            # |n^2 d_x - 8 d^2 q^2/A| <= 1/n via exact inequalities
            num, den = factor.numerator, factor.denominator
            diff = Z(num * a) - Z(8 * d * d * den) * q * q
            assert Z(-a * den) < Z(n) * diff < Z(a * den)
            if d == 4:
                assert a == 8192
                assert R(2, 1000) < factor < R(3, 1000)
        print("flat d", d, "types", a, "coefficient multiplier of q^2", R(8 * d * d, a))


def response(n, read):
    word = matrix_reader(n, read)

    @lru_cache(None)
    def run(alpha, path):
        disp = unit[:, 0] * 0
        M = unit
        x = zero
        for i, b in path:
            before = M
            M = M * word(x, alpha, ((i, b),))
            disp += b * (before + M) * unit[:, i] / (2 * n)
            x = add(x, i, 2 * b)
        ratio = R(read(x)[64 + alpha], read(zero)[64 + alpha])
        assert M == word(zero, alpha, path)
        return tuple(R(int(v.p), int(v.q)) for v in list(M - unit) + list(disp)) + (ratio - 1,)

    return run


def score(n, read):
    run = response(n, read)
    axes = list(product(range(4), (-1, 1)))
    total = [0, 0, 0]
    for alpha, a, b in product((0, 1), axes, axes):
        both = run(alpha, (a, b))
        if a[0] == b[0] and a[1] == -b[1]:
            assert not any(both)
        for k, (z, x, y) in enumerate(zip(both, run(alpha, (a,)), run(alpha, (b,)))):
            total[(k >= 16) + (k >= 20)] += differences(n, z, x, y)
    return tuple(R(x, volume(n, 4)) for x in total)


def issued_tests():
    markers = original.late_marker_table()
    count = 0
    for n in (64, 256, 1024):
        e = tuple(identity(n**6))
        flat_score = score(n, lambda _: e)
        assert flat_score[0] == flat_score[2] == 0
        assert R(2, 1000) < flat_score[1] * n * n < R(3, 1000)
        for phase in (1, -1):
            read = reader(n, R(1, 16), phase)
            rows, slots, gain, missed = issued(n, markers, read)
            assert len(rows) == 74 and missed == [[], []] and 8 * isqrt(n) * slots == 9 * gain
            count += 2 * len(rows)
            angular, shift, mark = score(n, read)
            assert mark == 0
            assert R(1, 10**6) < angular * n < R(1, 10)
            assert R(1, 10**4) < shift * n * n < R(1, 10)
        print(
            "old null wave n",
            n,
            "matrix*n, shift*n^2",
            round(float(angular * n), 8),
            round(float(shift * n * n), 8),
        )
    for n in (1024, 4**8):
        read = dataset(n, zero)
        rows, slots, gain, missed = issued(n, markers, read)
        assert len(rows) == 74 and missed == [[], []] and 8 * isqrt(n) * slots == 9 * gain
        count += 2 * len(rows)
        angular, shift, mark = score(n, read)
        assert min(angular, mark) > R(1, 10**7)
        print("old flux n", n, "matrix, mark", round(float(angular), 8), round(float(mark), 8))
    print(count, "original sides, all pass, two different failures of the extra question.")


if __name__ == "__main__":
    flat()
    issued_tests()
