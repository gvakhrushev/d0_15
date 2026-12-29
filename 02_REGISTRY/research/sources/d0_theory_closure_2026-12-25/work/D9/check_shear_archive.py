"""D9. All exact single-sign differences vanish at a non-Einstein smooth metric."""

from itertools import combinations, permutations, product
from functools import lru_cache
import sympy as s
from issued_rows import original, issued, identity, generators, matrix_reader, add, zero

unit = s.eye(4)
r = [unit[:, j] for j in range(4)]
eta = s.diag(1, -1, -1, -1)
H = r[1] * r[2].T
pairs = list(combinations(range(4), 2))
Q = s.Rational
C = r[0].row_join(r[2]).row_join(r[3]).row_join(r[1])
D = [s.diag(1, *[1 if i == j else -1 for i in range(1, 4)]) for j in range(4)]
D[0] = unit


def family(k):
    return (unit, D[3], D[3], D[1]) if k != 1 else (unit, D[1], D[2], D[3])


def field(n, at, phase, kind, slope=Q(1, 2)):
    m = n**6
    d = family(kind)

    @lru_cache(None)
    def read(x):
        vals = identity(m)
        t = at + Q(x[0], 2 * n)
        f = Q(1, 8) + slope * t
        U = C ** ((phase + sum(u // 2 for u in x[1:])) % 3)
        E = U * (unit + f * H)
        for i, w in enumerate(E):
            assert int(m * w) == m * w
            vals[i] = int(m * w)
        for i in (1, 2, 3):
            R = U * d[i] * C.T * U.T
            K = 2 * (R - R.T)
            assert (unit - K / 2) * R == unit + K / 2
            for slot, ((j, k), B) in enumerate(zip(pairs, generators)):
                v = m * K[j, k] * B[j, k]
                for a in (0, 1):
                    vals[16 + 24 * a + 6 * i + slot] = int(v)
        if kind == 2:
            vals[64] = m + int(m * t)
            vals[65] = m - int(m * t / 2)
        return tuple(vals)

    return read


def tests(n, markers):
    nprobe = 0
    for kind, phase, at in product((0, 1, 2), range(3), (Q(0), Q(1, 16) + Q(1, n))):
        get = field(n, at, phase, kind)
        rows, slots, _, miss = issued(n, markers, get)
        assert miss == [[], []]
        assert not any(u or v for u, v in rows), (
            n,
            kind,
            phase,
            at,
            [(i, x) for i, x in enumerate(rows) if any(x)],
        )
        nprobe += len(rows) * 2
    print("n", n, nprobe, "exact zero signed differences", flush=True)


def algebra():
    f, t = s.symbols("f t")
    B = unit + f * H
    for kind in (0, 1):
        d = family(kind)
        v = [(unit + d[i]) * B[:, i] / 2 for i in range(4)]
        assert v[0] == r[0]
        for i in range(1, 4):
            assert v[i] == (kind * r[i])
            assert ((unit + d[i]) * B.inv().T[:, i]).diff(f).is_zero_matrix
        for p in range(3):
            for i in (1, 2, 3):
                R = C**p * d[i] * C ** (-1 - p)
                assert R**3 == unit
                K = 2 * (R - R.T)
                assert (unit - K / 2) * R == unit + K / 2
                for X in generators:
                    V = (unit + R) * X * (unit + R)
                    assert all(x.is_integer for x in V)

        def shift(i, j):
            return v[i] + d[i] * v[j]

        if kind == 1:
            for i in range(4):
                A = [shift(i, j) if j > i else d[j] * shift(j, i) for j in range(4) if i != j]
                assert s.Matrix.hstack(*A).rank() == 3
        else:
            for i, j in pairs:
                assert shift(i, j) == shift(j, i)
        for i in range(1, 4):
            N = B.inv() * d[i] * B
            assert max(abs(u) for u in (2 * N - 2 * unit).diagonal()) == 4
        A = sum(2 * ((r[i] + r[j]).T * B.inv() * shift(i, j))[0] - 4 for i, j in ((0, 1), (2, 3)))
        assert A == (-4 if kind else -6)
    E = unit + (Q(1, 8) + t / 2) * H
    g = E.T * eta * E
    q = g.inv() * g.diff(t) / 2
    assert g.det() == -1 and s.simplify(q.trace()) == 0
    assert s.simplify(-(q.diff(t) + q * q).trace()) == -Q(1, 8)
    print("Two families, signed cycles, projected columns, ranks, old costs and Ricci00 exact.")


def direct(n):
    for kind, phase in product((0, 1, 2), range(3)):
        get = field(n, Q(1, 32), phase, kind)
        fine = field(4 * n, Q(1, 32), phase, kind)
        W = matrix_reader(n, get)
        V = matrix_reader(4 * n, fine)

        def walk(w, p):
            x = zero
            A = unit
            b = s.zeros(4, 1)
            for i, j in p:
                P = A * w(x, 0, ((i, j),))
                b += j * (A + P)[:, i] / 2
                A = P
                x = add(x, i, 2 * j)
            return A, b

        for i in range(4):
            x = add(zero, i, 2)
            assert tuple(4**6 * u for u in get(x)) == fine(add(zero, i, 8))
            for j in (1, -1):
                w = ((i, j),)
                A, b = walk(W, w)
                P, c = walk(V, w * 4)
                if kind != 1:
                    assert b == c / 4
                if i:
                    assert A != P
                else:
                    assert A == P
        for (i, j), p, q in product(permutations(range(4), 2), (-1, 1), (-1, 1)):
            A, b = walk(W, ((i, p), (j, q), (i, -p), (j, -q)))
            assert A == unit
            if kind != 1 or min(i, j) == 0:
                assert b.is_zero_matrix
            else:
                assert not b.is_zero_matrix
    print(
        "Raw storage at old origins, both signs, 48 loops, affine shifts, failure of 4-child rotation."
    )


if __name__ == "__main__":
    algebra()
    direct(64)
    markers = original.late_marker_table()
    for n in (64, 256, 1024):
        tests(n, markers)
