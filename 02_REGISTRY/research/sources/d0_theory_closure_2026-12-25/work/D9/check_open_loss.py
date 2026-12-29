"""Identity and integer checks for the null-wave counterexample in OPEN_LOSS_RU.md."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product, permutations, combinations
import sympy as s
from issued_rows import original, generators, issued, matrix_reader, zero, identity, add

unit = s.eye(4)
eta = s.diag(1, -1, -1, -1)
S = s.diag(s.Matrix([[1, s.Rational(1, 2)], [1, -s.Rational(1, 2)]]), -1, 1)
G = S.T * eta * S
assert S.det() == 1


def biv(i, j):
    return (unit[:, i] * unit[:, j].T - unit[:, j] * unit[:, i].T) * G


U, V, J = biv(0, 2), biv(0, 3), biv(2, 3)


def basis(A):
    M = S * A * S.inv()
    coeff = [M[i, j] * z[i, j] for (i, j), z in zip(combinations(range(4), 2), generators)]
    assert all(x.is_integer for x in coeff)
    assert sum((a * b for a, b in zip(coeff, generators)), s.zeros(4)) == M
    return list(map(int, coeff))


B1, B2, B3 = map(basis, (J, U, V))
kap = Q(1, 8)


def reader(n, at=Q(0), sign=1):
    m = n**6

    @lru_cache(None)
    def node(x):
        t = kap * (at + Q(x[1], 2 * n))
        vals = identity(m)
        fr = m * S * (unit + s.Rational(t) * J)
        assert all(z.is_integer for z in fr)
        vals[:16] = list(map(int, fr))
        for a in (0, 1):
            z = sign * (-1) ** ((x[0] // 2 + a) % 2)
            if z == 1:
                j, c, d = 0, Q(0), Q(-1)
            else:
                j = -2 / (1 + t * t - (kap / (2 * n)) ** 2)
                c = -2 * t / (1 + t * t)
                d = (1 - t * t) / (1 + t * t)
            tick = kap * n**5
            for k in range(6):
                vals[16 + 24 * a + 6 + k] = round(tick * j * B1[k])
                vals[16 + 24 * a + 12 + k] = round(tick * (c * B2[k] + d * B3[k]))
                vals[16 + 24 * a + 18 + k] = round(tick * (c * B3[k] - d * B2[k]))
        return tuple(vals)

    return node


def algebra():
    t, d = s.symbols("t d", real=True)

    def e(sig):
        return unit + sig * t * J

    def rotation(t):
        return (unit + t * J) * (unit - t * J).inv()

    def E(i, j):
        return unit[:, i] * unit[:, j].T - unit[:, j] * unit[:, i].T

    def area(i, j, sig):
        Y = e(sig).inv()
        return ((1 + t * t) * G * Y.T * E(i, j) * Y).applyfunc(s.cancel)

    def nr(X):
        return unit + X + X * X / 2

    def zero(A):
        assert A.applyfunc(s.cancel).is_zero_matrix

    W = unit[:, 0] * unit[:, 1].T
    assert U * U == V * V == W and U * V == V * U == s.zeros(4)
    zero(rotation(t) * e(-1) - e(1))
    zero(e(1).T * G * e(1) - s.diag(G[:2, :2], -1 - t * t, -1 - t * t))
    a = -d / (1 + t * (t + d))
    zero((unit - a * J) * rotation(t) * rotation(t + d).inv() - (unit + a * J))
    assert rotation(t) * unit[:, 0] == unit[:, 0] and rotation(t) * unit[:, 1] == unit[:, 1]

    def angular(sig):
        if sig == 1:
            return [s.zeros(4)] * 2 + [-V, U]
        c = -2 * t / (1 + t * t)
        b = (1 - t * t) / (1 + t * t)
        return [s.zeros(4)] * 2 + [c * U + b * V, c * V - b * U]

    for j, B in enumerate([V, -U], 2):
        zero(rotation(t) * B - angular(-1)[j] * rotation(t))
    print("Exact rational frame, Cayley edge 1 and the two null rotations.")
    for sig in (-1, 1):
        # Signed layer gauge, flat transport in spatial directions.
        A = [s.zeros(4), s.zeros(4), -sig * V, sig * U]
        for j in (2, 3):
            zero(A[j] * e(sig)[:, j] - t * unit[:, 0])
        rel = [unit, e(sig).inv() * e(sig).subs(t, t + d)]
        rel.extend(e(sig).inv() * nr(d * A[j]) * e(sig) for j in (2, 3))
        obs = sum(((rel[i] - unit)[i, :] for i in range(4)), s.zeros(1, 4))
        zero(obs - s.Matrix(1, 4, [s.trace(R - unit) for R in rel]))
        for i in range(1, 4):
            residual = s.zeros(4)
            for j in range(1, 4):
                if i == j:
                    continue
                B = area(i, j, sig)
                for a in (-1, 1):
                    R = nr(a * d * A[j])
                    residual += a * R * B.subs(t, t + (a * d if j == 1 else 0)) * nr(-a * d * A[j])
            zero(residual)
        for i, j in permutations(range(1, 4), 2):
            for a, b in product((-1, 1), repeat=2):
                frame = e(sig)
                step = s.zeros(4, 1)
                pref = unit
                for axis, r in [(i, a), (j, b), (i, -a), (j, -b)]:
                    other = frame + (sig * r * d * J if axis == 1 else s.zeros(4))
                    P = pref * nr(r * d * A[axis])
                    step += r * (pref * frame[:, axis] + P * other[:, axis]) / 2
                    pref = P
                    frame = other
                zero(pref - unit)
                zero(step - 2 * sig * a * b * d * int({i, j} == {2, 3}) * (j - i) * unit[:, 0])
        # The unrotated common frame, two adjacent phases at the ends of the 0-link.
        B0 = G * E(0, 1)
        total = 8 * t * d * B0
        for j in (2, 3):
            p = angular(-sig)[j]
            q = angular(sig)[j]
            B = area(0, j, 1)
            zero(p * e(1)[:, j] - t * unit[:, 0])
            zero(q * e(1)[:, j] - t * unit[:, 0])
            part = s.zeros(4)
            for a in (-1, 1):
                P = nr(a * d * p)
                C = nr(-a * d * q)
                part += a * (P * C * B + B * P * C + 2 * P * B * C)
            zero((part - G * part.T * G) / 2 - 2 * d * ((p + q) * B - B * (p + q)))
            total += part
        zero(total - G * total.T * G)
    print(
        "All unrounded K derivatives exactly zero, both phases. "
        "All spatial displacements and phase-independent axial shifts exact."
    )
    # Continuum metric.
    x, k = s.symbols("x k", real=True)
    b = s.sqrt(1 + k * k * x * x)
    assert s.simplify(-2 * b.diff(x, 2) / b + 2 * k * k / (1 + k * k * x * x) ** 2) == 0
    print("Ric_11=-2*kappa^2/(1+kappa^2*v^2)^2, sources zero.")


def peak(A):
    return max(map(abs, A))


def axial(word, a, i, b, n, cnt):
    mat = unit
    x = zero
    disp = s.zeros(4, 1)
    for _ in range(cnt):
        prev = mat
        mat = mat * word(x, a, ((i, b),))
        disp += b * (prev + mat) * unit[:, i] / (2 * n)
        x = add(x, i, 2 * b)
    return mat, disp


def numerics(n, markers):
    total = 0
    top = Q(0)
    for v, phase in product([Q(0), Q(1, 16), Q(-1, 16)], (1, -1)):
        read = reader(n, v, phase)
        child = reader(4 * n, v, 1)
        rows, slots, gain, missed = issued(n, markers, read)
        assert missed == [[], []], (n, v, phase, missed)
        assert all(4**6 * v0 == w0 for v0, w0 in zip(read(zero)[:16], child(zero)[:16]))
        top = max(top, max(Q(abs(z), slots) for pair in rows for z in pair))
        total += 2 * len(rows)
        coarse = matrix_reader(n, read)
        fine = matrix_reader(4 * n, child)
        for a, i in product((0, 1), range(4)):
            A = []
            for b in (-1, 1):
                N, w = axial(coarse, a, i, b, n, 1)
                M, c = axial(fine, a, i, b, 4 * n, 4)
                assert abs((M - N).trace()) * n**6 < 16
                assert (
                    max(
                        abs(p - q)
                        for p, q in zip(M.charpoly().all_coeffs(), N.charpoly().all_coeffs())
                    )
                    * n**6
                    < 64
                )
                assert peak(w - c) * n**7 < 16
                assert peak((M - N) * unit[:, i]) * n**6 < 16
                if i == 1 and phase == -1:
                    assert peak(M - N) * n > s.Rational(1, 8)
                A.append(N)
            assert peak(A[0] + A[1] - 2 * unit) * n**2 < 2
            assert peak(A[0].inv() + A[1].inv() - 2 * unit) * n**2 < 2
        for a, i, j in product((0, 1), range(4), range(4)):
            if i >= j:
                continue
            Qw = coarse(zero, a, ((i, 1), (j, 1), (i, -1), (j, -1)))
            if i == 0:
                assert peak(Qw - unit) * n > s.Rational(1, 8)
                if j == 1:
                    assert (4 - Qw.trace()) * n**2 > s.Rational(1, 32)
            else:
                assert peak(Qw - unit) * n**6 < 32
    print(
        "n",
        n,
        ":",
        total,
        "old integer sides, max/budget",
        float(top),
        "straight trace, endpoint, displacement and closed tests verified.",
    )


if __name__ == "__main__":
    algebra()
    table = original.late_marker_table()
    for n in (64, 256, 1024):
        numerics(n, table)
