"""Д8. Две одинаковые мерки, независимые 45 строк до второго порядка.

Каждое число хранит тройку точных коэффициентов при 1, h/384 и (h/384)^2.
Петли и независимые пробы вычисляются до обращения к тождествам.
"""

from itertools import product, combinations, permutations
from functools import lru_cache
import numpy as np
from fractions import Fraction as Q

v = np.array([1, -1, 0, 0], dtype=object)
n = np.array([1, 1, 0, 0], dtype=object)
E = np.eye(4, dtype=object)
G = np.diag(v + np.array([0, 0, -1, -1], dtype=object))
step_scale = 384
axes = range(4)
H = np.outer(n, n) / Q(2)
T = np.diag(np.array([0, 0, 1, 1], dtype=object))
V = E - H - T


def wedge(a, b):
    return np.outer(a, b) - np.outer(b, a)


N = [wedge(E[i], v) @ G for i in range(4)]


class J:
    def __init__(self, a, b=None, c=None):
        self.val = np.array(
            [a, np.zeros_like(a) if b is None else b, np.zeros_like(a) if c is None else c],
            dtype=object,
        )

    def __add__(self, o):
        if isinstance(o, J):
            return J(*(self.val + o.val))
        return J(self.val[0] + o, *self.val[1:])

    def __sub__(self, o):
        return self + (-o)

    def __neg__(self):
        return J(*(-self.val))

    def __mul__(self, o):
        if not isinstance(o, J):
            return J(*(self.val * o))
        a, b, c = self.val
        d, e, f = o.val
        return J(a * d, a * e + b * d, a * f + b * e + c * d)

    def __matmul__(self, o):
        if not isinstance(o, J):
            return J(*(self.val @ o))
        a, b, c = self.val
        d, e, f = o.val
        return J(a @ d, a @ e + b @ d, a @ f + b @ e + c @ d)

    @property
    def t(self):
        return J(*self.val.transpose(0, 2, 1))

    def tr(self):
        return J(*self.val.trace(axis1=1, axis2=2))

    def inv(self):
        a, b, c = self.val
        return J(a, -b, b @ b - c)

    def det(self):
        a, b, c = self.val
        assert (b.trace() ** 2 - (b @ b).trace()) % 2 == 0
        return J(1, b.trace(), c.trace() + (b.trace() ** 2 - (b @ b).trace()) // 2)

    def times(self, b):
        return self * J(*b.val[:, None, None])


def Z():
    return J(np.zeros_like(E))


id = J(E)


def ints(a):
    x = np.array(a, dtype=object)
    z = np.vectorize(int, otypes=[object])(x)
    assert (z == x).all(), x
    return z


def basis(m, A, c, T2=(0, 0, 0), V2=(0, 0, 0), P2=(0, 0, 0)):
    a = A
    f = c
    gamma2 = Q(27, 128) * f * f

    @lru_cache(None)
    def make(j):
        C = [Q(1), Q(-1, 2), Q(-1, 2)][(m + j) % 3]
        S = [0, 1, -1][(m + j) % 3]
        B = f * C * (Q(1, 4) * V + Q(1, 4) * H - Q(3, 2) * T)
        psi = Q(17, 12) * f * C
        e1 = j * a * (2 * H + T)
        e2 = j * j * ((3 * a * a + gamma2) * H + (a * a + gamma2 / 2) * T)
        e = J(
            E,
            ints(step_scale * (e1 + B)),
            ints(
                step_scale * step_scale * (e2 + e1 @ B + T2[(m + j) % 3] * T + V2[(m + j) % 3] * V)
            ),
        )
        o = J(1, int(ints(step_scale * psi)), int(ints(step_scale * step_scale * psi * psi / 2)))
        z = J(
            np.zeros((4, 1), dtype=object),
            ints((3 * step_scale * f * S * v)[:, None]),
            ints((-6 * step_scale * step_scale * f * S * j * a * v)[:, None]),
        )
        P = a + Q(3, 16) * f * S
        p = P2[(m + j) % 3] + j * (gamma2 - Q(3, 16) * a * f * S)
        return e, o, z, P, p

    @lru_cache(None)
    def frame(j):
        e, o, z, _, _ = make(j)
        return e, e.times(o), z, e.det()

    @lru_cache(None)
    def rot(j, i, b):
        if i < 2:
            return id
        _, _, _, P, p = make(j)
        return J(
            E,
            ints(step_scale * b * P * N[i]),
            ints(step_scale * step_scale * (b * p * N[i] + P * P * (N[i] @ N[i]) / 2)),
        )

    return frame, rot


def run(frame, rot):
    ev, ph, y, K = Z(), J(0), J(np.zeros((4, 1), dtype=object)), [Z() for i in axes]
    for i, j in permutations(axes, 2):
        D = wedge(E[i], E[j])
        L = J(D)
        for a, b in product((-1, 1), repeat=2):
            edges = ((i, a), (j, b), (i, -a), (j, -b))
            delta = (
                [np.zeros((4, 1), dtype=object)]
                + [(s * E[r])[:, None] for r, s in edges]
                + [np.zeros((4, 1), dtype=object)]
            )
            ds = [delta[r] + delta[r + 1] for r in range(5)]
            layers = [0]
            for r, s in edges:
                layers.append(layers[-1] + n[r] * s)
            for base in set(-q for q in layers):
                e, theta, z, mass = frame(base)
                mass = mass * (a * b)
                ei = e.inv()
                ti = theta.inv()
                q = L @ z
                pref = [id]
                for r, (axis, sgn) in enumerate(edges):
                    pref.append(pref[-1] @ rot(base + layers[r], axis, sgn))
                W = (ei @ (pref[-1] - id) @ G) @ ei.t
                vs = J(np.zeros((4, 1), dtype=object))
                suffix = [None] * 5
                for r in range(4, -1, -1):
                    th = frame(base + layers[r])[1]
                    u = th @ ds[r]
                    vs = vs + pref[r] @ u
                    if base + layers[r] == 0:
                        B = ti @ pref[r] @ th
                        P = (B.t @ q) @ ds[r].T
                        ev = ev + P.times(mass)
                        ph = ph + P.tr() * mass
                    if r == 4:
                        suffix[r] = u
                    else:
                        suffix[r] = u + rot(base + layers[r], *edges[r]) @ suffix[r + 1]
                vv = ti @ vs
                if base == 0:
                    y = y - (L @ vv).times(mass)
                    A = (L.t @ W).tr() * 2 + (q.t @ vv).tr()
                    ev = ev + (id.times(A) - ((L @ W.t) + (L.t @ W)) * 2 - q @ vv.t).times(mass)
                    ph = ph - (q.t @ vv).tr() * mass
                tail = id
                angular = J(G) @ ei.t @ L.t @ ei
                for r in range(3, -1, -1):
                    axis, sgn = edges[r]
                    R = rot(base + layers[r], axis, sgn)
                    if sgn == 1 and base + layers[r] == 0:
                        K[axis] = K[axis] + (
                            (R @ tail @ angular @ pref[r]) * 2
                            + R @ suffix[r + 1] @ q.t @ ti @ pref[r]
                        ).times(mass)
                    if sgn == -1 and base + layers[r + 1] == 0:
                        K[axis] = K[axis] - (
                            (tail @ angular @ pref[r + 1]) * 2
                            + suffix[r + 1] @ q.t @ ti @ pref[r + 1]
                        ).times(mass)
                    tail = R @ tail
    out = []
    for i in axes:
        for a, b in combinations(axes, 2):
            out.append((K[i] @ (wedge(E[a], E[b]) @ G)).tr().val)
    return ev.val, ph.val, y.val, np.array(out).T


def reduced(A, c, *args):
    Y = []
    for m in range(3):
        e, p, y, k = run(*basis(m, A, c, *args))
        assert not any(np.any(x[:2]) for x in (e, p, y, k))
        assert p[2] == 0
        assert np.all(e[2] == e[2, 0, 0] * np.outer(n, v))
        assert k[2, 0] + k[2, 6] == 0
        assert len(set(k[2, x] for x in [13, 15, 20, 22])) == 1
        assert not np.any(np.delete(k[2], [0, 6, 13, 15, 20, 22]))
        Y.append([e[2, 0, 0], k[2, 0], k[2, 13]])
    return np.array(Y).T / Q(step_scale * step_scale)


def check():
    # Строки степени 1 линейны по A,c, степени 2 однородно квадратичны.
    # Три подстановки разделяют A^2,A*c,c^2. Три фазы проверяются отдельно.
    for A, c in [(1, 0), (0, 1), (1, 1)]:
        C = np.array([Q(1), Q(-1, 2), Q(-1, 2)], dtype=object)
        S = np.array([0, 1, -1], dtype=object)
        T2 = -Q(129, 32) * c * c * C - 4 * A * c * S
        V2 = Q(47, 16) * c * c * C + 3 * A * c * S
        P2 = Q(93, 128) * c * c * S + Q(5, 8) * A * c * C
        out = reduced(A, c, T2, V2, P2)
        assert not np.any(out), out
    print("48 oriented paths, three phases, E 16 K 24 phi 1 through order 2, y 4 through order 1")
    print("without correction E_00[0]/h^2 =", reduced(0, 1)[0, 0])
    assert reduced(0, 1)[0, 0] == Q(-93, 2)


if __name__ == "__main__":
    check()
