"""Algebra and finite adverse configurations for (3594)-(3625)."""

from cmath import exp
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product
from math import gcd, sqrt

import sympy as s


def rotations():
    # On constant 3x3 matrices the proper cubic group gives the same two
    # low projectors as Haar SO(3). Test the whole basis, including skew.
    group = []
    for p in permutations(range(3)):
        for e in product((-1, 1), repeat=3):
            m = s.Matrix(3, 3, lambda i, j: e[i] if j == p[i] else 0)
            if m.det() == 1:
                group.append(m)
    assert len(group) == 24
    for i, j in product(range(3), repeat=2):
        h = s.zeros(3)
        h[i, j] = 1
        low = sum(((1+3*m.trace())*(m*h*m.T) for m in group), s.zeros(3))/24
        assert low == h.trace()*s.eye(3)/3+(h-h.T)/2
        assert h-low == (h+h.T)/2 - h.trace()*s.eye(3)/3
    # Taking only scalar harmonics would also remove this nonzero tensor.
    f = s.diag(1, 0, -1)
    assert sum(((1+3*m.trace())*(m*f*m.T) for m in group), s.zeros(3)) == s.zeros(3)
    print("3594: 24 rotations, 9 basis matrices, scalar-only projection fails on diag(1,0,-1)")


def shell(u):
    return [(v, sum(x*x for x in v)) for v in product(range(1-2*u, 2*u), repeat=3)
            if u*u <= sum(x*x for x in v) < 4*u*u]


def primitive(v):
    d = gcd(*v)
    return tuple(k//d for k in v)


def lines():
    for u, v in [(1, 4), (2, 4)]:
        a, b = shell(u), shell(v)
        na, nb = [Counter(primitive(z) for z, _ in row) for row in (a, b)]
        direct = near = 0
        for x, xx in a:
            for y, yy in b:
                dot = x[0]*y[0]+x[1]*y[1]+x[2]*y[2]
                if dot > 0:
                    direct += dot*dot == xx*yy
                    # |n1-n2| <= 1/8 is equivalent to cos >= 127/128.
                    near += (128*dot)**2 >= 127**2*xx*yy
        assert direct == sum(na[k]*nb[k] for k in na) > 0
        assert direct < near
        print(f"3604: U,V={u},{v} parallel={direct}, within 1/8={near}, tested={len(a)*len(b)}")
    # Identity of the two powers after weighting, and the far/near Hessian.
    h, R, S, a, x = s.symbols("h R S a x", positive=True)
    weighted = h**6/(R*S)*((R/h)**2*(S/h)+(R/h)**3*(S/h)**3*a*a)
    assert s.expand(weighted - h**3*R-R**2*S**2*a**2) == 0
    diff = s.sqrt(R**2+x*x)-s.sqrt(S**2+x*x)
    assert s.simplify(diff.diff(x, 2).subs(x, 0)-(1/R-1/S)) == 0
    print("3607/3613: weighted count and transverse curvature 1/R-1/S exact")


def gram():
    # Compare direct phased sum with the full Hermitian Gram expansion.
    h = 1/16
    rho = h**1.5
    q = [(i*h, 0, 0) for i in range(6)]+[(h, h, 0)]
    nodes = [(u+rho, v+rho, w+rho) for u, v, w in q]
    c = [complex(j % 3-1, j % 5-2) for j in range(len(q))]
    for k in [Q(1, 16), 1, 4]:
        phase = k/h**3
        m = []
        for y in nodes:
            radii = [sqrt(sum((u-v)**2 for u, v in zip(y, p))) for p in q]
            m.append([rho*exp(-1j*phase*d)/d for d in radii])
        direct = sum(abs(sum(z*b for z, b in zip(row, c)))**2 for row in m)
        terms = [sum(row[j]*row[l].conjugate() for row in m)*b*d.conjugate()
                 for j, b in enumerate(c) for l, d in enumerate(c)]
        assert abs(direct-sum(terms)) < 1e-11
        assert any(x.real < -1e-5 for x in terms)
    print("3609: 7 sources and receivers, 3 frequencies, signed Gram sum matches direct power")


def transfer():
    e, w = s.symbols("e w", positive=True)
    a = s.symbols("a:3", real=True)
    y = s.symbols("y:3", real=True)
    z = [u-e*v for u, v in zip(y, a)]
    r = s.sqrt(sum(q*q for q in z))
    n = [q/r for q in z]
    phase = s.exp(-s.I*w*r)
    assert s.simplify(sum(q*phase.diff(v) for q, v in zip(n, a))-s.I*w*e*phase) == 0
    for j in range(3):
        val = (phase/r).diff(y[j])
        assert s.simplify(val+n[j]*phase*(s.I*w/r+1/r**2)) == 0
    assert s.simplify(sum((q/r).diff(v) for q, v in zip(n, a))+e/r**2) == 0
    assert s.simplify((e*w)**2*(1+(e*w)**(-2))-(1+(e*w)**2)) == 0
    print("3616/3617: both phases, 3 spatial derivatives and div_a(n/r)=-ell/r^2 exact")


if __name__ == "__main__":
    rotations()
    lines()
    gram()
    transfer()
