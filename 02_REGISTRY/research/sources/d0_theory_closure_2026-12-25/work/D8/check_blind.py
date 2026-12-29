"""Д8. Все четыре вращения внутри карты. Точные угловые строки и семейство G=cT."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt

import sympy as s

from check_record import axes, generators, issued, matrix_reader, original, stored, unit, zero
from check_static import affine

eta = s.diag(1, -1, -1, -1)
direction = (1, -1, 1, 1)
clock = s.diag(1, 0, 0, 0)
space = s.diag(0, -1, -1, -1)[:, [0, 1, 3, 2]]


def signed(order):
    return s.Matrix.vstack(*[(1 if i > 0 else -1) * unit[abs(i) - 1, :] for i in order])


rotations = [
    signed(code) for code in ((1, -4, -2, 3), (1, 3, 4, 2), (1, 4, -2, -3), (1, -4, 2, -3))
]


def setup(backward=False, shear=False):
    rot = [z.T if backward else z for z in rotations]
    P = unit.copy()
    if shear:
        rot[2] = rot[3] * rot[2]
        if not backward:
            assert rot[2] == rot[1]
        P[3, 2] = 1
    return rot, P, tuple(s.Matrix(direction).T * P)


def cayley(r):
    k = 2 * (r - r.T)
    vals = [int(s.trace(x.T * k) / 2) for x in generators]
    assert sum((v * x for v, x in zip(vals, generators)), s.zeros(4)) == k
    assert r**3 == unit and (unit - k / 2) * r == (unit + k / 2)
    assert (unit + r).det() == 4 and (unit - k / 2).det() == 4
    assert r.det() == 1 and r.T * eta * r == eta
    assert all(c in (-2, 0, 2) for c in vals)
    return vals


def identities(backward=False, shear=False):
    """Full left-edge and origin rows, grouped by source and endpoint, before summation."""
    rot, P, sig = setup(backward, shear)
    for z in rot:
        cayley(z)
    f, b = s.symbols("f b", positive=True)
    e = (f * clock + b * space) * P
    det = e.det()
    assert det == f * b**3
    D = e.inv()
    angular = {}
    shifts = {}
    if not shear:
        assert len({tuple(z) for z in rot}) == 4
    loops = 0
    for (i, j), a, c in product(permutations(axes, 2), (-1, 1), (-1, 1)):
        w = ((i, a), (j, c), (i, -a), (j, -c))
        J = s.zeros(4)
        J[j, i] = 1
        J[i, j] = -1
        H = (det * D.T * J * D).applyfunc(s.cancel)
        Qr = unit
        p = 0
        edges = []
        for d, v in w:
            end = p + v * sig[d]
            V = Qr * (rot[d] if v > 0 else rot[d].T)
            edges.append((d, v, -p if v > 0 else -end, Qr if v > 0 else V))
            for u, L in ((p, Qr), (end, V)):
                for r, field in enumerate((clock * P, space * P)):
                    key = (r, u)
                    shifts[key] = (
                        shifts.get(key, s.zeros(4, 1)) + a * c * v * H * L * field[:, d] / 2
                    )
            p, Qr = end, V
        assert p == 0 and Qr == Qr.T and Qr == s.diag(*Qr.diagonal())
        if not shear:
            assert s.trace(Qr) == 0
        for d, v, p0, W in edges:
            key = (d, 0 if shear else p0)
            term = a * c * v * W.T * Qr * eta * H * W
            angular[key] = angular.get(key, s.zeros(4)) + term
        loops += 1
    assert loops == 48
    if shear:
        assert s.trace(angular[0, 0] * generators[0]).expand() == -4 * b**2
        y = sum((m * (f if r == 0 else b) for (r, u), m in shifts.items()), s.zeros(4, 1))
        assert (y - f * b**2 * s.Matrix([0, -4, -2, -2])).applyfunc(s.expand).is_zero_matrix
        print("shear: time boost -4 b^2; shift f b^2 (0,-4,-2,-2)")
        return
    assert all(m.applyfunc(s.expand).is_zero_matrix for m in angular.values())
    vec = s.Matrix([0, -1, 1, 1])
    for r, u in product((0, 1), range(-2, 3)):
        v = shifts[r, u]
        coeff = b**2 * {0: 0, 1: 2, 2: 1}[abs(u)] if r == 0 else -f * b * int(abs(u) == 2)
        assert (v - vec * coeff * s.sign(u)).applyfunc(s.expand).is_zero_matrix
    print(
        "48 loops: K matrices zero at %d offsets, y coefficients exact; inverse=%d"
        % (len(angular), backward)
    )


def continuum():
    """Compute Ricci in the original four coordinates, not by imposing any field equation."""
    u = s.symbols("u", real=True)
    v = s.Matrix(direction)

    def d(f, i):
        return direction[i] * s.diff(f, u)

    def ric(g):
        ig = g.inv()

        def gamma(k, i, j):
            return s.factor(
                sum(ig[k, m] * (d(g[m, j], i) + d(g[i, m], j) - d(g[i, j], m)) / 2 for m in axes)
            )

        G = [[[gamma(k, i, j) for j in axes] for i in axes] for k in axes]

        def entry(i, j):
            return s.factor(
                sum(
                    d(G[k][i][j], k)
                    - d(G[k][i][k], j)
                    + sum(G[k][k][p] * G[p][i][j] - G[k][j][p] * G[p][i][k] for p in axes)
                    for k in axes
                )
            )

        r = s.Matrix(4, 4, entry)
        R = s.factor(s.trace(ig * r))
        return (r - g * R / 2).applyfunc(s.factor), R

    f = 1 + u
    g = s.diag(f**2, -(f**4), -(f**4), -(f**4))
    G, R = ric(g)
    assert (G[0, 1] + 8 / f**2).simplify() == 0 and (G[0, 0] - 12 / f**2).simplify() == 0
    assert (R + 12 * (2 * f**2 - 1) / f**6).simplify() == 0
    h = s.symbols("h")
    assert (
        s.expand(
            f**2 * (2 * (f + h - (f - h)) + (f + 2 * h - (f - 2 * h)))
            - f * ((f + 2 * h) ** 2 - (f - 2 * h) ** 2)
        )
        == 0
    )
    q = s.Function("q")(u)
    g = s.exp(2 * q) * s.diag(1, -3, -3, -3)
    G, R = ric(g)
    du = -v * q.diff(u)
    assert (
        R == 0
        and (G - 2 * (q.diff(u) ** 2 - q.diff(u, 2)) * v * v.T).applyfunc(s.simplify).is_zero_matrix
    )
    assert (du.T * g.inv() * du)[0].simplify() == 0
    J = 3 * s.sqrt(3) * s.exp(4 * q) * g.inv() * du
    assert s.simplify(sum(d(J[i], i) for i in axes)) == 0
    print("16 components: vacuum G01=-8/f^2 G00=12/f^2; null profile G=2(q'^2-q'') du^2, box=0")


def reading(n, power=None, offset=0, backward=False, shear=False):
    m = n**6
    rot, P, signs = setup(backward, shear)
    keys = sum((cayley(r) for r in rot), [])

    @lru_cache(None)
    def read(x):
        t = 1 + Q(offset + sum(int(v) * (k // 2) for k, v in zip(x, signs)), n)
        if power is None:
            f, b, lens = int(m * t), int(m * t**2), m
            assert f == m * t and b == m * t**2
        else:
            u = t**power
            f, b, lens = int(m * u), isqrt(int(3 * (m * u) ** 2)), int(m / u)
            assert b * b <= 3 * (m * u) ** 2 < (b + 1) ** 2
        e = (f * clock + b * space) * P
        vals = [int(z) for z in e] + [z * m for z in keys] * 2 + [lens] * 2 + [0] * 8
        assert len(vals) == 74 and max(map(abs, vals)) < 8 * m
        return tuple(vals)

    return read


def retention(n):
    coarse = reading(n)
    fine = reading(4 * n)
    w = matrix_reader(n, coarse)
    for k in (2, 4):
        child = reading(k * n, backward=k == 2)
        v = matrix_reader(k * n, child)
        for i, a, sign in product(axes, (0, 1), (-1, 1)):
            assert w(zero, a, ((i, sign),)) == v(zero, a, ((i, sign),) * k)
    assert not stored(w, matrix_reader(4 * n, fine))
    assert all(b == 4**6 * a for a, b in zip(coarse(zero), fine(zero)))
    parent, _ = affine(n, coarse, zero, 1, 1, 0)
    parts, x = s.eye(5), zero
    for _ in range(4):
        z, x = affine(4 * n, fine, x, 1, 1, 0)
        parts *= z
    diff = n * (parent - parts)
    assert diff[:4, :4] == s.zeros(4)
    lead = s.Matrix([0, -1, 2, -1]) / 8
    assert max(map(abs, diff[:4, 4] - lead)) <= Q(2, n)
    assert max(map(abs, diff[:4, 4])) > Q(1, 5)


def finite():
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        retention(n)
        count = 0
        for power, rev, offset in product((None, -1, 1, 2), (False, True), (0, 1)):
            read = reading(n, power, offset, rev)
            rows, slots, gain, miss = issued(n, markers, read)
            assert miss == [[], []]
            peak = max(abs(v) for row in rows for v in row)
            assert peak < slots and peak * n**4 <= gain
            count += 1
        for power in (None, -1, 1, 2):
            rows, slots, gain, miss = issued(n, markers, reading(n, power, 0, False, True))
            assert all(67 in col and 71 in col for col in miss)
            for i in (67, 71):
                for v in rows[i]:
                    assert abs(v) > slots and 16 * abs(v) > n * gain
        print(
            "n=%d: %d x 148 sides pass; shear fails both signs 67,71; R,M kept 1:2 and 1:4, shift gap > h/5"
            % (n, count)
        )


if __name__ == "__main__":
    identities()
    identities(True)
    identities(shear=True)
    continuum()
    finite()
