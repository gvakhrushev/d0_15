"""Two shifted boxes, finite first moments and the original 148 one-sided costs."""

from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from math import isqrt
from check_mean import nearest_root
from issued_rows import identity, zero, original, issued, add

axes = range(4)
bits = list(product((0, 1), repeat=4))
sig = (1, -1, -1, -1)


def wave(n, b, j, sgn=1, alpha=Q(1, 4), factor=1):
    m = n**6

    @lru_cache(None)
    def get(x):
        parity = sgn * (-1 if (sum(z * t for z, t in zip(x, b)) // 2) % 2 else 1)
        f = 1 + parity * (Q(1, 4) + alpha * Q(x[j], 2 * n))
        v = identity(m)
        for k in (0, 5, 10, 15):
            v[k] = nearest_root(f, m)
        v[64] = v[65] = nearest_root(1 / f, m)
        y = -factor * sig[j] * parity * nearest_root(4 * alpha**2 / f**3, m)
        v[66 + j] = v[70 + j] = y
        return tuple(v)

    return get


def angle_and_frame():
    """Differentiate the four prefixes, fixing the varied edge, before simplification."""
    from itertools import permutations, combinations

    signs = (-1, 1)
    words = [
        (i, j, si * sj, ((i, si), (j, sj), (i, -si), (j, -sj)))
        for i, j in permutations(axes, 2)
        for si, sj in product(signs, repeat=2)
    ]
    assert len(words) == 48
    # For a right variation of the frame at the endpoints, the derivative of
    # each prefix is the difference of its two endpoint values.
    for i, j in permutations(axes, 2):
        v = (Q(2), Q(3), Q(-5), Q(7))

        def t(x):
            return v[x]

        total = [Q(0)] * 4
        for a, b, eps, w in words:
            if (a, b) != (i, j):
                continue
            pref = Q(1)
            for d, sign in w:
                new = pref * t(d) ** sign
                total[d] += eps * sign * (new + pref - 2) / 2
                pref = new
            assert pref == 1

        def diff(q):
            return (t(q) - 1 / t(q)) / 2

        def avg(q):
            return (t(q) + 1 / t(q) + 2) / 4

        assert total[i] == -4 * diff(j) * avg(i) and total[j] == 4 * diff(i) * avg(j)
    # Angular and translational first variations at a positive edge (0,axis).
    # h = 1/8 is a formal value in this identity, not a refinement level.
    h = Q(1, 8)
    alpha = Q(1, 4)
    for axis, (a, c) in product(axes, combinations(axes, 2)):

        def V(i, j, a=a, c=c):
            return sig[j] * (int((i, j) == (a, c)) - int((i, j) == (c, a)))

        deriv = []
        for i, j, eps, w in words:
            x = zero
            for k, (ax, s0) in enumerate(w):
                start = x if s0 == 1 else add(x, ax, -1)
                x = add(x, ax, s0)
                if ax != axis:
                    continue
                root = tuple(-z for z in start)

                def vec(p, w=w, k=k, s0=s0):
                    # twice the displacement derivative divided by h^2
                    return s0 * sum(
                        (1 if t == k else 2) * s1 * V(p, r) for t, (r, s1) in enumerate(w) if t >= k
                    )

                ang = eps * s0 * (V(i, j) * sig[j] - V(j, i) * sig[i])
                trn = [eps * (vec(i) * (j == d) - vec(j) * (i == d)) for d in axes]
                deriv.append((root, ang, trn))
            assert x == zero
        for b, d in product(bits[1:], axes):
            phase = (-1) ** b[d]
            angular = Q(0)
            shift = Q(0)
            for root, ang, trn in deriv:
                theta = -1 if sum(z * t for z, t in zip(root, b)) % 2 else 1
                f = 1 + theta * (Q(1, 4) + h * alpha * root[d])
                angular += f * ang / (32 * h)
                shift += trn[d] * (-2 * sig[d] * alpha * theta) / 64
            expect = -sig[axis] * (1 - b[axis]) * phase * alpha * V(d, axis) / 2
            assert angular == expect and shift == -expect
    print("48 original words; frame variation and all 1440 tests of the angular variation.")


def tests():
    # Enumerate the actual translated words, retaining the common point twice.
    from collections import Counter

    cells = Counter([tuple(2 * (u + t) for u in z) for z in bits for t in (0, 1)])
    assert len(cells) == 31 and cells[(2,) * 4] == 2 and sum(cells.values()) == 32
    for b in bits:

        def character(z):
            return (-1) ** (sum(t * u for t, u in zip(b, z)) // 2)

        assert sum(w * character(z) for z, w in cells.items()) == 32 * (b == zero)
        for j in axes:
            assert sum(w * character(z) * z[j] // 2 for z, w in cells.items()) == 32 * (b == zero)
    import sympy as s

    chars = s.Matrix([[(-1) ** sum(t * u for t, u in zip(b, v)) for v in bits] for b in bits])
    assert chars * chars.T == 16 * s.eye(16)
    # Leaving the second box out changes a derivative even though the field converges.
    tab = original.late_marker_table()
    for n in (64, 256, 1024):
        m = n**6
        total = 0
        worst = Q(0)
        for b in bits[1:]:
            for j, sgn in product(axes, (-1, 1)):
                get = wave(n, b, j, sgn)
                rows, slots, gain, missed = issued(n, tab, get)
                assert slots * 8 * isqrt(n) == 9 * gain and missed == [[], []]
                total += sum(map(len, rows))
                worst = max(worst, max(Q(abs(k), slots) for row in rows for k in row))
                # The metric, the two reciprocal squares and the angular datum
                # are computed from the rounded letters separately.
                a = next(i for i in axes if b[i])
                for side in (0, 2):

                    def read(x, side=side):
                        r = get(add(x, a, side))
                        return Q(r[0], m) ** 2, Q(m, r[64]) ** 2, Q(m, r[65]) ** 2

                    avg = [
                        sum(w * u for w, u in zip(cells.values(), col)) / 32
                        for col in zip(*(read(x) for x in cells))
                    ]
                    assert max(abs(u - 1) for u in avg) * m < 6
                if sum(b) == 1 and b[j]:
                    points = [tuple(2 * u for u in v) for v in bits]
                    for r in (0, 64, 65):

                        def val(q, r=r):
                            return Q(get(q)[r], m) ** (2 if r == 0 else -2)

                        diff = n * sum(val(add(z, j, 2)) - val(z) for z in points) / 16
                        assert abs(diff - Q(sgn, 4)) * m < 10 * n
                    # Without the phase of the initial vector the price rejects both sheets.
                    _, _, _, no = issued(n, tab, wave(n, b, j, sgn, factor=0))
                    assert all(len(failed) == 6 for failed in no)
        assert total == 15 * 4 * 2 * 148
        print(
            "n",
            n,
            total,
            "original sides; worst/budget",
            float(worst),
            "31 sites: error < 6/n^6; one box: derivative +/-1/4.",
        )
    print("All 15 nontrivial characters, four first moments, two sheets, both signs.")


if __name__ == "__main__":
    angle_and_frame()
    tests()
