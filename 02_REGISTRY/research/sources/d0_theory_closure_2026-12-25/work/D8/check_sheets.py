"""Original signed queries on the cone, including the two affine tests."""

from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt

import sympy as sym

from check_cone import block, value
from check_record import identity, issued, original

unit = sym.eye(4)
U = unit[:, [1, 2, 0, 3]]
W = unit[:, [0, 1, 3, 2]] * sym.diag(1, 1, 1, -1)
P = unit[:, [1, 2, 3, 0]] * sym.diag(1, 1, 1, -1)
N = unit.copy()
N[0, 1] = 1
J0 = unit[:, [0, 2, 1, 3]] * sym.diag(1, 1, -1, 1)
cases = ((unit, unit, sym.Integer(1)), (U, N, sym.Rational(1, 2)), (W, P, sym.Integer(1)))


def threshold(markers):
    assert markers[(1, 1), (2, 1), 1] == (2, 1)
    for n in (16, 64, 256):
        t = n**12 * isqrt(n)
        answers = []
        for k in (-3 * n // 8, 9 * n // 8):
            frame = sym.Matrix(block(0, k, n)).T
            v = -frame.inv().T
            b = value(1, k, n)
            assert v[0, 1] == 1 / b
            assert 1 + b * b in (Q(29, 4), Q(53, 4))
            assert all(w * t >= -8 * t + sym.Rational(1, 2) for w in (1, frame[1, 1], 1))
            answers.append(int(bool(2 * t * v[0, 1] >= 1)))
        assert answers == [0, 1]
        for old in (0, 1):
            for matches_f in (0, 1):
                assert {old ^ d ^ matches_f for d in answers} == {0, 1}
    print("one old receipt: V12=-2/5,2/7; opposite bits with the same c,f and initial bit")


def trial(n, k, J, S, t, markers):
    m = n**6
    rho = sym.Rational(k, 32 * isqrt(n))
    w, z = S.T[:, 0] / t, S.T[:, 1] / t
    u = J[:, 2]
    idx = 66 + list(u).index(1)

    @lru_cache(None)
    def read(x):
        coords = sym.Matrix(x)
        p = S * coords
        base = unit.copy()
        base[2:4, 2:4] = sym.Matrix(block(int(p[2]), int(p[3]), n // 64)).T
        vals = t * J * J0 * base * S + rho * J[:, 0] * z.T * w.dot(coords) / n
        assert vals.det() > 0 and max(map(abs, vals)) < 8
        assert all(a.is_integer for a in m * vals)
        out = identity(m)
        out[:16] = [int(a) for a in m * vals]
        return tuple(out)

    rows, cap, _, _ = issued(n, markers, lambda x: read(tuple(i // 2 for i in x)))
    ratio = [Q(a, cap) for a in rows[idx]]
    assert ratio == [-Q(25 * k, 288), Q(25 * k, 288)]
    return idx, ratio[1]


if __name__ == "__main__":
    markers = original.late_marker_table()
    threshold(markers)
    for n in (64, 256, 1024):
        for k in (10, 15):
            out = [trial(n, k, *case, markers) for case in cases]
            assert [i for i, _ in out] == [68, 66, 69]
            print(f"cone n={n} affine rows 68,66,69 both signs, |signal|/cap={out[0][1]}")
