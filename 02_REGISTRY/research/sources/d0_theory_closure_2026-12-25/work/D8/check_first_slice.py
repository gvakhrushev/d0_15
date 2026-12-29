"""Д8. Срез, расписание (7), сравнения исходных целых и предел точной дисперсии.
Одномерная световая координата на трёхмерном срезе, x'=δ p.
"""

from fractions import Fraction as Q
from math import isqrt
from functools import lru_cache

from mpmath import mp


def question(p):
    a, b, c = p
    m = (a & -a).bit_length() if a else 1
    d = 2**m
    return m, c % 6, (b % (2 * m * d + 1) - m * d)


def nearest(p, residue, step, left, right):
    a = p - (p - residue) % step
    candidates = [k for k in (a, a + step) if left <= k < right]
    if not candidates:
        return None
    return min(candidates, key=lambda x: (abs(p - x), x))


def table(j, anchor, last, rotating):
    # На x^0=0 координата u=x^1, поэтому результат не зависит от p2,p3
    # сверх выбора их адресов. Имена двух мерок всё равно раздельны.
    N = 2**j
    left, right = -(N // 8), N // 8

    @lru_cache(None)
    def values(p1, label):
        def letter(k):
            c = mp.mpf(1) / 16
            u = mp.mpf(k) / N
            if rotating:
                freq = 32 * mp.sqrt(j)
                phi = c * (1 - mp.cos(freq * u) if label else mp.sin(freq * u)) / freq
            else:
                phi = 0 if label else c * u
            return int(mp.nint(mp.exp(phi) * N**12))

        return letter(p1), letter(p1 + 1)

    records = {}
    used = set()
    for m in range(1, last + 1):
        d = 2**m
        r = nearest(anchor, d // 2, d, left, right)
        if m == 1 and r is not None and abs(anchor) < abs(r - anchor):
            r = 0
        if r is None or 2 * m * d + 1 > right - left:
            break
        for index in range(6):
            x, y = values(r, index // 3)
            if index % 3:
                y = x
            p3 = nearest(0, index, 6, left, right)
            for q in range(-m * d, m * d + 1):
                p2 = nearest(0, q + m * d, 2 * m * d + 1, left, right)
                p = (r, p2, p3)
                assert question(p) == (m, index, q)
                assert p not in used
                used.add(p)
                # Единственное выданное сравнение. Деления нет.
                records[m, index, q] = d * N * y >= (d * N + q) * x
        assert (m, 1, 0) in records and records[m, 1, 0] and not records[m, 1, 1]
    return records


def reconstruct(records, last):
    intervals = [(None, None)] * 6
    end = 0
    for m in range(1, last + 1):
        d = 2**m
        if (m, 0, 0) not in records:
            break
        trial = []
        for index, (a, b) in enumerate(intervals):
            pos = [q for q in range(-m * d, m * d + 1) if records[m, index, q]]
            neg = [q for q in range(-m * d, m * d + 1) if not records[m, index, q]]
            if pos:
                u = Q(max(pos) - 1, d)
                a = u if a is None else max(a, u)
            if neg:
                v = Q(min(neg) + 1, d)
                b = v if b is None else min(b, v)
            trial.append((a, b))
        if any(a is not None and b is not None and a > b for a, b in trial):
            break
        intervals = trial
        end = m
    point = [
        a if a is not None and a > 0 else (b if b is not None and b < 0 else Q(0))
        for a, b in intervals
    ]
    return end, point


def compare():
    last = 8
    for j in (12, 16, 20, 24):
        worst = 0
        stages = []
        safe_prefix = []
        late_failure = False
        for rotating in (False, True):
            for anchor in (-(2 ** (j - 4)), 0, 2 ** (j - 4)):
                with mp.workdps(120):
                    raw = table(j, anchor, last, rotating)
                    angle = 32 * mp.sqrt(j) * mp.mpf(anchor) / 2**j if rotating else 0
                    target = [mp.cos(angle) / 16, 0, 0, mp.sin(angle) / 16, 0, 0]
                with mp.workdps(153):
                    assert raw == table(j, anchor, last, rotating)
                end, point = reconstruct(raw, last)
                stages.append(end)
                err = max(abs(float(x) - float(y)) for x, y in zip(target, point))
                worst = max(worst, err)
                # (8) гарантирует точность по последнему заведомо достоверному
                # этапу, а не по последнему формально непротиворечивому.
                # Первая координата ближайшего адреса не дальше 2^(m-1).
                N = 2**j
                good = 0
                for m in range(1, last + 1):
                    if (m, 0, 0) not in raw:
                        break
                    bound = (2 * (1 + isqrt(j - 1)) * (2 ** (m - 1) + 1) if rotating else 0) + 1
                    if bound * (2**m) >= N:
                        break
                    good = m
                assert end >= good >= 3
                safe_prefix.append(good)
                assert err <= 3.0 / (2**good)
                late_failure |= err > 3.0 / (2**end)
                # Повреждение одного гарантированно несовместимого ответа.
                bad = raw.copy()
                bad[3, 1, 24] = True
                assert reconstruct(bad, last) == reconstruct(raw, 2)
        if j == 12:
            assert late_failure
        print(
            f"j={j}, 6 starts, safe>={min(safe_prefix)}, prefix={min(stages)}..{max(stages)}, max error={worst:.7f}, hostile prefix stopped"
        )


def exact_variance():
    c = Q(1, 16)
    for phases in ([(1, 0)] * 4, [(1, 0)] * 3 + [(-1, 0)], [(1, 0), (0, 1), (-1, 0), (0, -1)]):
        points = [(x * c, y * c) for x, y in phases] * 16
        mean = [sum(v) / len(v) for v in zip(*points)]
        missing = c * c - sum(v * v for v in mean)
        for width in (64, 32, 16, 8, 4):
            total = 0
            for k in range(0, len(points), width):
                cube = points[k : k + width]
                mu = [sum(row) / width for row in zip(*cube)]
                total += sum((x - t) ** 2 for row in cube for x, t in zip(row, mu))
            assert total / len(points) == missing
        print(f"exact tangential deficit: 3*B={3 * missing}")


if __name__ == "__main__":
    compare()
    exact_variance()
