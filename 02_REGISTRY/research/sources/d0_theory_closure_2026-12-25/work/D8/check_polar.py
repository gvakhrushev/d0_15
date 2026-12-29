"""Д8. Подписи с неизвестным номером, парная граница и цена на старом входе."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import isqrt

from check_record import identity, issued, original
from check_refusal import mul8


def counts(group, count):
    return [Counter(s) for s in combinations_with_replacement(group, count)]


def pair_score(mul, unit, negative, plus, minus):
    def character(g):
        return int(g == unit) - int(g == negative)

    signed = plus.copy()
    signed.subtract(minus)
    return sum((plus + minus).values()) ** 2 + sum(
        k * m * character(mul(a, b)) for a, k in signed.items() for b, m in signed.items()
    )


def sharp_pair():
    size = 4
    q = tuple(product(range(4), range(2)))
    one, z = (0, 0), (0, 1)
    candidates = counts(q, size)
    number = 0
    scores = Counter()
    for p, m in product(candidates, repeat=2):
        score = pair_score(mul8, one, z, p, m)
        assert score == 0 or score >= 4 * size - 2
        if score == 0:
            a = next(iter(p))
            assert len(p) == len(m) == 1 and mul8(a, a) == z and mul8(a, next(iter(m))) == one
        scores[score] += 1
        number += 1
    assert scores[0] == 6 and scores[4 * size - 2] > 0
    print(
        "Ordered pair threshold, Q8 count vectors",
        number,
        "exact",
        scores[0],
        "next",
        4 * size - 2,
        "ties",
        scores[4 * size - 2],
    )
    # No centrality of the presumed opposite and no prescribed order two.
    from check_refusal import cycle, mul_perm

    e = cycle()
    s3 = tuple(product((0, 1), range(3)))
    a = cycle(0, 1)
    b = cycle(0, 1, 2)
    group = tuple(mul_perm((e, a)[x], (e, b, mul_perm(b, b))[y]) for x, y in s3)
    minimum = []
    c = counts(group, size)
    for z in (a, b):
        minimum.append(min(pair_score(mul_perm, e, z, p, m) for p, m in product(c, repeat=2)))
    assert min(minimum) >= 4 * size - 2
    print("S3 noncentral negative and order three, minimum scores", minimum)


def calibrated():
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        root = isqrt(n)
        m = n**6
        t = n**12 * root
        assert root**2 == n
        for delta in (-1, 0, 1, n**4 // 4, n**4 // 2):
            jump = 3 * n**4 // 2 + delta
            slope = Q(jump, n**4 * root)
            assert slope * m / (2 * n) % 1 == 0 and slope * t / (m * n * n) == jump

            def values(x):
                out = identity(m)
                out[64] += int(slope * x[0] * m / (2 * n))
                return tuple(out)

            rows, limit, gain, missed = issued(n, markers, values)
            response = 3 * slope / 4
            assert [Q(a, gain) for a in rows[66]] == [response, -response]
            assert limit == gain * Q(9, 8 * root)
            assert missed == ([[66], [66]] if delta > 0 else [[], []])
            assert (response > Q(9, 8 * root)) == (delta > 0)
            if delta == 1:
                print("n", n, "integer above the boundary", jump, "raw excess", rows[66][0] - limit)
            if n == 64 and delta == n**4 // 2:
                assert slope == Q(1, 4) and response == Q(3, 16)
        print(
            "n",
            n,
            "five preparations x 148 sides. Two at or below, three strictly above, only 66 fails.",
        )


if __name__ == "__main__":
    sharp_pair()
    calibrated()
