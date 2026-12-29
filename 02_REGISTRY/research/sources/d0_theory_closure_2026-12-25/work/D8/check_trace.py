"""Д8. Линейная строка переноса от полного списка слов,
передача по угловой части и контроль с невидимым чередованием.
"""

from fractions import Fraction as Q
from math import isqrt
from functools import lru_cache
from itertools import permutations, product
import sympy as sy
from check_record import issued, original, identity, matrix_reader, zero, add

axes = range(4)
words = [
    (i, j, a, b, ((i, a), (j, b), (i, -a), (j, -b)))
    for i, j in permutations(axes, 2)
    for a, b in product((1, -1), repeat=2)
]


def operators():
    """Return the complete four signed affine rows on arbitrary matrices."""
    table = [dict() for i in axes]
    for i, j, a, b, w in words:
        p = zero
        for axis_idx, sign in w:
            v = add(p, axis_idx, sign)
            base = p if sign == 1 else v
            for c in axes:
                r = -a * b * sign * (p[c] + v[c])
                for dst, row, co in [(j, i, r), (i, j, -r)]:
                    key = (base, axis_idx, row, c)
                    table[dst][key] = table[dst].get(key, 0) + co
            p = v
        assert p == zero
    return [{k: Q(v, 16) for k, v in d.items() if v} for d in table]


def symbols(table):
    t = sy.symbols("t0:4")
    D = [(x - 1 / x) / 2 for x in t]
    d = [(2 + x + 1 / x) / 4 for x in t]
    A = [sum(d[axis_idx] for axis_idx in axes if i != axis_idx) / 3 for i in axes]
    P = [(1 + 1 / t[i]) * A[i] / 2 for i in axes]
    for j, row in enumerate(table):
        scale = 0
        test = sy.zeros(4, 16)
        for (p, i, b, c), v in row.items():
            if b == c:
                scale += v * (t[i] - 1) * sy.prod(x**u for x, u in zip(t, p))
            test[i, 4 * b + c] += v
        assert sy.expand(scale + 3 * D[j] * A[j]) == 0
        for i, b, c in product(axes, repeat=3):
            assert test[i, 4 * b + c] == int(b == i and c == j) - int(i == j and b == c)
        assert sy.expand((t[j] - 1) * P[j] + scale / 3) == 0
    print("48 words, 4 signed traces and 256 unsmoothed matrix coefficients: exact")
    print("nonnegative filters and all four gradient identities: exact")


def unseen():
    flags = original.late_marker_table()
    for n in (64, 256, 4096, 4**12):
        den = n**6
        for polarity in (-1, 1):

            def read(x, polarity=polarity, n=n, den=den):
                v = identity(den)
                g = polarity if (sum(x) // 2) % 2 == 0 else -polarity
                v[64] += g * den // isqrt(n)
                v[65] -= g * den // isqrt(n)
                return tuple(v)

            rows, slots, gain, err = issued(n, flags, read)
            assert not any(err)
            assert all(p == q == 0 for p, q in rows)
            expr = matrix_reader(n, read)
            largest = 0
            for a, i in product((0, 1), axes):
                M = expr(zero, a, ((i, 1),))
                assert M[0, 0] > 0 and M == M[0, 0] * sy.eye(4)
                largest = max(largest, n * abs(M[0, 0] - 1))
            assert largest == sy.Rational(2 * n, isqrt(n) - 1)
        print(f"alternating n={n} all 296 sides zero, F=0, max |M-I|/h={float(largest):.4f}")


def simulate(table):
    """Use only L(M). Cancel the scale in each edge with determinant one."""
    from check_drift import setup

    for n in (64, 256, 1024, 4096):
        read = setup(n, n // 8, 4, Q(0))
        word = matrix_reader(n, read)

        @lru_cache(None)
        def linear(p, a, i, word=word, n=n):
            x = tuple(2 * z for z in p)
            M = word(x, a, ((i, 1),))
            det = sy.Rational(M.det())
            root = sy.Rational(isqrt(isqrt(int(det.p))), isqrt(isqrt(int(det.q))))
            assert root**4 == det
            return n * (M / root - sy.eye(4))

        # Reduce stencils to x0+x1 for this travelling wave.
        @lru_cache(None)
        def trace(axis_idx, a, j, linear=linear):
            return (
                sum(
                    v * linear((axis_idx + p[0] + p[1], 0, 0, 0), a, i)[b, c]
                    for (p, i, b, c), v in table[j].items()
                )
                / 3
            )

        @lru_cache(None)
        def filt(axis_idx, a, j, t, trace=trace):
            if t == 4:
                return trace(axis_idx, a, j)
            if t == j:
                return filt(axis_idx, a, j, t + 1)
            return (
                sum(
                    filt(axis_idx - int(t < 2 and prev) + shift * int(axis < 2), a, j, t + 1)
                    for axis in axes
                    if axis != t
                    for prev in (0, 1)
                    for shift in (-1, 0, 0, 1)
                )
                / 24
            )

        peak = 0
        for a, j in product((0, 1), axes):
            v = filt(0, a, j, 0)
            if j > 1:
                assert v == 0
            # Only this comparator needs raw endpoint units.
            lo, hi = read(zero), read(add(zero, j, 2))
            ratio = Q(hi[0] * hi[64 + a], lo[0] * lo[64 + a])
            peak = max(peak, abs(float(v - n * (ratio - 1))))
        assert peak < 2 / n
        print(f"wave n={n}, max error against raw scale increments {peak:.8f}")


if __name__ == "__main__":
    rows = operators()
    symbols(rows)
    unseen()
    simulate(rows)
