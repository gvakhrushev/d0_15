"""Independent checks for (1217), (1223), (1227), (1233), (1244).

No use of a numerical evolution of the lattice. The spherical check solves
a Dirichlet problem at a finite sphere, with a nonzero second form.
"""

from math import exp, pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import eval_legendre, roots_legendre
import sympy as sp


def exact():
    # r=1, F=1+c/r+e*r**2 P2 + 2e*r**3 P3. The exact Dirichlet
    # numerator is obtained by replacing c/r with c in F.
    x, r, c, e = sp.symbols("x r c e", real=True)
    f = 1+c/r+e*(r**2*sp.legendre(2, x)+2*r**3*sp.legendre(3, x))
    v = (f+c-c/r)/f
    mean = lambda p: sp.integrate(sp.expand(p), (x, -1, 1))/2
    k = sp.factor(mean((f**2*sp.diff(v, r)).subs(r, 1).cancel()))
    assert k == c*(1+c)  # k_lambda/(4*pi)
    mass = -sp.factor(mean(sp.diff(f**4, r).subs(r, 1)))/2
    # H itself; H/2-k is the signed difference divided by 4*pi.
    t = sp.symbols("t")
    diff = (mass/2-k).subs({c: t, e: t})
    assert sp.expand(diff).coeff(t, 1) == 0
    assert sp.expand(diff).coeff(t, 2) < 0
    print("1223: k/(4*pi) = c(1+c), H/2-k/(4*pi) at e=c=t, t^2 coeff =",
          sp.expand(diff).coeff(t, 2), "(cannot omit the remainder)")
    d = sp.symbols("d", positive=True)
    flux = k/(1+c)
    assert sp.simplify(1-flux/(d+c)-1/(1+c/d)) == 0
    print("1233: constant mode exact for n=1/(1+c/r); wrong sign fails")
    assert sp.simplify(1+flux/(d+c)-1/(1+c/d)) != 0


def radial_capacity(r0, lam, r):
    # R=6*C^2/r^6, d(ln z)=dl/r, p=dr/dl=w*P. Solve for v and
    # flux r^2 dv/dl directly, integrating the energy as a third variable.
    beta = 2/r0-1
    stop = sqrt(1-r0/r)

    def rhs(w, v):
        y = 1-w*w
        p = sqrt(1-beta*y*(1+y+y*y))
        a = 2/(r0*p)
        b = lam*12*beta*r0*y*y/p
        return [a*v[1], b*v[0], a*v[1]**2+b*v[0]**2]

    s = solve_ivp(rhs, (-1., stop), [0., 1., 0.], method="DOP853",
                  rtol=1.e-12, atol=2.e-14, max_step=.04)
    assert s.success
    v, flow, energy = s.y[:, -1]
    assert abs(flow/v-energy/v**2) < 5.e-11
    if lam == 1/8:
        p = sqrt(1-2/r+beta*(r0/r)**4)
        assert abs(flow/v-r*(1-p)/2) < 5.e-11
    return flow/v


def pair(h, degree):
    # The true interior is conformal with F=1+c/r.
    # For p use a harmonic mode on a DIFFERENT smooth filled ball.
    c = h*h
    def log_derivative(r):
        if r <= .25:
            return 0.
        if r >= .50:
            return -c/r**2/(1+c/r)
        x = 4*r-1
        a, b = exp(-1/x), exp(-1/(1-x))
        w = a/(a+b)
        dw = 4*w*(1-w)*(x**-2+(1-x)**-2)
        return c*(dw*(1/r-2)-w/r**2)/(1+c*(2+w*(1/r-2)))

    def rhs(r, v):
        return [v[1], degree*(degree+1)/r**2*v[0]-2*(1/r+log_derivative(r))*v[1]]

    sol = solve_ivp(rhs, (.25, 1.), [1., 4.*degree], method="DOP853",
                    rtol=3.e-13, atol=2.e-15, max_step=.005)
    assert sol.success
    p, dp = sol.y[:, -1]
    x, weight = roots_legendre(32)
    harmonic = eval_legendre(degree, x)
    n = .5+h*harmonic
    dr_n = h*degree*harmonic+n*c/(1+c)
    first = 2*pi*(1+c)**2*np.dot(weight, harmonic*dr_n)
    second = 2*pi*(1+c)**2*np.dot(weight, n*harmonic*dp/p)
    return first, first-second


if __name__ == "__main__":
    exact()
    print("finite sphere r=200 M=1, k_phi/(4*pi), k_N/(4*pi), ratio")
    for r0 in (2., 1.90, 1.66, 1.502):
        low, high = [radial_capacity(r0, a, 200.) for a in (1/8, 1.)]
        assert low-1.e-10 <= high <= 8*low
        print(f"{r0:.3f} {low:.9f} {high:.9f} {high/low:.7f}")
    print("1227: h, degree, first/h, paired/h^3")
    for degree in (1, 3, 7):
        for n in (8, 16, 32, 64):
            h = 1/n
            first, both = pair(h, degree)
            assert abs(first/h) > 4 and abs(both) < 25*h**3
            print(f"1/{n} {degree} {first/h:.6f} {both/h**3:.6f}")
    print("No lattice time evolution assumed in these checks.")
