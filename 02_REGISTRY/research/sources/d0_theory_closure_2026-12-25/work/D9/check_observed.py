"""Д9. Два допустимых класса невидимых гармоник и точные веса чтения."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import isqrt

import sympy as sp

from issued_rows import identity, issued, original

axes = range(4)
freq = Q(1, 3)
amp = (3, -2, -2, -1)


def value(k, c=freq):
    a, b = 1, c
    for _ in range(abs(k)):
        a, b = b, 2 * c * b - a
    return a


def wave(n, r, c=freq):
    m = n**6

    @lru_cache(None)
    def read(x):
        field = identity(m)
        field[5] = field[10] = 3 * m // 2
        field[15] = 3 * m
        v = value(r + sum(i // 2 for i in x), c)
        for t, s in enumerate((1, -1)):
            for i in axes:
                field[66 + 4 * t + i] = s * round(v * m * amp[i] / 16)
        return tuple(field)

    return read


def nearest_root(q):
    assert q > 0
    lo = isqrt(q.numerator // q.denominator)
    return lo + int((2 * lo + 1) ** 2 < 4 * q)


def mask(n, r, sgn=1):
    m = n**6

    @lru_cache(None)
    def read(x):
        phase = (r + 2 * (x[0] // 2) + x[1] // 2) % 4
        c = (1, 0, -1, 0)[phase]
        s = (0, 1, 0, -1)[phase]
        f2 = 1 + Q(c, 32 * n)
        f = nearest_root(m * m * f2)
        half = nearest_root(m * m * f2 / 4)
        field = identity(m)
        field[0] = field[4] = field[15] = f
        field[1], field[5], field[10] = half, -half, -f
        field[64] = field[65] = nearest_root(m * m / f2)
        for i in (66, 67, 70, 71):
            field[i] = -sgn * s * m // 16
        return tuple(field)

    return read


def weights():
    t = sp.symbols("t:4")

    def q(x):
        return 3 * x * x - 2 * x + 3

    e = sp.prod(1 + x for x in t)
    s = tuple(x + 1 / x for x in t)
    b = sum(3 * x - 2 for x in s)
    ps = (e * q(t[0]), e * b, sp.prod(x + 2 for x in s) * b)
    volumes = []
    for P, total in zip(ps, (64, 256, 4096)):
        terms = sp.expand(P).as_coefficients_dict()
        assert all(w > 0 and w.is_Integer for w in terms.values())
        assert sum(terms.values()) == total
        assert all(sp.expand(P.subs(x, -1)) == 0 for x in t)

        def inv(a):
            return frozenset(
                (tuple(int(mon.as_powers_dict()[x]) for x in t), c) for mon, c in a.items()
            )

        data = inv(terms)
        if total == 64:
            assert len(data) == 32
            assert all(
                c == (3, 1, 1, 3)[exps[0]] and all(e in (0, 1) for e in exps[1:])
                for exps, c in data
            )
        else:
            for i in axes:
                assert all(
                    (tuple((int(total == 256) - a if j == i else a) for j, a in enumerate(v)), c)
                    in data
                    for v, c in data
                )
                assert (
                    all(((v[i],) + v[1:i] + (v[0],) + v[i + 1 :], c) in data for v, c in data)
                    if i
                    else True
                )
        low = [min(v[i] for v, c in data) for i in axes]
        high = [max(v[i] for v, c in data) for i in axes]
        volumes.append((len(data), tuple(hi - lo + 1 for hi, lo in zip(high, low))))
        R = sp.expand(P * sp.prod(x ** (-a) for x, a in zip(t, low)))
        for x in t:
            R = sp.rem(R, q(x), x, domain="EX")
        assert sp.expand(R) == 0
    assert (3 + sp.Symbol("z") + sp.Symbol("z") ** 2 + 3 * sp.Symbol("z") ** 3) == sp.expand(
        (1 + sp.Symbol("z")) * q(sp.Symbol("z"))
    )
    print(
        "Positive integer weights 64, 256, 4096, all masks and all thirds. Sites and box lengths:",
        volumes,
    )


def wedge(x, y):
    return x * y.T - y * x.T


unit = sp.eye(4)
R = [unit[:, i] for i in axes]
pairs = list(combinations(axes, 2))
skew = [wedge(R[i], R[j]) for i, j in pairs]


def elimination():
    sv = sp.Matrix(sp.symbols("s:4"))
    z = sp.Matrix(sp.symbols("z:4"))
    C = sp.diag(*sp.symbols("c:4"))
    D = (C + unit) / 2
    p = unit - D
    G = sp.Matrix(4, 4, lambda i, j: sp.Symbol("g" + str(min(i, j)) + str(max(i, j))))
    H = C * G - G * C
    X = G * C * z
    r = sv.dot(z)
    # Weighted sum of the four equations (5), using s_i*a_i=p_i.
    A = sum(
        (
            sv[i] * (wedge(R[i], X) - z[i] * H) + p[i, i] * wedge(z[i] * sv - r * R[i], G[:, i])
            for i in axes
        ),
        sp.zeros(4),
    )
    assert (2 * A - 2 * wedge(sv, G * D * z) + r * H).expand().is_zero_matrix
    for i in axes:
        assert (wedge(sv, G[:, i]) * z - sv * (G * z)[i] + r * G[:, i]).expand().is_zero_matrix
    print("Identity (5) for arbitrary symmetric G, weighted sum and right contraction.")


def rows(G, s, C, F, z, one_mark):
    d = (unit + C) / 2
    r = s.dot(z)
    if one_mark:
        assert (s * (d * z).T - r * d).expand().is_zero_matrix
    assert sp.expand(s.dot(d * z) - d.trace() * r) == 0
    for j, X in product(axes, skew):
        V = X * G
        last = s.dot(V[:, j]) * z[j] - V[j, j] * r
        if C[j, j] == -1:
            assert sp.expand(last) == 0
        else:
            a = s[j] / (2 * (1 + C[j, j]))
            ans = (
                -2 * sp.I * F * s.dot(X[:, j]) + (V * C * z)[j] - (V * C).trace() * z[j] + a * last
            )
            assert sp.expand(ans) == 0


def modes():
    v = sp.Matrix(sp.symbols("u:4"))
    scale = sp.Symbol("L", positive=True)
    for j in axes:
        u = v.copy()
        u[j] = 0
        s = scale * u
        G = sp.Matrix(4, 4, lambda a, b: sp.Symbol("g" + str(min(a, b)) + str(max(a, b))))
        G[:, j] = u
        G[j, :] = u.T
        C = sp.diag(*sp.symbols("c:4"))
        C[j, j] = -1
        rows(G, s, C, 1, 2 * sp.I * scale * R[j], True)
    G = sp.diag(1, sp.Rational(-9, 4), sp.Rational(-9, 4), -9)
    for signs in product((-1, 1), repeat=4):
        direction = sp.Matrix(signs)
        y = G.inv() * direction
        assert direction.dot(y) == 0
        rows(G, direction * 2 * sp.sqrt(2) / 3, unit / 3, 0, y, False)
    print(
        "24 angular rows (7) on 4 full mask families and 16 mixed sign modes, scalar and joint frame rows."
    )


def integer_checks():
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        checks = []
        for read in [wave(n, r) for r in (0, 1)] + [mask(n, r) for r in range(4)]:
            rows, slots, _, missed = issued(n, markers, read)
            assert missed == [[], []]
            checks.append(Q(max(abs(x) for row in rows for x in row), slots))
        assert max(checks) < Q(1, 10**6)
        refusals = []
        for bad in (wave(n, 0, Q(1, 2)), mask(n, 1, -1)):
            _, _, _, missed = issued(n, markers, bad)
            assert all(col and all(16 <= k < 64 for k in col) for col in missed)
            refusals.append(tuple(map(len, missed)))
        print(
            "n",
            n,
            "pass",
            148 * len(checks),
            "sides < 1e-6 budget. Rejections (changed cosine, flipped beginning):",
            refusals,
        )
    assert all(value(m) != 1 for m in range(1, 65))


if __name__ == "__main__":
    weights()
    elimination()
    modes()
    integer_checks()
