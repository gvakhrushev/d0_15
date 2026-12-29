"""Finite checks of the spherical transfer and its two physical endpoints."""

from fractions import Fraction as Q
from itertools import product
from math import cos, sin, pi, sqrt

import sympy as s
from sympy.integrals.quadrature import gauss_legendre


def identities():
    k, r, t, z = s.symbols("k r t z", positive=True)
    density = 4*s.pi*r**2*s.sin(k*r)/(k*r)
    ball = 4*s.pi*(s.sin(k*r)-k*r*s.cos(k*r))/k**3
    assert s.simplify(ball.diff(r)-density) == 0
    assert s.limit(ball, r, 0) == 0
    f = z**2 + z**4
    wave = s.integrate(s.sin(k*(t-z))/k*f, (z, 0, t))
    sie = s.integrate(s.sin(k*(t-z))/k*f.diff(z, 2), (z, 0, t))
    coe = s.integrate(s.cos(k*(t-z))*f.diff(z, 2), (z, 0, t))
    assert s.simplify(wave.diff(t, 2) - sie) == 0
    assert s.simplify(k**2*wave.diff(t) + coe - f.diff(z).subs(z, t)) == 0
    assert s.simplify(k**2*wave + sie - f.subs(z, t)) == 0
    assert s.simplify(k**2*wave.diff(t)+coe) != 0
    d = s.symbols("d", positive=True)
    primitive = s.integrate(z*f.diff(z, 2).subs(z, t-z), (z, 0, d))
    assert s.simplify((f.subs(z, t-d)/d).diff(d)
                      +(f.subs(z, t)-primitive)/d**2) == 0
    print("3768/3777/3783: sine, cosine, radial delay and ball identities exact, missing endpoint fails")


def grid():
    # Independent angular integral by quadrature; compare with the full Gram
    # formula including all ordered pairs. Deterministic and incomplete grid.
    h = Q(1, 4)
    points = [p for p in product(range(-1, 2), repeat=3) if sum(p) % 3]
    epoch = [Q(1, 7)*sum((j+1)*v for j, v in enumerate(p)) for p in points]
    u, w = gauss_legendre(22, 16)
    u, w = list(map(float, u)), list(map(float, w))
    errs = []
    for k in (0.25, 4., 9.):
        gram = 0.
        for i, p in enumerate(points):
            for j, q in enumerate(points):
                a = float(h)*k*sqrt(sum((x-y)**2 for x, y in zip(p, q)))
                gram += cos(float(epoch[i]-epoch[j]))*(sin(a)/a if a else 1.)
        quad = 0.
        for v, weight in zip(u, w):
            for n in range(48):
                b = 2*pi*n/48
                normal = (sqrt(1-v*v)*cos(b), sqrt(1-v*v)*sin(b), v)
                phase = [float(phase0)-k*float(h)*sum(x*y for x, y in zip(normal, p))
                         for phase0, p in zip(epoch, points)]
                quad += (weight/96)*(sum(map(cos, phase))**2+sum(map(sin, phase))**2)
        errs.append(abs(gram-quad)/max(1., gram))
        assert gram > 0
    assert max(errs) < 1e-11
    print(f"3759: {len(points)} sites, 3 frequencies, 1056 directions, relative discrepancy < 1e-11")


def exponents():
    # k=h^-p, a=h^b, 1<=b<=3; all changes of linear pieces in the bounds.
    for b in [1, Q(3, 2), 2, Q(5, 2), 3]:
        for p in [0, 1, b, 2, 3, 4]:
            cap = max(min(1, p), min(Q(3, 2), Q(p, 2)))
            extra = max(0, b-p)
            lattice = min(p, Q(3+p, 4), Q(3, 2))
            assert cap+extra >= max(1, Q(b, 2))
            assert lattice+extra >= Q(3+b, 4)
    assert min(2, Q(5, 4), Q(3, 2)) == Q(5, 4)
    assert Q(3, 2)-1 == Q(1, 2)
    print("3764/3787: checked 30 exponent pairs, lattice gain at k=h^-2 is h^(5/4)")


def focused():
    # A compact C^2 version of (3779), the negative shell cancels
    # the Newton potential and integrates the derivative over a full pulse.
    v, a, r, d = s.symbols("v a r d", positive=True)
    phi = v*(1-4*v**2)**4
    assert phi.diff(v).subs(v, 0) == 1
    assert s.integrate(phi.diff(v), (v, -Q(1, 2), Q(1, 2))) == 0
    assert s.simplify(s.integrate(d/(2*r*a)/d, (d, r-a, r+a)) - 1/r) == 0
    assert s.integrate((phi.diff(v, 2))**2, (v, -Q(1, 2), Q(1, 2))) > 0
    print("3779/3780: static shell mismatch 0, delayed derivative per point pair in sqrt(a)/r units 1")


def flux():
    # (3791) checked radially on 0 < r < 3 with two disjoint smooth transitions.
    r, t = s.symbols("r t")
    def cut(x):
        return 10*x**3 - 15*x**4 + 6*x**5

    u = (1+r+r**3)*t**2+(2+r*r)*t**3
    def lap(x):
        return s.diff(r*r*s.diff(x, r), r)

    full = where_t = outer = missed = 0
    for i, nu, chi in [(0, cut(r), 1), (1, 1, 1), (2, 1, cut(3-r))]:
        def integ(x):
            return s.integrate(s.expand(x), (r, i, i+1))

        full += integ(chi*(r*r*(nu*u).diff(t, 2)-lap(nu*u)))
        where_t += integ(r*r*chi*nu*u)
        outer += integ(lap(chi)*u)
        missed += integ(chi*(lap(nu*u)-nu*lap(u)))
    assert s.expand(full-where_t.diff(t, 2)+outer) == 0
    assert s.expand(missed) != 0
    print("3791: radial total flux residual 0, omitting the inner commutator leaves a nonzero term")


if __name__ == "__main__":
    identities()
    grid()
    exponents()
    focused()
    flux()
