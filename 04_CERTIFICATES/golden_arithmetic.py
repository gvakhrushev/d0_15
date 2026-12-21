"""Exact arithmetic for a + b*phi, with phi = (1 + sqrt(5))/2."""

from fractions import Fraction as F
from operator import index


def mul(x, y):
    a, b = x
    c, d = y
    return (a * c + b * d, a * d + b * c + b * d)


def scale(c, x):
    return (c * x[0], c * x[1])


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def powphi(n):
    r = (F(1), F(0))
    factor = (F(0), F(1)) if n >= 0 else (F(-1), F(1))  # phi^-1 = phi - 1
    k = abs(index(n))
    while k:
        if k % 2:
            r = mul(r, factor)
        k //= 2
        if k:
            factor = mul(factor, factor)
    return r


def to_surd(x):                               # returns (p, q) meaning p + q√5
    return (x[0] + x[1] * F(1, 2), x[1] * F(1, 2))


def surd_pos(p, q) -> bool:                    # is p + q√5 > 0 ?  (exact, no floats)
    if p >= 0 and q >= 0:
        return p > 0 or q > 0
    if p <= 0 and q <= 0:
        return False
    if p < 0 < q:                              # q√5 vs −p, both ≥ 0 ⇒ square
        return 5 * q * q > p * p
    return p * p > 5 * q * q                    # p > 0 > q


def positive(x):
    """Strict sign test using only rational arithmetic."""
    return surd_pos(*to_surd(x))


def value(x):
    """Approximate a + b*phi. For opposite signs divide the exact norm by the conjugate."""
    a, b = x
    phi = (1 + 5**0.5) / 2
    if a * b < 0:
        norm = a*a + a*b - b*b
        return float(norm) / (float(a) - float(b) / phi)
    return float(a) + float(b) * phi
