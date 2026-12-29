"""CONTACT. Single signed order at four positions of real rotated and unrotated receipts."""

from functools import lru_cache
from itertools import combinations, product
from math import isqrt
from fractions import Fraction as Q
import sympy as s
import mpmath as mp

from check_record import add, zero, generators, original, issued
from check_price_null import reader, receipt, eta, eye

r = [eye[:, k] for k in range(4)]
pairs = list(combinations(range(4), 2))
skews = [r[k] * r[l0].T - r[l0] * r[k].T for k, l0 in pairs]


def raw_coeff(A):
    ans = [A[k, l0] * eta[k, k] for k, l0 in pairs]
    assert sum((v * g for v, g in zip(ans, generators)), s.zeros(4)) == A
    return ans


def response(g, b, k, j, Z):
    v = g.inv() * b
    u = Z * g * r[k]
    return -(Z * b)[j] + 3 * (v[k] * u[j] - v[j] * u[k])


def design(g, i, j):
    return s.Matrix(
        [[response(g, b, k, m, Z) for b in r] for k, m in ((i, j), (j, i)) for Z in skews]
    )


def ranks():
    S = s.Matrix([[1, 1, 1, 1], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    T = s.Matrix([[1, 1, 1, 1], [0, 1, 0, -1], [0, 0, 1, 0], [1, 0, 0, 0]])
    frames = [eye, S, S.inv().T, T, T.inv().T]
    n = 0
    for E, (i, j) in product(frames, pairs):
        g = E.T * eta * E
        D = design(g, i, j)
        assert (D.T * D).det() > 0
        assert (D.T * D).inv() * D.T * D == eye
        n += 1
    print("Exact rank-four inversion of the two contacts on", n, "charts and pairs.")


def rotate(read, m):
    rot = s.eye(4)
    rot[2:4, 2:4] = s.Matrix([[3, -4], [4, 3]]) / 5

    def turn(x):
        return rot if (x[1] // 2 + x[2] // 2) % 2 else eye

    @lru_cache(None)
    def get(x):
        u = list(read(x))
        odd = [k for k, t in enumerate(x) if t % 2]
        if not odd:
            # A common admissible rounding to 5/m keeps the whole spatial
            # rotation exact. There is no condition on this in the theorem.
            assert u[10] == u[15] and u[11] == u[14] == 0
            u[10] = u[15] = 5 * round(Q(u[10], 5))
            u[:16] = [int(round(a)) for a in turn(x) * s.Matrix(4, 4, u[:16])]
            for start in (66, 70):
                u[start : start + 4] = [
                    int(round(a)) for a in turn(x) * s.Matrix(u[start : start + 4])
                ]
        else:
            (i,) = odd
            for label in (0, 1):
                start = 16 + 24 * label + 6 * i
                K = sum((v * B for v, B in zip(u[start : start + 6], generators)), s.zeros(4)) / m
                R = turn(add(x, i, -1)) * (eye - K / 2).inv() * (eye + K / 2) * turn(add(x, i, 1)).T
                new = 2 * (R - eye) * (R + eye).inv()
                u[start : start + 6] = [int(round(m * z)) for z in raw_coeff(new)]
        return tuple(u)

    return get


def measure(n, read, mark, table, i0=1, j0=2):
    m = n**6
    T = n**12 * isqrt(n)
    w = (i0, 1, j0, 1)

    def e(x):
        return s.Matrix(4, 4, read(x)[:16]) / m

    def f(x):
        return s.sqrt(e(x).det())

    def receipt_at(x, midpoint, axis):
        def shift(v):
            return tuple(a + b for a, b in zip(x, v))

        def count(index):
            def prep(v):
                y = shift(v)
                p = list(read(y))
                if index is not None and y == midpoint:
                    p[16 + 24 * mark + 6 * axis + index] += 1
                return tuple(p)

            return receipt(n, prep, mark, table, [w])[0]

        centre = count(None)
        return s.Matrix(
            [s.Rational(count(index) - centre, 2 * m**2 * T) / f(x) for index in range(6)]
        )

    ans = []
    for a, k, tol in ((j0, i0, 1), (i0, j0, -1)):
        # First pair varies K_j at x+i, second K_i at x.
        x = add(zero, k, 2 * tol)
        first = x if a == j0 else zero
        midpoint = add(first, a, 1)
        vec = receipt_at(zero, midpoint, a) + receipt_at(x, midpoint, a)
        E = e(first)
        nextE = e(add(first, a, 2))
        assert E.det() == nextE.det()
        H = E.T * eta * E / f(first)
        R = E * nextE.inv()
        K = 2 * (R - eye) * (R + eye).inv()
        K = (K - eta * K.T * eta) / 2
        for Z in skews:
            direction = (eye - K / 2) * E * Z * H * E.inv() * (eye + K / 2)
            weights = s.Matrix(raw_coeff(direction))
            ans.append(n * weights.dot(vec))
    return s.Matrix(ans)


def test(d, markers):
    n = 4**d
    x0 = n // 16
    base = reader(d, x0, "rotate", 115)
    peak = 0
    err = 0
    wrong = 0
    for read in (base, rotate(base, n**6)):
        rows, slots, gain, missed = issued(n, markers, read)
        assert not any(missed), missed
        peak = max(peak, max(Q(abs(u), slots) for row in rows for u in row))
        S = s.Matrix(4, 4, read(zero)[:16]) / n**6
        g = S.T * eta * S
        D = design(g, 1, 2)
        left = (D.T * D).inv() * D.T
        with mp.workdps(60):
            u = mp.mpf(x0) / n
            c = mp.mpf(1) / 16
            gamma = mp.sqrt(mp.mpf(3) / 2) * c
            a = s.Rational(str(mp.cos(gamma * u)))
            da = s.Rational(str(-gamma * mp.sin(gamma * u)))
            wanted = [s.Rational(str(c * mp.cos(d * u))), s.Rational(str(c * mp.sin(d * u)))]
        L = s.zeros(4)
        L[2, 0] = da / a
        L[1, 2] = a * da
        geom = s.Matrix([0] * 6 + [(L * Z + Z * L.T)[2, 1] for Z in skews])
        for mark in range(2):
            value = measure(n, read, mark, markers)
            target = wanted[mark] * r[0]
            diff = left * (value - geom) - target
            err = max(err, *(abs(x) for x in diff))
            # Suppress the actual shift contribution, leaving coefficient 1, not 3.
            bad = s.Matrix(
                [
                    response(g, target, k, j, Z) / 3 - 2 * (Z * target)[j] / 3
                    for k, j in ((1, 2), (2, 1))
                    for Z in skews
                ]
            )
            wrong = max(wrong, *(abs(x) for x in (left * bad - target)))
    print(
        f"n={n}, 296 signed differences, peak/budget {float(peak):.6g}, two-label recovery {float(err):.6g}, no shift {float(wrong):.6g}",
        flush=True,
    )
    assert err < Q(2, n) and wrong > Q(1, 200)


if __name__ == "__main__":
    ranks()
    table = original.late_marker_table()
    for d in (3, 5, 8):
        test(d, table)
