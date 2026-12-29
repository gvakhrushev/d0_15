"""Д8. Удержание одного и того же ребра. Округлённая подготовка,
затем точные старые 148 сторон. Проверка волны с постоянным источником.
"""

from functools import lru_cache
from fractions import Fraction as Q

import mpmath as mp

from check_record import issued, matrix_reader, original, stored, zero

# N_i в шести прежних координатах, по одной и той же связи n=dx0+dx1.
basis = ((0,), (0,), (1, 3), (2, 4))


def shape(t, s):
    return (1 - s) * mp.sin(t) + s * mp.sin(2 * t)


@lru_cache(None)
def amplitude(s, digits):
    if s in (0, 1):
        return +mp.sqrt(3)

    # Периодическая квадратура используется только для подготовки.
    def solve(N):
        weights = [shape(2 * mp.pi * r / N, s) ** 2 for r in range(N)]

        def eq(a):
            b = a * a
            return 2 * sum(1 / (1 + b * w) for w in weights) / N - 1

        return mp.findroot(eq, (mp.mpf("1.5"), mp.mpf("4.5")), tol=mp.mpf("1e-47"))

    a = solve(2048)
    assert abs(solve(4096) - a) < mp.mpf("1e-43")
    return a


def setup(n, start, k, part, digits=64, vacuum=False):
    m = n**6

    @lru_cache(None)
    def sample(twice):
        with mp.workdps(digits):
            h, c = 1 / mp.mpf(n), mp.mpf(1) / 16
            u = (2 * start + twice) * h / 2
            s = mp.mpf(part.numerator) / part.denominator
            a = amplitude(s, digits)
            gamma = mp.sqrt(mp.mpf(3) / 2) * c
            frame = 1 / mp.cosh(gamma * u)
            q = -gamma * mp.tanh(gamma * u)

            def z(t):
                w = a * shape(t, s)
                return mp.mpc((1 - w**2) / (1 + w**2), 2 * w / (1 + w**2))

            value = z(k * u)
            assert abs(abs(value) - 1) < mp.mpf("1e-50")
            phi = c * mp.quad(z, [0, k * u]) / k
            data = [0] * 74
            for r in (0, 5, 10, 15):
                data[r] = frame
            for label, coord in enumerate((mp.re, mp.im)):
                b = 0 if vacuum else c * coord(value)
                data[64 + label] = 1 if vacuum else mp.exp(coord(phi))
                data[66 + 4 * label] = 4 * b / frame
                data[67 + 4 * label] = -4 * b / frame
                for i, entries in enumerate(basis):
                    for r in entries:
                        data[16 + 24 * label + 6 * i + r] = h * (q + b)
            return tuple(int(mp.nint(v * m)) for v in data)

    def read(x):
        return sample(x[0] + x[1])

    return read


def check():
    markers = original.late_marker_table()
    for j in (3, 4, 6, 8):
        n = 4**j
        k = 2 ** (j.bit_length() - 1)
        part = Q(j - k, k)
        start = n // 8
        raw = setup(n, start, k, part)
        precise = setup(n, start, k, part, 84)
        checked = set()

        def read(x):
            v = raw(x)
            if x not in checked:
                assert v == precise(x)
                checked.add(x)
            return v

        rows, slots, gain, miss = issued(n, markers, read)
        assert not any(miss), miss
        assert Q(slots, gain) == Q(9, 8 * int(n**0.5))
        peak = max(abs(v) for pair in rows for v in pair)
        finer = setup(4 * n, 4 * start, k, part)
        coarse = matrix_reader(n, read)
        ratio = n * stored(coarse, matrix_reader(4 * n, finer))
        change = setup(4 * n, 4 * start, k, part + Q(1, k))
        dynamic = n * stored(coarse, matrix_reader(4 * n, change))
        assert dynamic > ratio and dynamic < Q(1)
        print(
            f"n={n} k={k} s={part} 148 pass, max/slots={peak / slots:.7f}, fixed error/h={float(ratio):.7g}, drift error/h={float(dynamic):.7g}"
        )
        # The determinant telescopes exactly. A future flat scalar field
        # would give ratio one after division by the geometric part.
        end = (2, 0, 0, 0)
        test = max(abs(Q(read(end)[r], read(zero)[r]) - 1) for r in (64, 65))
        assert n * test > Q(1, 32)
        for mark in (0, 1):
            scale = Q(read(end)[0] * read(end)[64 + mark], read(zero)[0] * read(zero)[64 + mark])
            assert coarse(zero, mark, ((0, 1),)).det() == scale**4
    assert setup(256, 8, 4, Q(1))(zero) == setup(256, 8, 8, Q(0))(zero)
    _, _, _, misses = issued(4**7, markers, setup(4**7, 0, 2, Q(0), vacuum=True))
    print("same limiting frame, scalars removed, failed", misses)
    assert any(misses)


if __name__ == "__main__":
    check()
