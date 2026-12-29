"""Two resolved trains and a control, evaluated by the unmodified D8 integer price."""
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from check_record import issued, original, zero  # noqa: E402
from check_circle import Circle  # noqa: E402

B, C, D = 6, 1, 5
assert 2 * B**2 + 3 * C**2 == 3 * D**2


def record(n, freq, spin, digits, broken=False):
    m = n**6

    @lru_cache(None)
    def layer(z):
        with mp.workdps(digits):
            h = 1 / mp.mpf(n)
            u = h * z / 2
            b, c, d = [mp.mpf(j) / 64 for j in (B, C, D)]
            k = mp.sqrt(mp.mpf(3) / 2) * d
            co, si = mp.cos(freq * u), mp.sin(freq * u)
            r, dr = mp.cos(k * u), -k * mp.sin(k * u)
            out = [0] * 74

            def q(t):
                return int(mp.nint(m * t))

            out[0], out[1], out[4], out[5] = m, m // 2, -m, m // 2
            for j, sign in ((2, 1), (3, -1)):
                scale = mp.exp(sign * b * co / freq)
                a = r * scale
                da = (dr - sign * r * b * si) * scale
                out[5 * j] = q(a)
                for index, (phi, slope) in enumerate(
                    ((c * co / freq, -c * si), (spin * d * si / freq, spin * d * co))
                ):
                    out[64 + index] = q(mp.exp(phi))
                    start = 16 + 24 * index
                    out[start] = -q(h * slope)
                    off = start + 6 * j + j - 1
                    out[off] = q(h * (da + a * slope) / 2)
                    out[off + 2] = -out[off]
                    y = 66 + 4 * index
                    out[y] = out[y + 1] = q(2 * slope)
            if broken:
                # Keep the fields and angles, reverse just the second origin.
                out[70], out[71] = -out[70], -out[71]
            assert max(map(abs, out)) < 2 * m
            return tuple(out)

    def read(t):
        return lambda x: layer(2 * t + x[0])

    return read


def tensor_pair(table):
    # Reflect a circular gravitational train with the axes kept fixed.
    n, length = 65536, 4096
    for spin in (1, -1):
        profile = Circle(n, length)
        for attr in ("angle", "roll"):
            x, y = getattr(profile, attr)
            setattr(profile, attr, (x, spin * y))

        def anisotropy(t):
            a, b, c, d = profile.layer(t)[10:12] + profile.layer(t)[14:16]
            return a*a + c*c - b*b - d*d, 2*(a*b + c*d)

        u, v = anisotropy(0), anisotropy(1)
        assert (u[0]*v[1] - v[0]*u[1]) * spin > 0
        for t in (0, n//64):
            rows, slots, _, miss = issued(n, table, profile.reader(t))
            assert miss == [[], []], (spin, miss)
        print(f"tensor-only n={n} L={length} handedness={spin:+d} sides=296")


def main():
    table = original.late_marker_table()
    for n, freq in ((4096, 8), (65536, 16), (1048576, 32)):
        assert freq**4 == n
        for spin in (1, -1):
            lo = record(n, freq, spin, 84)
            hi = record(n, freq, spin, 125)
            largest = Q()
            for t in (0, n // 64, -n // 128):
                def checked(x):
                    line = lo(t)(x)
                    assert line == hi(t)(x)
                    return line

                rows, slots, gain, miss = issued(n, table, checked)
                assert miss == [[], []], (n, t, spin, miss)
                largest = max(largest, Q(max(abs(q) for row in rows for q in row), slots))
            # Oriented area of the ellipse from two log-scale readings.
            # At zero: B > 0, Phi_15 = 0. At the next node sin(freq/n) > 0.
            z, z1 = lo(0)(zero), lo(1)(zero)
            assert z[65] == n**6
            sign = (z[10] - z[15]) * (z1[65] - z[65])
            assert spin * sign > 0
            print(f"n={n} freq={freq} sign={spin:+d} sides=444 peak/slots={float(largest):.6g}")
    bad = record(n, freq, 1, 96, broken=True)
    _, _, _, miss = issued(n, table, bad(0))
    assert all(miss), miss
    print("wrong second origin, rejected (zero-based)", miss)
    tensor_pair(table)


if __name__ == "__main__":
    main()
