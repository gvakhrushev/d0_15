"""D8. Exact mixed second variations and 148 original comparisons near u=0.

This tests the correction, not an entire infinite interpolated history.
Frequencies are rational points of a circle over Q[sqrt(-3)].
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import lcm

import numpy as np
import sympy as sp
from sympy.polys.matrices import DomainMatrix
from check_record import generators, identity, issued, original
from check_stored_wave import N, R0, R1, axes, basis, calc, evalrow, pairs, polar, unit, words

# Conjugate pairs (real + imag * sqrt(-3)), both components rational.
one = (Q(1), Q(0))
zeta = (Q(-1, 2), Q(1, 2))
flat = (one,) * 4


def mul(a, b):
    return a[0] * b[0] - 3 * a[1] * b[1], a[0] * b[1] + a[1] * b[0]


def star(a):
    return a[0], -a[1]


def conj(f):
    return tuple(star(a) for a in f)


def plus(f, g):
    return tuple(mul(a, b) for a, b in zip(f, g))


def exponent(f, d):
    value = one
    for x, i in zip(f, d):
        for _ in range(abs(int(i))):
            value = mul(value, x if i > 0 else star(x))
    return value


def circle(r):
    return Q(r * r - 3, r * r + 3), Q(2 * r, r * r + 3)


def kernels(indices):
    f = tuple(map(circle, indices))
    s = sp.Matrix([b for a, b in f])
    d = sp.diag(*[(1 + a) / 2 for a, b in f])
    u, v = sp.Matrix.hstack(s, d * s).T.nullspace()
    for b in (u, v):
        B = b * s.T
        assert B.trace() == 0 and s.T * B == sp.zeros(1, 4) and (B * d).trace() == 0
    return f, u * s.T, v * s.T


def check_span():
    cols = []
    for r in product((6, 7), (8, 9), (10, 11), (12, 13)):
        f, u, v = kernels(r)
        cols.extend(B.reshape(16, 1) for B in [u, v])
    C = sp.Matrix.hstack(*cols)
    assert C.rank() == 15
    assert C.row_join(sp.eye(4).reshape(16, 1)).rank() == 16
    print("four coordinates, trace-free span rank 15, trace added rank 16")


def wave(r):
    f, u, v = kernels(r)
    B = u + v
    scale = lcm(*(int(x.q) for x in B))
    mat = np.array(B * scale, dtype="i8")
    assert np.all(mat) and np.max(np.abs(mat.astype(object))) < 40000
    return f, mat, scale


def temporal():
    # The identities in (2) hold for arbitrary z=exp(i alpha), T=exp(i alpha n).
    z, t, R = sp.symbols("z t R", nonzero=True)
    delta = (z - 1 / z) / 2

    def D(f):
        return (f.subs(t, t * z) - f.subs(t, t / z)) / 2

    v = t + 1 / t
    w = (t - 1 / t) / delta

    # Extract coefficients in the Laurent polynomial over Q(z).
    def primitives(F):
        f = sp.Poly(sp.cancel(F * t**2), t)
        assert all(p[0] in (0, 4) for p, c in f.terms())
        return sum(t**k * f.nth(k + 2) / ((z**k - z ** (-k)) / 2) for k in (-2, 2))

    p = primitives((2 + w * D(v)) / R)
    dz = p - (2 * w * v - D(w * w)) / (2 * R)
    b = primitives(dz)
    e = primitives((p - dz) / R)
    for F in [
        D(w) - v,
        R * D(p) - 2 - w * D(v),
        2 * R * (p - D(b)) - 2 * w * v + D(w * w),
        p - D(b) - R * D(e),
    ]:
        assert sp.cancel(F) == 0
    q = 13
    k = 1
    for m in [36, 16, 4, 100]:
        k2 = next(b for b in range(1, q) if (b * m - k) % q == 0)
        assert all((t0 * k2 * m - t0 * k) % q == 0 for t0 in range(q))
        k = k2
    print("4 Laurent identities for arbitrary carrier frequency; old phases match mod 13")


def row_r(r):
    return slice(16 + 6 * r, 22 + 6 * r)


def real_field(a):
    return np.array(a, dtype=object)


def harmonic(d, f):
    return exponent(f, tuple(-v for v in d))


def accumulate(out, dest, amp, phase, den):
    # out stores real and imag as rational vector coefficients.
    for k in (0, 1):
        out[k, dest] += real_field(amp) * (phase[k] / int(den))


def first_terms(w):
    """Cross a correction with the slow background and the basic wave at three phases."""
    f, B, den = w
    A = R0 @ B
    Ap = (10 * R1 - R0) @ B
    # A/(10*den) is the change E0 B/R at R=1. Ap is its derivative.
    dw = np.array([2, -1, -1])
    b = np.zeros((3, 4, 4), dtype="i8")
    b[:, 2, 3] = b[:, 3, 2] = [0, 2, -2]
    angles = np.zeros((3, 4, 4, 4), dtype="i8")
    for i in [2, 3]:
        angles[:, i] = N[i] + dw[:, None, None] * N[5 - i]
    by_shift = {}
    for i, j, sign, edges in words():
        C1 = polar(R0, A, i, j) + polar(A, R0, i, j)
        C2 = 10 * (polar(A, b, i, j) + polar(b, A, i, j))
        slow = (
            10 * (polar(R1, A, i, j) + polar(A, R1, i, j))
            + polar(R0, Ap, i, j)
            + polar(Ap, R0, i, j)
        )
        terms = [t * np.roll(angles[:, r], -p[0], axis=0) for r, t, p in edges]
        W = by_shift.setdefault((0,) * 4, np.zeros((3, 40), dtype="i8"))
        W[:, :16] += 10 * sign * np.einsum("iab,...ba->...i", evalrow(A, i, j), sum(terms))
        for k, (r, t, p) in enumerate(edges):
            cut = k + int(t < 0)
            cur = C2 - p[0] * slow
            if cut < 4:
                cur = cur + sum(terms[cut:]) @ C1
            if cut > 0:
                cur = cur + C1 @ sum(terms[:cut])
            W = by_shift.setdefault(p, np.zeros((3, 40), dtype="i8"))
            W[:, row_r(r)] += sign * t * np.einsum("...ab,kba->...k", cur, basis)
    for j in [0, 1, -1]:
        carrier = (one if j == 0 else zeta if j == 1 else star(zeta), one, one, one)
        g = plus(f, carrier)
        out = np.zeros((2, 40), dtype=object)
        for p, W in by_shift.items():
            for t, block in enumerate(W):
                phase = mul(harmonic(p, g), exponent(carrier, (-t, 0, 0, 0)))
                accumulate(out, slice(None), block, phase, 3 * den)
        yield g, out


def pure(w, v):
    f, B, den = w
    g, C, den2 = v
    freq = plus(f, g)
    out = np.zeros((2, 40), dtype=object)
    A, D = R0 @ B, R0 @ C
    for i, j, sign, edges in words():
        block = np.einsum("ab,kba->k", polar(A, D, i, j) + polar(D, A, i, j), basis)
        for r, t, p in edges:
            accumulate(out, row_r(r), sign * t * block, harmonic(p, freq), den * den2)
    return freq, out


def translate(H, f):
    out = np.zeros((2, 40, 40), dtype=object)
    for d, T in H.items():
        a, b = exponent(f, d)
        for i, j in zip(*np.nonzero(T)):
            out[0, i, j] += int(T[i, j]) * a
            out[1, i, j] += int(T[i, j]) * b
    return np.block([[out[0], -3 * out[1]], [out[1], out[0]]])


def rational_solve(mat, N):
    rhs = -N.reshape(80)
    aug = np.column_stack([mat, rhs])
    for row in aug:
        common = lcm(*(v.denominator for v in row))
        row[:] = [int(v * common) for v in row]
    Y, d, piv = DomainMatrix.from_Matrix(sp.Matrix(aug.tolist())).rref_den(method="FF")
    assert len(piv) == 60 and piv[-1] < 80
    coeff = np.zeros(80, dtype=object)
    coeff[list(piv)] = [Q(int(x), int(d)) for x in Y.to_Matrix()[:60, -1]]
    assert np.array_equal(mat @ coeff, rhs)
    return coeff.reshape(2, 40)


def solution():
    H, _ = calc(0)
    waves = [wave(r) for r in [(6, 9, 6, 9), (7, 9, 6, 9)]]
    w, v = waves
    vc = (conj(v[0]), v[1], v[2])
    for u in waves:
        assert not np.any(pure(u, u)[1])
    f, res = pure(w, vc)
    assert f[0] != one and f[1:] == flat[1:] and not np.any(res)
    terms = [*first_terms(w), *first_terms(v), pure(w, v)]
    assert len({f for f, N in terms}) == len(terms)
    result = []
    for f, rhs in terms:
        assert np.any(rhs) and f[1:] != flat[1:] and all(t[0] != -1 for t in f)
        s = [t[1] for t in f]
        assert 2 * s[0] * s[1] + s[1] * s[1] / 5 != s[2] * s[2] + s[3] * s[3]
        result.append((f, rational_solve(translate(H, f), rhs)))
    print("pure temporal output cancels; 7 complex systems rank 30, 560 rational residuals zero")
    return waves, result


def reader(data, n, center, omit=False):
    waves, corrections = data
    m = n**6
    h = Q(1, n)
    S = unit.astype(object)
    S[:2, :2] = [[1, Q(1, 2)], [-1, Q(1, 2)]]
    T = unit.astype(object)
    T[:2, :2] = [[Q(1, 2), -Q(1, 2)], [1, 1]]

    @lru_cache(None)
    def at(x):
        t = x[0]
        R = 1 + h * t
        w = (0, 2, -2)[t % 3]
        v = (2, -1, -1)[t % 3]
        B = np.zeros((4, 4), dtype=object)
        for f, A, d in waves:
            B += real_field(A) * (2 * exponent(f, x)[0] / d)
        corr = np.zeros(40, dtype=object)
        if not omit:
            for f, (a, b) in corrections:
                r, z = exponent(f, x)
                corr += 2 * (r * a - 3 * z * b)
        E0 = np.diag([R**2, 1, R, R])
        E0[1, 0] = Q(-1, 10)
        E = E0 + h / R * (E0 @ B) + h * h * corr[:16].reshape(4, 4)
        E[1, 1] += 2 * h * h * v / R**2
        for i in [2, 3]:
            E[i, i] -= 10 * h * h * v / (3 * R)
            E[i, 5 - i] += h * w
        vals = identity(m)
        vals[:16] = [round(m * u) for u in (S @ E).flat]
        for i in axes:
            K = np.zeros((4, 4), dtype=object)
            if i >= 2:
                K = h / R**2 * ((1 + h * w / R) * N[i] + v * N[5 - i])
            K += h * h * sum(c * X.astype(object) for c, X in zip(corr[row_r(i)], basis))
            K = S @ K @ T
            k = [K[r, u] * int(G[r, u]) for (r, u), G in zip(pairs, generators)]
            assert np.array_equal(
                K, sum(c * np.array(X.tolist(), dtype=int) for c, X in zip(k, generators))
            )
            for j, z in enumerate(k):
                vals[16 + 6 * i + j] = vals[40 + 6 * i + j] = round(z * m)
        assert max(map(abs, vals)) < 2 * m
        return tuple(vals)

    def read(offset):
        return at(tuple(u + int(v) // 2 for u, v in zip(center, offset)))

    return read


def main():
    temporal()
    check_span()
    data = solution()
    table = original.late_marker_table()
    for n in (4**24, 4**32):
        peak = Q(0)
        for center in ((0, 0, 0, 0), (1, -2, 1, 2), (2, 1, 1, 1)):
            rows, slots, gain, bad = issued(n, table, reader(data, n, center))
            if bad != [[], []]:
                print(
                    center,
                    bad,
                    [(i, float(Q(x[0], gain))) for i, x in enumerate(rows) if i in bad[0]],
                )
            assert bad == [[], []]
            peak = max(peak, Q(max(abs(z) for row in rows for z in row), slots))
        assert peak < Q(1, 80000)
        print(n, "3 stars, 444 comparisons, peak < 1/80000 of threshold")
        bad = issued(n, table, reader(data, n, (2, 1, 1, 1), True))[-1]
        assert (
            bad[0] == [1, 2, 3, 5, 6, 7, 9, 11, 13, 14] + list(range(16, 64)) and bad[0] == bad[1]
        )
        print("without correction: 10 frame rows and all 48 angles rejected on both sides")


if __name__ == "__main__":
    main()
