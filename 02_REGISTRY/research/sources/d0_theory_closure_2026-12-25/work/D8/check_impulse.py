from fractions import Fraction as Q
from check_record import original, issued, zero, matrix_reader
from functools import lru_cache
from math import isqrt


def read_at(n, t, mode=0, kappa=Q(1, 8)):
    h = Q(1, n)
    m = isqrt(n)

    @lru_cache(maxsize=None)
    def read(x):
        j = t + x[0] // 2
        sign = (j > 0) - (j < 0)
        z = max(0, m - abs(j) // 2)
        a = 1 + h * kappa * abs(j)
        b = 1 - h * kappa * abs(j)
        if j % 2 and mode != 1:
            b -= 2 * kappa**2 * h**2 * z * (z - 1) / m
        p = sign * kappa
        q = -p
        if j % 2 == 0 and mode != 2:
            q += sign * 2 * kappa**2 * h * z / m
        A = [0] * 74
        A[0] = 1
        A[4] = -1
        A[1] = A[5] = Q(1, 2)
        A[10] = a
        A[15] = b
        A[64] = A[65] = 1
        for base in [16, 40]:
            for i, r in ((2, p), (3, q)):
                off = base + 6 * i + i - 1
                A[off] = h * r / 2
                A[off + 2] = -h * r / 2
        assert all(int(w * n**6) == w * n**6 for w in A)
        return tuple(int(z * n**6) for z in A)

    return read


def test_front(n):
    from check_impulse_identities import N
    import sympy as s

    c = s.Rational(1, 8)
    h = s.Rational(1, n)
    m = isqrt(n)
    pulse = 0
    for j in (-2 * m, -2, -1, 0, 1, 2, 2 * m):
        read = read_at(n, j)
        actual = matrix_reader(n, read)
        child = read_at(4 * n, 4 * j)
        children = matrix_reader(4 * n, child)
        D = s.diag(1, 1, *[s.Rational(v, n**6) for v in read(zero)[10:16:5]])
        e = read(zero)[:16]
        assert max(abs(x * 4**6 - y) for x, y in zip(e, child(zero)[:16])) * m**3 <= (4 * n) ** 6
        for i in range(4):
            edge = ((i, 1),)
            A = actual(zero, 0, edge)
            prod = children(zero, 0, edge * 4)
            assert max(map(abs, A - prod)) * m**3 < 1
        for i in (2, 3):
            loop = ((0, 1), (i, 1), (0, -1), (i, -1))
            L = actual(zero, 0, loop)
            B = D * L * D.inv()
            assert actual(zero, 1, loop) == L
            step = B[i, 0]
            assert B == s.eye(4) + step * N[i] + step**2 / 2 * N[i] ** 2
            if i == 2:
                assert step == (h * c if j in (-1, 0) else 0)
                pulse += step / h
    assert pulse == 2 * c
    print(
        f"n={n}, calibrated products and children exact checks, integrated transverse pulse={pulse}"
    )


def main():
    table = original.late_marker_table()
    for n in (64, 1024, 4**8):
        m = isqrt(n)
        offsets = (
            range(-n // 2, n // 2 + 1)
            if n == 64
            else sorted(
                set(
                    [0]
                    + [
                        s * x
                        for s in (-1, 1)
                        for x in (1, 2, 3, 4, 2 * m - 2, 2 * m - 1, 2 * m, 2 * m + 1, n // 4)
                    ]
                )
            )
        )
        peak = 0
        for t in offsets:
            rows, slots, gain, miss = issued(n, table, read_at(n, t))
            assert miss == [[], []]
            peak = max(peak, max(abs(v) for row in rows for v in row))
        assert peak * 50 <= slots
        print(
            f"n={n}, {len(offsets)} sites x 148 original comparisons, max/threshold={peak / slots:.8g}"
        )
        test_front(n)
    for t, mode, want in ((2, 1, [22, 29, 31, 46, 53, 55]), (1, 2, [1, 5])):
        _, _, _, miss = issued(n, table, read_at(n, t, mode))
        assert miss == [want, want]
        print(f"n={n}, t={t}, omit correction {mode}, both sides reject {want}")


if __name__ == "__main__":
    main()
