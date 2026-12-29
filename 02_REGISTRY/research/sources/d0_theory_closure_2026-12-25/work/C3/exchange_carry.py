"""Variation of a Witten spinor, (988), (995) and a two-ended radial test.

The radial test uses complete individual Schwarzschild bridges, M=1.
It does not approximate evolution of a many-body solution.
"""

from itertools import product
from math import sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
import sympy as sp


def check_variation():
    c = [sp.I*matrix for matrix in (
        sp.Matrix([[0, 1], [1, 0]]), sp.Matrix([[0, -sp.I], [sp.I, 0]]),
        sp.diag(1, -1))]
    for i, j in product(range(3), repeat=2):
        assert c[i]*c[j]+c[j]*c[i] == -2*int(i == j)*sp.eye(2)
    # Derivative index first. Each symmetric pair is tested independently.
    for m, u, v in product(range(3), repeat=3):
        if u > v:
            continue

        def db(l, j, k):
            return int(l == m and (min(j, k), max(j, k)) == (u, v))

        raw, short = sp.zeros(2), sp.zeros(2)
        for i, j, k in product(range(3), repeat=3):
            raw += c[i]*c[j]*c[k]*(db(j, i, k)-db(k, i, j))/4
        for i, j in product(range(3), repeat=2):
            short += c[i]*(db(i, j, j)-db(j, i, j))/2
        assert raw == short
    print("995: exact Clifford contraction, all 18 jets of a symmetric B")
    s, d, ds2, k = sp.symbols("S d ds2 K")
    laplace_s = 2*d+k**2*s/2
    assert sp.expand(2*s*laplace_s+2*ds2-k**2*s**2) == 4*s*d+2*ds2
    assert 4*(8**2+4+16) == 336 and sp.Rational(9, 4)*336 == 756
    print("994: (Delta-K^2)S^2 = 4*S*|Dchi|^2 + 2*|DS|^2; 988,998: 336,756")


def bridge(r0):
    beta = 2/r0-1
    c = -sqrt(beta)*r0**2

    def p(w):
        y = 1-w*w
        return np.sqrt(1-beta*y*(1+y+y*y))

    def integrate(rhs, domain, init):
        sol = solve_ivp(rhs, domain, init, method="DOP853", rtol=2.e-13, atol=1.e-15,
                        max_step=1/64, dense_output=True)
        assert sol.success
        return sol.sol

    # Left shot for N and P*N', normalized by the right value.
    def lapse(w, vec):
        return np.array([vec[1], 24*beta*(1-w*w)**2*vec[0]])/p(w)

    shot = integrate(lapse, (-1., 1.), [0., 1.])
    scale = shot(1.)[0]

    def geom(w, vec):
        y = 1-w*w
        pw = p(w)
        return [2*beta*(1+y+y*y)/(pw*(1+pw)),
                -6*c/r0**3*y*y*shot(w)[0]/scale/pw]

    shape = integrate(geom, (1., -1.), [0., 0.])

    def values(w):
        y = 1-w*w
        r = r0/y
        correction, shift = shape(w)
        s = ((1+w)/2)**2*np.exp(correction)
        n, flux = shot(w)/scale
        k = c/r**3
        return s, shift-n*k, n, flux, k, r

    def energy(order):
        w, weight = roots_legendre(order)
        s, lograte, n, flux, k, r = values(w)
        measure = weight*2*r**4/(r0*p(w))  # r^2 dl
        ds = s*(1-w*p(w))/r
        dn = flux*r0/(2*r*r)
        spin = measure@(1.5*(ds**2+(k*s)**2))
        speed = measure@(s*lograte)**2
        qn = measure@(dn**2+6*(n*k)**2)
        assert np.all(s**4 <= n+1.e-12)
        assert abs(spin-1) < 2.e-11
        assert abs(qn-shot(1.)[1]*r0/(2*scale)) < 2.e-11
        assert 0 < speed <= 16 and 0 < qn <= 4
        return speed, qn

    coarse, fine = energy(128), energy(256)
    assert max(abs(a-b) for a, b in zip(coarse, fine)) < 1.e-10

    # Differentiate the *geometric* rate; compare with the two source terms.
    w = np.linspace(-.95, .95, 201)
    step = .0001
    rate = lambda z: values(z)[1]
    slope = (rate(w-2*step)-8*rate(w-step)+8*rate(w+step)-rate(w+2*step))/(12*step)
    s, lograte, n, flux, k, r = values(w)
    lhs = s*slope*p(w)*r0/(2*r*r)
    principal = -3*n*k*s*(1-w*p(w))/r
    lower = -k*s*flux*r0/(2*r*r)
    error = np.max(abs(lhs-principal-lower))
    missing = np.max(abs(lhs-principal))
    assert error < 2.e-9 and missing > 1.e-5
    print(f"r0={r0:.3f} spin=1 dot_energy={fine[0]:.9f} Q={fine[1]:.9f}"
          f" defect<2e-9 omitted_term={missing:.7f}")


if __name__ == "__main__":
    check_variation()
    print("two ends, Schwarzschild M=1, energies divided by 4*pi")
    for radius in (1.95, 1.80, 1.625, 1.51):
        bridge(radius)
    print("128/256 nodes agree within 1e-10; s^4<=N at all nodes")
