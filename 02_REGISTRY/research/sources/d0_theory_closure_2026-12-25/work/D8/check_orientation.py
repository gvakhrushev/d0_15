"""Д8. Проверяем полные сдвиги двух внешних углов на (Ск21–23)."""

import itertools as it
from sympy import Matrix, eye, diag, zeros, Rational as Q
from check_record import generators, original, issued, identity

N = 4
unit = eye(N)
r = [unit[:, i] for i in range(N)]
zero = zeros(N, 1)
h = Q(1, 64)
chi = Q(1, 16)
e = unit + Matrix([[1, 2, 0, -1], [0, 1, 2, 0], [-1, 0, -2, 1], [0, 2, 0, 0]]) / 128
b = e.inv()
eta = diag(1, -1, -1, -1)
J = Matrix([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1], [0, 0, -1, 0]])
assert J.T * eta + eta * J == zeros(N) and J.det() != 0


def cayley(A):
    return (unit - A / 2).inv() * (unit + A / 2)


signs = list(it.product((1, -1), repeat=2))


def corner(i, j, s, t):
    return tuple(s * r[i] + t * r[j])


def path(i, j, s, t, ee, kk):
    # Compute from positive-edge K, with the correct sign even when t < 0.
    a = tuple(s * r[i])
    p = corner(i, j, s, t)
    edge = (a if t > 0 else p, j)
    R = cayley(t * kk.get(edge, zeros(N)))
    shift = h * s * e[:, i] + h * t * (e[:, j] + R * ee.get(p, e)[:, j]) / 2
    return R, shift


def pair(i, j, s, t, ee, kk):
    P, p = path(i, j, s, t, ee, kk)
    Q0, q = path(j, i, t, s, ee, kk)
    R = P * Q0.inv()
    return R, p - R * q


def setup(i, j, st, m, D):
    s, t = st
    p = corner(i, j, s, t)
    ep = e.copy()
    ep[:, j] += (unit - cayley(D).inv()) * (2 * s * t * e[:, i] + e[:, j]) + s * chi * (
        unit - D / 2
    ) * m
    assert ep.det() > 0
    return {p: ep}, {(tuple(s * r[i]) if t > 0 else p, j): t * D}


def C(i, j, X):
    B = b * X
    return B[i, j] - B[j, i]


def paid(markers, frames, edges):
    n = 64
    width = n**6
    letters = {
        tuple(2 * q for q in p): [round(a * width) for a in mat] for p, mat in frames.items()
    }
    start = [round(a * width) for a in e]
    steps = {}
    for (pos, j), D in edges.items():
        coeffs = [(D.T * g).trace() / 2 for g in generators]
        assert sum((val * g for val, g in zip(coeffs, generators)), zeros(4)) == D
        steps[tuple(2 * Matrix(pos) + r[j])] = j, [round(val * width) for val in coeffs]

    def read(x):
        out = identity(width)
        out[:16] = letters.get(x, start)
        if x in steps:
            j, ks = steps[x]
            offset = 16 + 6 * j
            out[offset : offset + 6] = ks
        return tuple(out)

    rows, slots, gain, _ = issued(n, markers, read)
    for axis in range(4):
        for val in rows[66 + axis]:
            assert abs(val) <= slots and abs(val) * n**4 <= 32 * gain


markers = original.late_marker_table()
count = 0
tested = 0
for i, j in it.combinations(range(N), 2):
    for a, (s, t) in enumerate(signs):
        ss, tt = signs[(a + 1) % 4]
        for D in (zeros(N), h * J):
            for m in r:
                ee, kk = setup(i, j, (s, t), m, D)
                ee1, kk1 = setup(i, j, (ss, tt), -m, zeros(N))
                ee.update(ee1)
                kk.update(kk1)
                R, S = pair(i, j, s, t, ee, kk)
                Ri, Si = pair(j, i, t, s, ee, kk)
                R0, S0 = pair(i, j, ss, tt, ee, kk)
                assert R == cayley(D) and R * Ri == unit and R0 == unit
                assert (
                    S == s * t * h * chi * (unit + D / 2) * m / 2
                    and Si == -s * t * h * chi * (unit - D / 2) * m / 2
                )
                assert S0 == -ss * tt * h * chi * m / 2
                for v in b.columnspace():
                    assert s * t * C(i, j, (S - Si) * v.T) + 2 * ss * tt * C(i, j, S0 * v.T) == 0
                    count += 1
                if m == r[0]:
                    if D != zeros(N):
                        paid(markers, ee, kk)
                        tested += 1
                    for k, axis in it.combinations(range(N), 2):
                        for u, v in signs:
                            if (k, axis) == (i, j) and (u, v) in ((s, t), (ss, tt)):
                                continue
                            assert pair(k, axis, u, v, ee, kk) == (unit, zero)
print(
    count,
    "rational raw y cancellations; all 6 planes, 4 corners, both loop orders, both K profiles",
)

assert count == 768 and tested == 24
print("both signs of original y readings on 24 non-flat corner preparations")
