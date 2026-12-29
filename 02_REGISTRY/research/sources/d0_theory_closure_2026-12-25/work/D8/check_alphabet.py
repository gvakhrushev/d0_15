"""POINTS and ALPHABET. Real quantized adverse profiles and finite prefix checks."""

from fractions import Fraction as Q
from itertools import product
from math import isqrt
from functools import lru_cache
import mpmath as mp

from check_price_null import reader, receipt, issued, original, zero


def history(j, k, dps):
    if k == 0:
        return reader(j, 4**j // 8, "linear", dps)

    @lru_cache(None)
    def transition():
        def f(u):
            x = 32 * u - 1
            if x <= 0:
                return 1
            t = mp.mpf(1) if x >= 1 else 1 / (1 + mp.exp(1 / x - 1 / (1 - x)))
            a = 3 * t * mp.sin(j * u) / (4 * k)
            return (1 + mp.j * a) / (1 - mp.j * a)

        return (mp.mpf(1) / 32 + mp.quad(f, [mp.mpf(1) / 32, mp.mpf(3) / 64, mp.mpf(1) / 16])) / 16

    def profile(u):
        a = mp.mpf(3) / (4 * k)
        b = mp.sqrt(1 + a * a)

        def primitive(t):
            assert abs(t) < mp.pi / 2
            return mp.mpc(2 * mp.atan(b * mp.tan(t)) / b - t, -2 * mp.atanh(a * mp.cos(t) / b) / b)

        assert u >= mp.mpf(1) / 16
        phi = transition() + (primitive(j * u) - primitive(mp.mpf(j) / 16)) / (16 * j)
        z = a * mp.sin(j * u)
        amp = (1 + mp.j * z) / (1 - mp.j * z) / 16
        return (phi.real, phi.imag), (amp.real, amp.imag)

    return reader(j, 4**j // 8, "rational", dps, profile)


def raw(j, table):
    n = 4**j
    peak = 0
    signatures = set()
    e = None
    for k in (0, 1, j):
        read = history(j, k, 72)
        repeat = history(j, k, 108)
        for i in range(-4, 5):
            assert read((i, 0, 0, 0)) == repeat((i, 0, 0, 0))
        if e is not None:
            assert read(zero)[:16] == e
        e = read(zero)[:16]
        rows, slots, gain, bad = issued(n, table, read)
        assert not any(bad), (n, k, bad)
        signatures.add(tuple(q for z in rows for q in z))
        peak = max(peak, max(Q(abs(v), slots) for pair in rows for v in pair))
        for mark in (0, 1):
            assert receipt(n, read, mark, table) == [0] * 48
    assert len(signatures) == 3
    print(
        f"j={j}, 444 signed tests, 288 identical zero words, 3 distinct responses, peak/budget {float(peak):.7g}",
        flush=True,
    )


def cell(a):
    assert a > 0
    d = a.numerator.bit_length() - a.denominator.bit_length()
    x = a / Q(2) ** d
    if x < 1:
        x *= 2
    assert 1 <= x < 2
    t = 4 * (x - 1)
    if t < 1:
        return t, Q(0)
    if t < 2:
        return Q(1), t - 1
    if t < 3:
        return 3 - t, Q(1)
    return Q(0), 4 - t


def invert(x, y):
    if y == 0:
        t = x
    elif x == 1:
        t = 1 + y
    elif y == 1:
        t = 3 - x
    else:
        assert x == 0
        t = 4 - y
    return 1 + t / 4


def points():
    n = 0
    for x in [Q(i, 257) for i in range(1, 514)] + [Q(2) ** p for p in range(-12, 13)]:
        z = cell(x)
        t = invert(*z)
        assert 1 <= t < 2 and cell(t) == z
        for shift in (-101, -4, 0, 17, 141):
            assert cell(x * Q(2) ** shift) == z
            n += 1
    for L in (4, 8, 16, 32, 64):
        values = [Q(i, 17) for i in range(1, 16)]
        grid = {(t, m): int(values[m] >= Q(2 * t + 1, 2 * L)) for t in range(L) for m in range(15)}
        assert all(
            abs(sum(grid[t, m] for t in range(L)) / L - float(values[m])) <= 1 / (2 * L)
            for m in range(15)
        )
    errs = []
    for steps in (256, 1024, 4096):
        with mp.workdps(46):
            h = mp.mpf(1) / steps
            a = mp.mpf(1) / 16
            lam = 8 * mp.pi / mp.log(2)

            def angle(j):
                d = mp.exp(4 * (mp.mpf(3) + j * a * h))
                # The input to the actual square map is a rational dyadic.
                pos = cell(Q(int(mp.nint(2**90 * d)), 2**90))
                m = invert(*pos)
                return mp.exp(2 * mp.pi * mp.j * mp.log(mp.mpf(m.numerator) / m.denominator, 2))

            z = angle(0)
            total = mp.mpf(0)
            for j in range(1, steps + 1):
                y = angle(j)
                total += mp.im(mp.conj(z) * y) / lam
                z = y
            errs.append(float(abs(total - a)))
    assert errs[1] < errs[0] / 15 and errs[2] < errs[1] / 15
    print("Square map:", n, "dyadic rescalings. Phase gradient errors", *(f"{x:.6g}" for x in errs))


def pair(c, q, state, offset=0):
    if q == 1:
        return len(c) + offset, offset + 1
    n = state.get("n", 2)
    for i in range(n - 1, len(c)):
        if c[i] == c[0]:
            state.clear()
            state["n"] = n + 1
            return offset + i + 1, offset + 1
    if len(c) < n:
        return len(c) + offset, len(c) + offset
    return pair(c[n - 1 :], q - 1, state.setdefault("sub", {}), offset + n - 1)


def colors():
    cases = 0
    for q in (1, 2, 3):
        for n in range(1, 8):
            for c in product(range(q), repeat=n):
                for bound in (2, 3, 4):
                    x, y = pair(c, q, {"n": bound})
                    assert (
                        1 <= x <= n and 1 <= y <= n and x >= min(n, bound) and c[x - 1] == c[y - 1]
                    )
                    cases += 1
    print("Finite adaptive coloring steps", cases)


def memory(bad):
    old = {}
    slots = 0
    hits = []
    stages = []
    for j in range(1, 16385):
        # A sharp fall at squares and public events only at squares.
        b = int(isqrt(j) ** 2 == j)
        n = j.bit_length()
        total = n if b else 2 * n + 1
        k = 0
        while (k + 1) * (1 + (k + 1).bit_length()) <= total - b:
            k += 1
        assert k * (1 + k.bit_length()) <= total - b
        old = {i: [min(k, old.get(i, [0, 0])[0]), old.get(i, [0, 0])[1]] for i in range(1, k + 1)}
        stages.append(k)
        for i in old:
            count, sign = old[i]
            trigger = (bad and i == 1 and j % 5 == 2) or count < 2
            if count < k and trigger:
                old[i] = [count + 1, 1]
        if b:
            slots += 1
            i = (slots & -slots).bit_length()
            if i in old and old[i][1]:
                hits.append((j, i))
                old[i][1] = 0
    assert any(x > y for x, y in zip(stages, stages[1:]))
    return [t for t, i in hits if i == 1]


if __name__ == "__main__":
    points()
    colors()
    yes, no = memory(False), memory(True)
    assert max(yes) < 1000 and max(no) > 8000
    print("Last service at priority one in two finite runs", max(yes), max(no))
    table = original.late_marker_table()
    for j in (3, 5, 8):
        raw(j, table)
