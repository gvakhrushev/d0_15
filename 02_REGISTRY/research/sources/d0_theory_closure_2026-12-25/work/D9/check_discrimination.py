"""Д9. Взвешенное решение и оптимальный план на настоящих весах букв."""

from fractions import Fraction as Q
from itertools import product
from math import prod, isqrt
from check_two_legs import score
from issued_rows import original, issued, identity
from functools import lru_cache
from check_majority import Z, p, q, one


def plans(counts):
    n = len(counts)
    den = 8**n
    S = sum(b * b for b in counts)
    fair = actual = weighted = optimal = variation = 0
    win = 0
    for eps in product((-1, 1), repeat=n):
        a = 4**n
        b = prod(4 + s * r for s, r in zip(eps, counts))
        fair += a
        actual += b
        if 8 * sum(s * r for s, r in zip(eps, counts)) >= S:
            weighted += b - a
        if b >= a:
            optimal += b - a
        variation += abs(b - a)
        win += max(a, b)
    assert actual == fair == den
    assert 0 <= weighted <= optimal <= den
    assert 2 * optimal == variation and win == den + optimal
    assert S * (den - weighted) <= 8 * 16 * den
    # Enclose Hellinger affinity squared using integer roots.
    T = 1 << 96
    lo = hi = Q(1)
    for b in counts:
        y = (16 - b * b) * T * T
        z = isqrt(y)
        lo *= Q(4 * T + z, 8 * T)
        hi *= Q(4 * T + z + (z * z < y), 8 * T)
    tv = Q(optimal, den)
    assert (1 - tv) ** 2 <= hi and lo <= 1 - tv**2
    assert (1 - tv) * 2 ** (1 + ((S + 15) // 16)) >= 1
    return weighted, optimal, den


def cases():
    ok = gap = passed = refusals = trials = 0
    delta = p - q
    assert delta == p**3
    for n in range(1, 6):
        # 2 address bits, 1 polarity per site. No conditioning on a successful draw.
        weights = [(one - (one - Z(2) * delta) ** r) ** (3 * n) for r in (1, 2, 12)]
        for code in product(range(5), repeat=n):
            easy, best, den = plans(code)
            trials += 1
            gap += easy < best
            passed += Z(best) <= Z(den) * delta
            for w in weights:
                w0 = w * Z(easy) <= Z(den) * delta
                w1 = w * Z(best) <= Z(den) * delta
                assert not w1 or w0
                ok += w1
                refusals += w1 and Z(best) > Z(den) * delta
                # With the stored origin, the maximum of F-E on [0,1]^2 is p-q.
                assert (w * Z(best) + Z(den) <= Z(2 * den) * p) == w1
    assert 0 < gap < trials and 0 < passed < trials and 0 < refusals < ok
    print(trials, "ordered tables, strict advantage of best plan on", gap)
    print("Optimal admissible before refusals", passed, "with real refusals", ok, "of", 3 * trials)
    print("Cases changed by refused draws", refusals)


def sheet(j, k, phase):
    n = 4**j
    m = n**6
    pulse = m // (n * 2 ** (j // 2))

    @lru_cache(None)
    def get(x):
        values = identity(m)
        t = k + x[0] // 2
        if t == 0:
            sig = phase * (-1) ** ((k + sum(v // 2 for v in x)) % 2)
            values[64] += sig * pulse
            values[65] += sig * pulse
        return tuple(values)

    return get


def adversarial():
    markers = original.late_marker_table()
    count = 0
    previous = Q(0)
    for j in (4, 8, 12):
        n = 4**j
        u = Q(1, n * 2 ** (j // 2))
        seen = {}
        for k, phase in product(range(-2, 3), (-1, 1)):
            read = sheet(j, k, phase)
            rows, slots, gain, missed = issued(n, markers, read)
            assert len(rows) == 74 and not any(missed)
            assert all(v == 0 for row in rows for v in row)
            assert 8 * isqrt(n) * slots == 9 * gain
            count += 148
            a, b, c = score(n, read)
            seen[k, phase] = a + b + c
            if k == 0:
                assert min(a, c) > u / 10000
            if abs(k) == 2:
                assert a + c > 0
        plain = sheet(j, 3, 1)
        matrix, shift, ruler = score(n, plain)
        assert matrix == ruler == 0 and shift * n * n < Q(3, 1000)
        # Whole cube [−1/2,1/2)^4, two transverse parity classes each of size n^3/2.
        excess = Q(n, 2) * sum(value - shift for value in seen.values())
        z = n * n * shift + excess
        S = (n - 5) * n**3 * shift**2 + Q(n**3, 2) * sum(value**2 for value in seen.values())
        assert abs(excess) <= 32 * n * u and S > previous
        previous = S
        assert S >= n**3 * (u / 10000) ** 2
        print("sheet j", j, "majority drift", round(float(z), 8), "S", round(float(S), 8))
    print(count, "original sides identically zero on the concentrated data.")


if __name__ == "__main__":
    cases()
    adversarial()
