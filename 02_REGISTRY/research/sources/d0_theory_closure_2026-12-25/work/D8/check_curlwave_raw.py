"""Полное целочисленное испытание отрицательной полуразности."""

from functools import lru_cache
from itertools import combinations
import mpmath as mp
from check_record import issued, original

mp.mp.dps = 96
M = mp.mpf
E = mp.eye(4)
n = mp.matrix([1, 1, 1, 1])
v = mp.matrix([3, -1, -1, -1])
V = 2 * v / 3
F = mp.diag([1 / mp.sqrt(3)] + [M(3) / 2] * 3)
for i in range(1, 4):
    F[0, i] = -1 / (2 * mp.sqrt(3))
G = F.T * mp.diag([1, -1, -1, -1]) * F
w = E[:, 0]
q = n - w


def wedge(u, v):
    return u * v.T - v * u.T


L = -wedge(v, w) * G / 18
N = [wedge(E[:, i], V) * G for i in range(4)]


def setup(scale, start, c, omit=False):
    h = M(1) / scale
    c = M(c)
    k = mp.acos(M(1) / 3)
    a = mp.sin(k)

    @lru_cache(None)
    def read(x):
        m = start + sum(j // 2 for j in x)
        arg = m * k
        C = mp.cos(arg)
        S = mp.sin(arg) / a
        D = mp.cos(2 * arg)
        T = mp.sin(2 * arg) / a
        R = mp.sec(c * h * m / 9)
        A = c * mp.tan(c * h * m / 9) / 9
        B = c * c * ((-5 * D / 864 + 7 * T / 162) * E + 155 * D / 3456 * (V * w.T))
        e = R * F * (E if omit else E + h * h * B)
        value = [M(0)] * 74
        for i in range(4):
            for j in range(4):
                value[4 * i + j] = e[i, j]
        for r, b in enumerate((c, -c)):
            W = (37 * A * b * C / 3 + 7 * b * b * D / 108) * V
            y = e * ((8 * b / 9) * S * V + (0 if omit else h) * W) / R**2
            for i in range(4):
                value[66 + 4 * r + i] = y[i]
            value[64 + r] = mp.exp(h * b * C / 36)
            p = -(A * A + b * b / 81) / 3 + A * b * (5 * C / 54 - 5 * S / 81)
            t = 7 * b * b * D / 648
            for i in range(4):
                # Issued vertices are even. Edge values are queried only at the corresponding midpoint.
                if x[i] % 2 != 1:
                    continue
                f = E[:, i]
                K = (
                    (p + 7 * t) * wedge(w, q)
                    if i == 0
                    else (3 * p - 3 * t) * wedge(w, f) + 8 * t * wedge(w, q) + (p - t) * wedge(f, q)
                ) * G
                U = (
                    mp.expm(-h * b * C * L)
                    * mp.expm(h * A * N[i] + (0 if omit else h * h) * K)
                    * mp.expm(h * b * mp.cos(arg + k) * L)
                )
                W = F * U * F**-1
                Z = 2 * (W - E) * (W + E) ** -1
                for j, (lo, hi) in enumerate(combinations(range(4), 2)):
                    value[16 + 24 * r + 6 * i + j] = Z[hi, lo]
        return tuple(int(mp.nint(w * scale**6)) for w in value)

    return read


def check():
    markers = original.late_marker_table()
    for scale in (64, 4096):
        for m in (0, 1, scale // 8):
            vals, slots, gain, failed = issued(scale, markers, setup(scale, m, "0.05"))
            print(
                scale,
                m,
                "max/slots",
                float(max(abs(v) for row in vals for v in row) / slots),
                failed,
                flush=True,
            )
            assert not any(failed)
    for omit in (False, True):
        scale = 4**12
        vals, slots, gain, failed = issued(scale, markers, setup(scale, 0, "0.125", omit))
        print(
            scale,
            "drop",
            omit,
            "max/slots",
            float(max(abs(v) for row in vals for v in row) / slots),
            failed,
            flush=True,
        )
        assert any(failed) == omit
        if omit:
            assert failed[0] == failed[1] == [0, 4, 8, 12, 22, 29, 36, 46, 53, 60]


if __name__ == "__main__":
    check()
