"""Д8. Целые платежи на каждом старом начале. Калибровка,
несколько различных профилей и независимая исходная выдача.
"""

from functools import lru_cache
from fractions import Fraction as Q
from math import isqrt
from itertools import permutations, product
import sympy as sy

from check_record import generators, add, zero, issued, original
from check_drift import setup, basis

eta = sy.diag(1, -1, -1, -1)
eye = sy.eye(4)
axis = range(4)
signs = (-1, 1)


def odd(x):
    return x if x % 2 else x + 1


def prepare(n, start, k, part, coherent=False):
    from mpmath import mp

    m = n**6
    unit = 2 * isqrt(n)
    raw = setup(n, start, k, part)

    @lru_cache(None)
    def read(x):
        data = list(raw(x))
        if coherent:
            with mp.workdps(70):
                u = mp.mpf(2 * start + x[0] + x[1]) / (2 * n)
                gam = mp.sqrt(mp.mpf(3) / 2) / 16
                q = -gam * mp.tanh(gam * u)
                for a in (0, 1):
                    b = mp.mpf(1 - a) / 16
                    data[64 + a] = int(mp.nint(m * mp.exp(b * u)))
                    data[66 + 4 * a] = int(mp.nint(4 * m * b * mp.cosh(gam * u)))
                    for i, js in enumerate(basis):
                        for r in js:
                            data[16 + 24 * a + 6 * i + r] = int(mp.nint((q + b) * m / n))
        for i in (0, 5, 10, 15, 64, 65, 16, 22, 40, 46):
            data[i] = odd(data[i])
        for i in (66, 70):
            data[i] = unit * round(Q(data[i], unit))
            data[i + 1] = -data[i]
        return tuple(data)

    return read


def inspect(n, read, mk, mark, *, central):
    m = n**6
    T = n**12 * isqrt(n)
    start = read(zero)
    refs = sy.Matrix(start[66 + 4 * mark : 70 + 4 * mark])
    unit = sy.Rational(start[0], m)
    assert start[0] % 2 and start[64 + mark] % 2

    @lru_cache(None)
    def step(p, i, s):
        r = add(p, i, 2 * s)
        k = 16 + 24 * mark + 6 * i
        entry = read(add(p, i, s))[k : k + 6]
        raw = sum((v * g for v, g in zip(entry, generators)), sy.zeros(4))
        R = (2 * m * eye - s * raw).inv() * (2 * m * eye + s * raw)
        gain = sy.Rational(read(r)[64 + mark], read(p)[64 + mark])
        U = R * gain
        shift = s * (read(p)[0] * eye + read(r)[0] * U)[:, i] / (2 * n * m)
        return U, shift, r

    def issue(r, t, s, u):
        P = eye
        y = sy.zeros(4, 1)
        x = zero
        for i, d in ((r, s), (t, u), (r, -s), (t, -u)):
            U, q, x = step(x, i, d)
            y += P * q
            P = P * U
        assert x == zero
        V = (P * eta + y * refs.T / m) / unit
        response = 0
        for i in (r, t):
            j, sig = mk[(r, s), (t, u), i]
            z = T * V[i, j]
            if central and (r < 2) != (t < 2):
                assert z.q % 2 == 1
            assert abs(z) < 8 * T
            response += sig * int(sy.floor(z + sy.Rational(1, 2)))
        return start[0] ** 3 * response

    table = {
        (r, t, s, u): issue(r, t, s, u)
        for r, t in permutations(axis, 2)
        for s, u in product(signs, repeat=2)
    }
    assert len(table) == 48
    return table


def check():
    mk = original.late_marker_table()
    for j in (3, 4, 6, 8):
        n = 4**j
        k = 2 ** (j.bit_length() - 1)
        part = Q(j - k, k)
        peaks = []
        allrows = []
        active = []
        for coherent in (True, False):
            data = prepare(n, n // 8, k, part, coherent)
            rows, slots, gain, missed = issued(n, mk, data)
            assert not any(missed), missed
            peaks.append(max(abs(w) for pair in rows for w in pair) / slots)
            allrows.append(rows)
            for a in (0, 1):
                table = inspect(n, data, mk, a, central=True)
                for (r, t, s, u), value in table.items():
                    if (r < 2) == (t < 2):
                        assert value == 0
                    else:
                        other = (1 - r if r < 2 else r, 1 - t if t < 2 else t, s, u)
                        assert value == -table[other]
                active.append(sum(bool(v) for v in table.values()))
                assert sum(table.values()) == 0

                # Compare a fresh perturbation against the independent
                # original integer issuer. Only the start is affected by y.
                def change(x, a=a, data=data):
                    src = list(data(x))
                    if x == zero:
                        src[66 + 4 * a] += 1
                    return tuple(src)

                new_table = inspect(n, change, mk, a, central=False)
                factor = 2 * (2 * n**6 * isqrt(n)) ** 3
                assert sum(new_table.values()) * factor == rows[66 + 4 * a][1]
        distinct = sum(tuple(lhs) != tuple(rhs) for lhs, rhs in zip(*allrows))
        assert distinct and sum(active) > 0
        print(
            f"n={n} 4 sums of 48 = 0, nonzero terms {active}, 296 pass, largest/slots={max(peaks):.7f}, distinct paired responses={distinct}"
        )


if __name__ == "__main__":
    check()
