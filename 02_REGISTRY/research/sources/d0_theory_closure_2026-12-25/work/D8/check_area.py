"""Д8. Полная площадь. Дискретные рёбра, ядро и слабые вариации."""

from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations, permutations, product

import sympy as s

from check_record import axes, centered, identity, issued, matrix_reader, original, stored, zero
from check_static import affine

pairs = list(combinations(axes, 2))


def amplitude(k):
    return Q(1, 2 ** (5 + 2 * (k.bit_length() - 1)))


def triangle(x):
    u = x % 1
    return min(4 * u, 2 - 4 * u) if u <= Q(1, 2) else max(2 - 4 * u, 4 * u - 4)


@lru_cache(None)
def value(j, m):
    return 1 + sum(amplitude(k) * triangle(Q(m, 4 ** (j + 1 - k))) for k in range(1, j + 1))


def grid(j, base):
    n = 4**j

    @lru_cache(None)
    def read(p):
        data = identity(n**6)
        val = n**6 * value(j, base + p[1] // 2)
        assert val.denominator == 1
        data[5] = val.numerator
        return tuple(data)

    return read


def check_profile():
    energy = 0
    for j in range(1, 7):
        n = 4**j
        data = [value(j, i) for i in range(n + 1)]
        assert all(Q(15, 16) <= x <= Q(17, 16) for x in data)
        for k in range(n):
            d = [value(j + 1, 4 * k + i) for i in range(5)]
            assert d[::4] == data[k : k + 2]
            assert d[0] + d[4] + 2 * sum(d[1:4]) == 4 * (data[k] + data[k + 1])
        energy += (n * amplitude(j)) ** 2
        assert n * sum((a - b) ** 2 for a, b in zip(data, data[1:])) == energy
        assert data[0] - 2 * data[1] + data[2] == -2 * amplitude(j)
    print("4 nested children: frame, affine shift, L2 energy identities on 5460 edges")


def old_probes():
    markers = original.late_marker_table()
    for j in (3, 4, 5):
        n = 4**j
        for base in (1, n // 3, n // 2 + 1):
            read = grid(j, base)
            other = grid(j + 1, 4 * base)
            w, v = matrix_reader(n, read), matrix_reader(4 * n, other)
            assert not stored(w, v)
            if base == 1:
                assert centered(w) * value(j, 1) == 2 * amplitude(j)
            _, _, _, fails = issued(n, markers, read)
            assert fails == [[], []]
            for (i, other_axis), a, b, r in product(pairs, (-1, 1), (-1, 1), (0, 1)):
                x, m = zero, s.eye(5)
                for d, sign in ((i, a), (other_axis, b), (i, -a), (other_axis, -b)):
                    cur, x = affine(n, read, x, d, sign, r)
                    m *= cur
                assert m == s.eye(5)
        print(
            "n=%d: 3 x 148 sides pass, all affine loops identical, S/h=%s"
            % (n, 2 * n * amplitude(j) / value(j, 1))
        )


def exact_mixed():
    """Mixed angular response along a gradient, before dividing by cosines."""
    q = s.symbols("q:4", nonzero=True)
    H = s.zeros(4)
    for i, j in pairs:
        H[i, j] = s.Symbol(f"h{i}{j}")
        H[j, i] = -H[i, j]
    rows = s.zeros(4, 1)
    # H stands for [Y,X] eta. Insert the probe on the positive edge
    # before inverting. Its positive base p carries (exp(ikp)-1)exp(-ikp).
    for (i, j), u, v in product(pairs, (-1, 1), (-1, 1)):
        for swap in (False, True):
            path = [(i, u), (j, v), (i, -u), (j, -v)]
            if swap:
                path = [(t, -a) for t, a in reversed(path)]
            phase = s.S.One
            for d, sign in path:
                nxt = phase * q[d] ** sign
                pos = phase if sign > 0 else nxt
                rows[d] += (-1) ** swap * u * v * sign * (1 - 1 / pos) * H[i, j]
                phase = nxt
            assert phase == 1
    for j in axes:
        formula = 2 * (1 + q[j]) * sum((q[i] - 1 / q[i]) * H[i, j] for i in axes)
        assert (rows[j] - formula).expand() == 0
    print("48 oriented loops: exact mixed angular symbol, including edge reversal")


def algebra():
    eta = s.diag(1, -1, -1, -1)
    T = s.Matrix(4, 4, s.symbols("u:16"))
    Y = T - T.trace() * s.eye(4)
    # Matrix of the trace subtraction in the 16 derivative equations.
    assert s.Matrix(list(Y)).jacobian(list(T)).det() == -3
    E = s.eye(4)
    rows = []
    for p, q in pairs:
        m = T[:, p] * E[:, q].T - T[:, q] * E[:, p].T
        rows.extend(m[i, j] - m[j, i] for i, j in pairs)
    assert s.Matrix(rows).jacobian(list(T)).rank() == 16
    # Check the polarization at non-diagonal E with a null first column.
    E = s.Matrix([[1, 1, 2, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    g = E.T * eta * E
    assert g[0, 0] == 0
    gen = []
    for i, j in pairs:
        gen.append((s.eye(4)[:, i] * s.eye(4)[:, j].T - s.eye(4)[:, j] * s.eye(4)[:, i].T) * g)
    v = s.Matrix(s.symbols("v:4"))
    w = g.inv() * v
    B = [s.eye(4)[:, i] * v.T - w * g[i, :] for i in axes]
    L = [[s.zeros(4) if i != j else x for j in axes] for i, x in product(axes, gen)]

    def polar(a, b):
        return (
            sum(
                ((a[i] * b[j] - b[j] * a[i] + b[i] * a[j] - a[j] * b[i]) * g.inv())[i, j]
                for i, j in pairs
            )
            * 2
        )

    assert s.Matrix([[polar(a, b) for a in L] for b in L]).rank() == 24
    for a in L:
        assert s.expand(polar(a, B) + 4 * sum((a[i] * w)[i] for i in axes)) == 0
    print("mixed and null metric: Hessian 24, coefficient -4; derivative ranks 16,16")


def weighted():
    unit = s.eye(4)
    eta = s.diag(1, -1, -1, -1)
    # Determinant-one Lorentz matrix for testing the algebraic identity. Actual shifts are affine in the affected column.
    K = 1 * (unit[:, 0] * unit[:, 1].T + unit[:, 1] * unit[:, 0].T)
    L = (unit - K / 2).inv() * (unit + K / 2)
    assert L.det() == 1 and L.T * eta * L == eta
    t = s.Rational(1, 16)
    z = s.Matrix([1, 2, -1, 3])
    y = s.Matrix([1, 1, 1, 1])
    n = 0
    for E in [unit, L, unit[:, [1, 2, 0, 3]], unit + unit[:, 0] * unit[:, 1].T]:
        B = E.inv()
        for i, j in permutations(range(4), 2):
            for p in range(4):
                if B[i, p]:
                    continue
                for q, slot in product(range(4), repeat=2):
                    if not B[slot, p] * B[i, q]:
                        continue
                    total = 0
                    for d in [t, -t]:
                        Bd = (E + d * unit[:, q] * unit[:, slot].T).inv()
                        assert Bd[i, p]
                        sd = z + (d * L[:, q] if slot == j else s.zeros(4, 1))
                        total += (1 + d * B[slot, q]) * ((L * eta + sd * y.T) * Bd.T)[p, j]
                    assert total == 2 * ((L * eta + z * y.T) * B.T)[p, j]
                    n += 1
    assert n == 171
    print("weighted recoveries", n)


if __name__ == "__main__":
    weighted()
    exact_mixed()
    algebra()
    check_profile()
    old_probes()
