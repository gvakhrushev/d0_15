"""Finite algebra for (4140)-(4160). Does not solve the Einstein evolution."""

from fractions import Fraction as F
from math import comb

import sympy as sp


def wave():
    # Rational points on the unit circle for one temporal shift.
    z = (3+4*sp.I)/5
    for shift in [z, sp.conjugate(z)]:
        for n in [2, 3]:
            value = sum((-1)**k*comb(n, k)*shift**k for k in range(n+1))
            assert sp.expand(value-(1-shift)**n) == 0
            # Average over four initial phases, exact for the square.
            phases = [sp.I**k for k in range(4)]
            proj = sp.re if n == 2 else sp.im
            avg = sum(proj(p*value)**2 for p in phases)/4
            assert avg == (sp.Rational(4, 5))**n/2
            assert avg != 0 and avg != sp.Rational(1, 2)
    # Covector with tangential component and nonzero shift.
    for bn in (F(-1, 5), F(1, 5)):
        for sign in (-1, 1):
            k, tangent = bn+sign*F(3, 4), F(1, 4)
            ann = F(9, 16)-bn**2-tangent**2
            assert k*k-2*bn*k-ann-tangent**2 == 0 and 0 < abs(k) < 1
            L = ann+bn*k
            speed = -L/(k-bn)
            v, Q = k, ann+2*bn*k
            I, O = Q+(1-bn)*v, Q-(1+bn)*v
            assert O**2-I**2 == -4*k*L == 4*k*(k-bn)*speed
            assert (O**2 > I**2) == (speed > 0)
            assert -4*k*ann != O**2-I**2
    print("4145-4147: two finite-difference multipliers, 4 oblique rays, wrong shift rejected")


def powers():
    for i in range(1, 90):
        e = F(1, 20+i)
        theta = F(1, 2)+e
        p = 3+theta
        gamma = 4-p
        assert 7-2*p == -2*e == 2*gamma-1 < 0
        assert 1+gamma-p == -1-2*theta < 0
        assert 5+gamma-2*p == -3*theta < 0
        for a in (F(1, 2)+2*e, F(9, 10), F(1)):
            assert 1+a+2-p == 2+a+1-p == a-theta >= e
            assert 1+a+5-2*p == a-2*theta < 0
            assert a-theta-F(1, 2) <= -e
    a, theta, lam = F(13, 25), F(53, 100), F(27, 50)
    assert a < F(21, 40) < theta < lam
    # Exact exponents for N=2^1000, after removing the fixed smooth factors.
    N = 2**1000
    assert F(2)**(1000*(lam-theta)) == 1024
    assert F(2)**(1000*(a-theta)) == F(1, 1024)
    assert N == 1024**100
    print("4143-4149: 89 choices approaching 1/2, powers at 2^1000 are 1024 and 1/1024")


def extrapolate(f, k, u):
    return (f[k]+u*(f[k]-f[k-1])
            +u*(u+1)*(f[k]-2*f[k-1]+f[k-2])/2)


def third(f, k):
    return f[k]-3*f[k-1]+3*f[k-2]-f[k-3]


def recover():
    x = sp.Symbol("x")
    f = dict(zip(range(-4, 2), sp.symbols("f0:6")))
    coarse = {i: f[2*i] for i in (-2, -1, 0)}
    for side in (0, 1):
        u = (x+side)/2
        err = extrapolate(f, side, x)-extrapolate(coarse, 0, u)
        # Recover the linear form from its response to each new third difference.
        weights = []
        for i in range(-1, side+1):
            impulse = {f[k]: comb(k-i+2, 2) if k >= i else 0 for k in f}
            weights.append(sp.expand(err.subs(impulse)))
        rebuilt = sum(w*third(f, i-1) for i, w in enumerate(weights))
        assert sp.expand(err-rebuilt) == 0
        assert weights[-1] != 0
        assert all(sum(abs(c) for c in sp.Poly(w, x).all_coeffs()) < 12 for w in weights)
    g = dict(zip(range(-5, 1), sp.symbols("g0:6")))
    interp = {i: extrapolate(g, i, x) for i in range(-3, 1)}
    df = {i: third(g, i) for i in (-2, -1, 0)}
    assert sp.expand(third(interp, 0)-extrapolate(df, 0, x)) == 0
    # Angular truncation error and the time exponent.
    assert F(3)-F(5, 2) == F(1, 2)
    assert 3-(2+F(27, 50)) == F(23, 50) > 0
    print("4155-4159: both half-intervals, causal recovery and shift commutation exact")


def start():
    def f(x):
        return 1+x*x+max(F(0), x)**3/6

    def diff(r, t):
        return sum((-1)**j*comb(3, j)*f(t-j*r) for j in range(4))

    for j in range(10):
        r, t = F(1, 2**j), F(7, 13)
        values = [diff(r, k*r) for k in range(1, int(t/r)+1)]
        for k, item in enumerate(values, 1):
            assert item**2 <= r**5*min(k*r, 3*r)
        assert r*sum(v**2 for v in values) <= 3*r**6*t
        if not values:
            assert diff(r, t) != 0  # fine levels are necessary for (4159).
        else:
            assert values[0] == r**3/6
    print("4160: 10 dyadic prefixes, empty coarse sample does not fix the continuous trace")


if __name__ == "__main__":
    wave()
    powers()
    recover()
    start()
