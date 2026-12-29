"""Нелинейный подъём нуля веса (период 3). Точные ряды, целые счета, два чтения."""

from functools import lru_cache
from fractions import Fraction as Q
from math import isqrt

import numpy as np
import sympy as s

from check_contact import design, skews, raw_coeff, measure, original, eta, issued, r
from check_curlwave import E, run, J
from check_thin import pencil, normal

g = s.Matrix([[-7, 2, 0, 0], [2, -1, 0, 0], [0, 0, 1, 0], [0, 0, 0, -1]])
z = r[2] + r[3]
y0 = 8 * z
D = design(g, 2, 3)
left = (D.T * D).inv() * D.T
scale = 64
cs = [2, -1, -1]
sn = [0, 1, -1]
u, v, w, p, q, t = skews
A = [-2 * (v + w) - 14 * (p + q), 2 * (v + w) + 6 * (p + q), -2 * u + 2 * t, 2 * u - 2 * t]
P = 144 * (v + w) + 408 * (p + q)
C = [s.zeros(4), 6 * t, P, -P]
B = s.zeros(4)
B[1, 1] = 24
B[2:, 2:] = s.Matrix([[-1392, 1368], [-1416, 1392]])


def mode(m, b, i):
    return b * (cs[m] if i else [2, -4, 2][m]) * A[i]


def compare():
    a, V = pencil(g, normal)
    K = (a - V / 2)[16:, 16:]
    column = s.Matrix(
        [M[i, j] for M in A for i in range(4) for j in range(i + 1, 4)] + [0] + list(y0)
    )
    assert (K * column).is_zero_matrix
    values = []
    for i, j in ((2, 3), (3, 2)):
        W = A[i] * g
        for Z in skews:
            L = Z * g * r[i] * y0.T
            values.append((W * Z + Z * W.T - (L - L.T) / 2)[i, j])
    assert s.Matrix(values) == D * g * y0 / 4
    assert g * y0 / 4 == 2 * (r[2] - r[3])
    assert (g.inv()[0, 0] * g[0, 0] - 1) * (1 + s.Rational(1, 2)) ** 2 == 3
    print("All 12 measurements agree with the same spurious null covector. Rank", D.rank())


def array(x):
    a = np.array(x.tolist(), dtype=object)
    o = np.vectorize(int, otypes=[object])(a)
    assert (a == o).all()
    return o


def exact(m, b, correction=True):
    @lru_cache(None)
    def frame(j):
        k = (m + j) % 3
        a = int(k == 0 and correction)
        e = J(E, None, array(a * B))
        yy = array(b * cs[k] * y0)
        return e, e.times(J(1, 0, -8 * a)), J(yy * 0, yy), e.det()

    @lru_cache(None)
    def rot(j, i, sign):
        if sign < 0:
            return rot(j - int(i == 0), i, 1).inv()
        k = (m + j) % 3
        L = mode(k, b, i) * g
        return J(E, array(L), array(L * L / 2 + sn[k] * int(correction) * C[i] * g))

    return run(frame, rot, E[0], array(g), array(3 * g.inv()) / Q(3))


def second():
    for m in range(3):
        f, psi, y, K = exact(m, 1)
        a, tau, Y, L = exact(m, -1)
        assert not any(np.any(x) for x in (f + a, psi, y, K, tau, Y, L)), (m, f[2], psi, y, K)
    u = exact(0, 1, False)[0]
    assert u[2, 2, 2] == 4608
    print(
        "All 3 phases, two independent 29-row blocks and common frame. Bare frame residual",
        u[2, 2, 2],
    )


def reader(n, m):
    M = n**6
    root = s.Rational(isqrt(3 * M * M), M)
    S = s.Matrix.hstack(-2 * r[1] + root * r[3], r[1], r[0], r[2])
    assert S.det() == root
    h = s.Rational(1, n * scale)

    def near(x):
        return int(round(Q(M * x)))

    @lru_cache(None)
    def layer(k):
        u = [0] * 74
        a = int(k == 0)
        e = S * (s.eye(4) + a * h * h * B)
        assert e.det() > 0
        u[:16] = map(near, e)
        for mark, b in enumerate((1, -1)):
            u[64 + mark] = near(1 - 8 * a * h * h)
            u[66 + 4 * mark : 70 + 4 * mark] = map(near, b * cs[k] * e * y0 / scale)
            for i in range(4):
                L = S * (h * mode(k, b, i) + sn[k] * h * h * C[i]) * S.T * eta
                pos = 16 + 24 * mark + 6 * i
                u[pos : pos + 6] = map(near, raw_coeff(L))
        assert max(map(abs, u)) < 3 * M
        return tuple(u)

    return lambda x: layer((m + x[0] // 2) % 3)


def real(n, table):
    peak = Q(0)
    err = 0
    seen = []
    for m in range(3):
        read = reader(n, m)
        rows, slots, gain, missed = issued(n, table, read)
        peak = max(peak, max(Q(abs(a), slots) for pair in rows for a in pair))
        assert not any(missed), (n, m, missed, float(peak))
        S = s.Matrix(4, 4, read((0, 0, 0, 0))[:16]) / n**6
        G = S.T * eta * S
        A = design(G, 2, 3)
        L = (A.T * A).inv() * A.T
        layer = []
        for mark, b in enumerate((1, -1)):
            M = measure(n, read, mark, table, 2, 3)
            X = b * cs[m] * g * y0 / (4 * scale)
            err = max(err, *(abs(y) for y in M - D * X), *(abs(y) for y in L * M - X))
            layer.append(L * M)
        seen.append(layer)
    wrong = 3 * sum(float(x[2]) ** 2 for x in seen[0])
    right = 3 * sum(float(sum(x[j][2] for x in seen) / 3) ** 2 for j in range(2))
    print(
        f"n={n}, 444 raw signs, peak {float(peak):.7g}, contact error {float(err):.6g}, spurious {wrong:.8g}, filtered {right:.6g}",
        flush=True,
    )
    assert err < Q(2, n) and wrong > 0.02 and right < 1 / n**2


if __name__ == "__main__":
    compare()
    second()
    table = original.late_marker_table()
    for n in (256, 4096, 65536):
        real(n, table)
