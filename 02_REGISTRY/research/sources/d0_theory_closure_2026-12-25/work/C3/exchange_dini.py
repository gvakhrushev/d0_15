"""Checks of (1309), (1314) and a scale threshold. No lattice evolution."""

from math import pi, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
import sympy as sp


def charge(c):
    # g=f^4 I, f=1+c theta/r. On 3<r<4 the scalar curvature
    # has both signs. For U=u(r) cos(angle) solve (r^2 f^2 u')'=2 f^2 u.
    def cut(r):
        x = r - 3
        return (1-x**3*(10-15*x+6*x*x), -30*x*x*(1-x)**2,
                -60*x*(1-x)*(1-2*x))

    def rhs(r, y):
        f = 1+c*cut(r)[0]/r
        return y[1]/(r*f)**2, 2*f*f*y[0]

    # Free of growing modes on the inner end, u=A r^2/(r+c).
    sol = solve_ivp(rhs, [3., 4.], [9/(3+c), 3*(3+2*c)], method="DOP853",
                    rtol=1e-13, atol=1e-14, dense_output=True, max_step=0.025)
    assert sol.success
    # Match u=r+b/r^2, keeping the actual derivative at 4.
    u4, v4 = sol.y[:, -1]
    slope = (v4/16+u4/2)/3
    amp = 1/slope
    b = 16*(amp*u4-4)
    assert abs(1-2*b/64-amp*v4/16) < 1e-12
    z, w = roots_legendre(72)
    z2 = z[None, :]**2

    def gaussian(lo, hi, size=100):
        t, a = roots_legendre(size)
        return lo+(t+1)*(hi-lo)/2, a*(hi-lo)/2

    def part(r, weight, u, du, theta, dt, ddt):
        f = 1+c*theta/r
        radial = 2*c*(dt-theta/r)/(r*f)
        transverse = u/r
        assert np.all(du > 0) and np.all(transverse > 0)
        grad = np.sqrt(du[:, None]**2*z2+transverse[:, None]**2*(1-z2))
        diff = (du-transverse)/r
        # Covariant Hessian in a Euclidean polar orthonormal frame.
        tan = diff+radial*du
        mix = diff-radial*transverse
        hess2 = 6*tan[:, None]**2*z2+2*mix[:, None]**2*(1-z2)
        rv = -8*c*ddt/(r*f)  # scalar term after cancelling powers of f
        m = (2*pi*weight*r*r)[:, None]*w[None, :]
        return np.array([np.sum(m*hess2/grad),
                         np.sum(m*grad*np.maximum(rv, 0)[:, None]),
                         np.sum(m*grad*np.maximum(-rv, 0)[:, None])])

    acc = np.zeros(3)
    for lo, hi in ((0, c), (c, 3.)):
        r, a = gaussian(lo, hi, 230)
        acc += part(r, a, amp*r*r/(r+c), amp*r*(r+2*c)/(r+c)**2, 1., 0., 0.)
    for lo, hi in ((3., 3.5), (3.5, 4.)):
        r, a = gaussian(lo, hi)
        theta, dt, ddt = cut(r)
        u, v = amp*sol.sol(r)
        acc += part(r, a, u, v/(r+c*theta)**2, theta, dt, ddt)
    t, a = gaussian(0., 0.25)
    r = 1/t
    acc += part(r, a/t**2, r+b*t*t, 1-2*b*t**3, 0., 0., 0.)
    hess, plus, minus = acc/(4*pi*c)
    assert min(hess, plus, minus) > 0
    assert abs(hess+plus-minus) < 2e-9
    # Capacity of the unmodified inner region to r=1 divided by 4 pi c.
    print(f"1309 c={c:.6f}  Hess={hess:.7f} R+={plus:.7f} R-={minus:.7f}"
          f"  k/(4pi*c)={1+c:.6f}  |sum|<2e-9")


def spike():
    # Positive radial source f=A (1-s^2)^4, s=r/d. Newton potential
    # P(r)=(int_0^r rho^2 f drho)/r + int_r^d rho f drho, -Delta P=f.
    s, t = sp.symbols("s t", positive=True)
    f = (1-t*t)**4
    mass = sp.integrate(t**2*f, (t, 0, s))
    pot = sp.cancel(mass/s+sp.integrate(t*f, (t, s, 1)))
    g = -pot.diff(s)
    assert sp.expand(g.diff(s)+2*g/s-f.subs(t, s)) == 0
    m = mass.subs(s, 1)
    assert g.subs(s, 1) == pot.subs(s, 1) == m
    hess = sp.integrate(sp.expand(s*s*g.diff(s)**2+2*g*g), (s, 0, 1))
    full = sp.integrate(t**2*f*f, (t, 0, 1))
    assert hess+2*m*m == full
    print(f"1314 exact radial Hessian integral incl. tail /(4pi*A^2*d^3) = {full}")
    norm = sqrt(4*pi*float(full))
    for j in (5, 10, 15):
        h = 2.**(-j)
        d = h**3
        a = h**-4
        scale = norm*a*d**1.5
        series = sum(2.**(i/2)*scale for i in range(j+1))
        assert series < norm/(1-sqrt(0.5))
        height = float(pot.subs(s, 0))*a*d*d
        grad = float(g.subs(s, sp.Rational(1, 2)))*a*d
        print(f"1314 h=2^-{j}  sum<={series:.6f}  height={height:.4e}"
              f"  |grad(d/2)|={grad:.6f}")


def dipole():
    # On 2^-j < r < 2^(1-j) take source (1+cos(angle))/(j*2^-j).
    # Normalize L^p by 4 pi. The potential is affine in the inner void.
    t = sp.symbols("t")
    avg = lambda g: sp.integrate(g, (t, -1, 1))/2
    slope = avg(t*(1+t))
    assert slope == sp.Rational(1, 3)
    moments = [float(avg((1+t)**p)*sp.Rational(7, 3)) for p in [2, 3]]
    for count in (8, 64, 512):
        cubic, tail, largest, total, grad = 0., 0., 0., 0., 0.
        for j in range(count, 0, -1):
            cubic += moments[1]/j**3
            tail = (tail+moments[0]/j**2)*0.5
            largest = max(largest, sqrt(tail))
            total += sqrt(tail)
            grad += float(slope)/j
        assert largest < 2 and cubic < 6
        print(f"1314 layers={count}  L3^3={cubic:.6f}  max={largest:.6f}"
              f"  sum={total:.6f}  grad={grad:.6f}")


if __name__ == "__main__":
    for c in (0.25, 0.0625, 0.015625, 0.00390625):
        charge(c)
    spike()
    dipole()
