"""Two changes of the same affine preparation, with the original signed price."""

from math import isqrt
from fractions import Fraction as Q
from functools import lru_cache
from sympy import eye, Rational, diag
import check_record as D

markers = D.original.late_marker_table()
unit = eye(4)
U = unit[:, [1, 2, 0, 3]]
W = unit[:, [0, 1, 3, 2]] * diag(1, 1, 1, -1)
P = unit[:, [1, 2, 3, 0]] * diag(1, 1, 1, -1)
N = unit.copy()
N[0, 1] = 1
for n in (64, 256):
    m = n**6
    for k in (4, 6):
        for label, J, S, t in (
            ("old", unit, unit, Rational(1)),
            ("A", U, N, Rational(1, 2)),
            ("B", W, P, Rational(1)),
        ):
            e = t * J * S
            w = S.T[:, 0] / t
            z = S.T[:, 1] / t
            q = J[:, 0]
            idx = 66 + list(J[:, 1]).index(1)

            @lru_cache(None)
            def cache(x):
                v = D.identity(m)
                slope = sum(x[j] * w[j] for j in range(4)) * Rational(k, 2 * n * isqrt(n))
                f = e + q * z.T * slope
                assert all(y.is_integer for y in m * f)
                v[:16] = [int(y) for y in m * f]
                return tuple(v)

            rows, slots, gain, _ = D.issued(n, markers, lambda x: cache(tuple(x)))
            out = [Q(r, slots) for r in rows[idx]]
            assert out == [-Q(2 * k, 9), Q(2 * k, 9)]
            print(n, label, idx, *out)
