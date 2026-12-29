"""Independent checks of (1666)-(1721). No time evolution is simulated."""

from fractions import Fraction as Rat
from functools import lru_cache
from math import isqrt
import sympy as s


def zero(value):
    value = s.cancel(s.expand(value))
    if value != 0:
        raise AssertionError(value)


def potentials():
    r, x = s.symbols("r x", positive=True)
    f = 1 - 2/r

    def even(mu):
        return (mu**2*(mu + 2 + 6/r) + 36/r**2*(mu + 2/r))/(mu*r + 6)**2

    def radial(p, potential):
        return s.cancel(-s.diff(f*s.diff(p, r), r) + potential*p)

    zero(radial(r**3, (6 - 6/r)/r**2))
    a, b, c, d = s.symbols("a b c d")
    p = (r**4 + a*r**3 + b*r**2 + c*r + d)/(2*r + 3)
    coeff = s.Poly(s.fraction(radial(p, even(4)))[0], r).all_coeffs()
    sol, = s.solve(coeff, (a, b, c, d), dict=True)
    assert [sol[y] for y in (a, b, c, d)] == [3, 0, -6, 0]
    p = p.subs(sol)
    zero(radial(p, even(4)))
    slope = s.cancel(r*s.diff(p, r)/p - 2)
    zero(slope - (2*r**4 + 6*r**3 + 9*r**2 + 24*r + 18)
         / ((2*r + 3)*(r**3 + 3*r**2 - 6)))
    for term in s.fraction(s.cancel(even(4+x) - even(4))):
        assert min(s.Poly(term, r, x).coeffs()) > 0
    lam = s.symbols("lambda", positive=True)
    # Differentiate r^(-lambda) P by its logarithmic derivative.
    l = s.diff(p, r)/p - lam/r
    zero(r**2*(-s.diff(f*l, r) - f*l*l + even(4))
         - lam*(2*f*r*s.diff(p, r)/p + r*s.diff(f, r) - (1+lam)*f))
    wrong = radial(r**3, even(4)).subs(r, 3)
    assert wrong != 0
    print("barriers: odd r^3, even coefficients 3 0 -6 0, all degrees")
    print("wrong parity at r=3, residual", wrong)


def low_modes():
    """Vary the connection and Einstein tensor, with z = cos(theta)."""
    v, r, z, phi = xyz = s.symbols("v r z phi")
    one = 1 - z**2
    f = 1-2/r
    g = s.Matrix([[-f, 1, 0, 0], [1, 0, 0, 0],
                  [0, 0, r**2/one, 0], [0, 0, 0, r**2*one]])
    a0, d0, a, d, j, w = [s.Function(n)(v, r) for n in "A D a d j w".split()]
    h = s.Matrix([[a0+z*a, d0+z*d, j, one*w], [d0+z*d, 0, 0, 0],
                  [j, 0, 0, 0], [one*w, 0, 0, 0]])
    inv = g.inv()
    dinv = -inv*h*inv
    ids = range(4)

    @lru_cache(None)
    def conn(i, j1, k, var=False):
        if j1 > k:
            return conn(i, k, j1, var)
        val = 0
        for a1, b1 in (((inv, h), (dinv, g)) if var else ((inv, g),)):
            for l in ids:
                val += a1[i, l] * (s.diff(b1[l, k], xyz[j1])
                                   + s.diff(b1[l, j1], xyz[k])
                                   - s.diff(b1[j1, k], xyz[l])) / 2
        return s.cancel(val)

    def ric(i, j1):
        val = 0
        for k in ids:
            val += (s.diff(conn(k, i, j1, True), xyz[k])
                    - s.diff(conn(k, i, k, True), xyz[j1]))
            for l in ids:
                for b1 in (False, True):
                    val += (conn(k, k, l, b1)*conn(l, i, j1, not b1)
                            - conn(k, j1, l, b1)*conn(l, i, k, not b1))
        return s.cancel(val)

    dric = s.Matrix(4, 4, lambda i, k: ric(int(i), int(k)))
    ein = (inv*dric*inv - inv*(inv*dric).trace()/2).applyfunc(s.cancel)
    qvv, qvr, qrr = (ein[0, 0], ein[0, 1], ein[1, 1])
    qv, qr = [s.cancel(2*r**2*ein[i, 2]/one) for i in (0, 1)]
    pv, pr = [s.cancel(2*r**2*ein[i, 3]) for i in (0, 1)]
    diff = s.diff
    zero(qvv-2*diff(d0+z*d, r)/r)
    zero(qv-diff(j, r, 2)+2*j/r**2+diff(d, r)-2*d/r)
    zero(pv-diff(w, r, 2)+2*w/r**2)
    zero(r**2*qvr + diff(r*(a0+z*a), r) + 2*d0
         + z*(3*d - diff(j, r) - 2*j/r))
    zero(r**2*pr + diff(r**2*diff(w, r)-2*r*w, v))
    # General boundary jets subject only to (1688), with free radial derivatives.
    k, mass, spin, residual = [s.Function(n)(v) for n in ("k", "mass", "spin", "g")]
    y = r-2
    theta = {a: 4*k+residual/2+7*y, d: 3*y, j: 4*k*(1+y)+5*y**2,
             a0: mass/2+11*y, d0: 13*y, w: spin*(1-y/2)/2+17*y**2}

    def at2(expr):
        return s.expand(expr.subs(theta).doit().subs(r, 2))

    zero(4*at2(qrr).subs(z, 0)-diff(mass, v))
    zero(4*at2(pr)/3-diff(spin, v))
    zero(-8*at2(qvr).coeff(z)-4*at2(qr)-residual)
    zero(at2(qrr).coeff(z)-residual/8-diff(residual, v)/4-3*k/2)
    assert at2(qrr).coeff(z).subs({residual: 0, k: 1}).doit() != 0
    print("linearized Einstein tensor from metric: (1687),(1689),(1690) exact")
    print("even l=1 at r=2, k=1 g=0: Qrr =", at2(qrr).coeff(z).subs(
        {residual: 0, k: 1}).doit())


def angular():
    q, r, upper = s.symbols("q r R",positive=True)
    # A source saturating the bound on the third derivative in (1696).
    source = (r + 2*q + 3*q**2/r + 4*q**3/r**2 + 5*q**4/r**3)
    y, u = s.symbols("y u", positive=True)
    def integrate(expr, variable, low, high):
        return s.integrate(expr, (variable, low, high))
    v = -integrate(s.diff(source, q, 3).subs(r, y), y, r, upper)
    poly = sum(q**j/s.factorial(j)*integrate(
        s.diff(source, q, j).subs({q:0, r:y}), y, 10, r) for j in range(3))
    z = poly + integrate((q-u)**2*v.subs(q, u)/2, u, 0, q)
    zero(s.diff(z, r)-source)
    zero(s.diff(z, q, 3)-v)
    old = integrate(source.subs(r, y), y, 10, r)
    err = s.diff(old, q, 3).subs(q, 0)
    assert s.limit(err, r, s.oo) == s.Rational(12,5)
    assert s.limit(v.subs({q:0, upper:2*r})*r, r, s.oo) == -12
    print("angular reconstruction d_r Z = F, d_q^3 Z = V")
    print("naive d_q^3 at q=0 -> 12/5, repaired at R=2r: -12/r")


def durations():
    for p in (3, 4, 19, 101, 10001):
        a = Rat(1,p)
        rho = 2*a/(1-a)
        lam = rho/8
        ell = rho/8
        assert rho == Rat(2,p-1)
        assert lam < min(Rat(1,2),rho/4)
        margin = rho - max(ell, lam+ell)
        assert margin > 0
        assert a*p == 1 and rho*(1-a) == 2*a
        print(f"mass >= h^{p}   a={a}   rho={rho}   (1712) margin={margin}")
    for n in (8, 16, 24, 32, 64):
        # Integer shells in one octant. The last allowed z is the closest
        # point to the boundary for each x,y. This is an exact census.
        gap = n*n
        count = 0
        for i in range(n):
            for j in range(isqrt(n*n-1-i*i)+1):
                k = isqrt(n*n-1-i*i-j*j)
                gap = min(gap,n*n-i*i-j*j-k*k)
                count += (1+(i > 0))*(1+(j > 0))*(2*k+1)
        assert gap >= 1 and Rat(gap**8, n**19) >= Rat(1,n**19)
        print(f"n={n} holes={count} min alpha / h^19={gap**8}")


if __name__ == "__main__":
    potentials()
    low_modes()
    angular()
    durations()
