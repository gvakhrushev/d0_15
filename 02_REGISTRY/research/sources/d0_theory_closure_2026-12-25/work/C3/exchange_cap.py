"""Checks of the end potential, its motion and the two-ended benchmark in C3."""
from math import asinh, pi, sqrt
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
import sympy as sp


def coefficients():
    z, h, h1, h2, f = sp.symbols("z h h1 h2 f", positive=True)
    p = 4*sp.pi*z**2*(1-z)**2
    assert sp.simplify(2*p.diff(z, 2)-sp.Rational(3, 2)*p.diff(z)**2/p+8*sp.pi) == 0
    assert sp.integrate(p, (z, 0, 1)) == 2*sp.pi/15
    assert sp.integrate((1-z)**2*p, (z, 0, 1)) == 4*sp.pi/105
    assert sp.simplify((sp.Rational(8, 3)*8*sp.pi*4*sp.pi/105)-(16*sp.pi)**2/315) == 0
    # Laplacian of sqrt(W) with Delta W = -f.
    d = -8*(-f*sp.diff(sp.sqrt(h), h)+h1**2*sp.diff(sp.sqrt(h), h, 2))/sp.sqrt(h)
    assert sp.simplify(d - 4*f/h - 2*(h1/h)**2) == 0
    assert sp.simplify(d - 4*f/h) != 0
    assert sp.expand(2*((2*h1+h2)**2+h1**2+h2**2)).subs({h1: 1, h2: 2}) == 42
    print("1389/90/91: sharp profile, 2*pi/15, 4*pi/105, 256*pi^2/315")
    print("1397: conformal correction 4*f/W+2*|D log W|^2 exact; 1398: 22,42")


def grid(n):
    h = 1/n
    x = np.arange(1-n, n)*h
    pts = np.stack(np.meshgrid(x, x, x), axis=3).reshape(-1, 3)
    r2 = np.sum(pts**2, axis=1)
    pts = pts[r2 < 1]
    w = .25*(1-r2[r2 < 1])**8*h**3
    # Dirichlet energy in the basis w_i/(r_i*f_h).
    d = np.linalg.norm(pts[:, None, :]-pts[None, :, :], axis=2)
    np.fill_diagonal(d, np.inf)
    a = 1+np.sum(w/d, axis=1)
    m = 2*w*a
    matter = np.diag(a)-w/d
    pairs = w[:, None]*matter
    assert np.max(np.abs(pairs-pairs.T)) < 1.e-14
    eta = np.eye(len(pts))[:, [0, len(pts)//2, len(pts)-1]]
    v = np.linalg.solve(matter, eta)
    v = v/np.sum(v*eta, axis=0)
    assert np.max(np.abs(np.sum(v*eta, axis=0)-1)) < 1.e-13
    assert np.min(v) > 0 and np.max(v) <= 1
    flux = 4*pi*np.einsum("ij,jk->ik", pairs, v)
    cap = np.sum(eta*flux, axis=0)
    energy = np.sum(flux*v, axis=0)
    far = 4*pi*np.sum(w[:, None]*v, axis=0)
    assert np.max(np.abs(cap/energy-1)) < 3.e-12
    assert np.max(np.abs(cap/far-1)) < 3.e-12
    assert np.max(np.abs((1-eta)*flux/cap)) < 3.e-12
    diff = 1-cap/(2*pi*np.sum(eta*m[:, None], axis=0))
    assert np.min(diff) >= -2.e-13 and np.max(diff) < h**3
    wrong = 4*pi*np.einsum("ij,jk->ik", pairs, eta)
    assert np.max(np.abs((1-eta)*wrong/cap)) > 1.e-6
    print(f"n={n:2d} ends={len(pts):4d} capacity-vs-mass/h^3={np.max(diff)/h**3:.7f}"
          f"  failed fixed-zero flux={np.max(np.abs((1-eta)*wrong/cap)):.7f}")


def bridge(delta, order):
    # r0=3/2+delta, w^2=1-r0/r.  Transform the long cylindrical part.
    r0 = 1.5+delta
    beta = (0.5-delta)/r0
    c = -r0**2*sqrt(beta)
    gap = 4*delta/r0
    end = asinh(1/sqrt(gap))

    def geom(t):
        w = sqrt(gap)*np.sinh(t)
        y = (1-w)*(1+w)
        p = np.sqrt(gap+beta*w**2*(6-4*w*w+w**4))
        dw = sqrt(gap)*np.cosh(t)
        rel = delta/(delta+1.5*w*w)
        return w, y, p, dw/p, rel*y

    # Shot for N, P*dN/dw, integral of d ell/r^2, and scaled reduction of order.
    def rhs(t, sol):
        w, y, p, a, b = geom(t)
        return a*np.array([sol[1], 24*beta*y*y*sol[0], 1., b*b])

    def log_spin(t, sol):
        w, y, p, a, b = geom(t)
        return [2*beta*(1+y+y*y)*a/(1+p)]

    opts = dict(method="DOP853", rtol=1.e-13, atol=1.e-15, dense_output=True, max_step=.04)
    left = solve_ivp(rhs, [-end, end], [0., 1., 0., 0.], **opts)
    right = solve_ivp(log_spin, [end, -end], [0.], **opts)
    assert left.success and right.success
    nmax, _, u, z = left.sol(end)
    cap = 2*pi*r0/u
    t, weights = roots_legendre(order)
    t *= end
    w, y, p, a, b = geom(t)
    r = r0/y
    pr = w*p
    dl = weights*end*a*2*r**2/r0
    volume = 4*pi*dl*r*r
    n, pn, v0, field = left.sol(t)
    n, pn = n/nmax, pn/nmax
    dn = pn*r0/(2*r*r)
    v = 1-v0/u
    dv = cap/(4*pi*r*r)
    k = c/r**3
    spin = .25*(1+w)**2*np.exp(right.sol(t)[0])
    ds = spin/r*(1-pr)
    sqr = 6*k*k
    # Full integration on both sides. No replacement by the cap formula.
    gb = np.sum(volume*dv*(6*pr**2/r**2+sqr))
    cube = np.sum(volume*dv**3)
    lapse = np.sum(volume*v*(dn*dn+sqr*n*n))
    energy = np.sum(volume*v*(1.5*ds**2+sqr*spin**2/4))
    leak = np.sum(volume*v*n*sqr)
    assert abs(gb/(8*pi)-1) < 4.e-10
    assert 0 < cube <= 2*pi/15+1.e-10
    assert np.sum(volume*n*n*dv**3) <= 4*pi/105+1.e-10
    assert abs(2*lapse/cap-1) < 4.e-10
    assert abs(2*energy/cap-1) < 4.e-10
    assert abs((cap-leak)-2*pi*r0/nmax) < 4.e-10
    assert np.max(np.abs((4*pi*r**2*dv**2-4*pi*v**2*(1-v)**2).clip(min=0))) < 4.e-10
    if delta == .5:
        assert abs(cube-2*pi/15) < 4.e-10
    # Differentiate 2*pi*r0/u by varying the minimal areal radius.
    integral = np.sum(weights*end*a*y*(1+y+y*y)/p**2)
    n0 = left.sol(0.)[0]/nmax
    rate = (cap/r0)*(1+integral/(u*r0))*n0*c/r0**2
    var = np.sum(volume*4*n*k*dv**2)
    assert abs(rate-var) < 4.e-10 and abs(var) < 16*pi/sqrt(315)
    # The increasing l=1 harmonic function, before angular projection.
    coord = (delta+1.5*w*w)/y*field/z
    deriv = pr*field/z+delta*b*r0/(2*z*r*r)
    grad2 = deriv*deriv+2*(coord/r)**2
    f = np.sum(volume*n*sqr)
    test2 = np.sum(volume*n*grad2*dv**2*f/(cap+f*v))/cap
    major = f*np.sum(volume*grad2*dv**2)/cap**2
    assert -1.e-13 <= test2 <= major+1.e-11 and major < 20
    assert np.max(np.abs(grad2[0:1])) < 5.e-8
    assert np.max(grad2) <= 3.1
    return np.array([cap, rate, cube, f/cap, sqrt(test2), sqrt(major)])


if __name__ == "__main__":
    coefficients()
    for size in (3, 4, 5, 6):
        grid(size)
    print("Schwarzschild m=1; delta=r_min-1.5, cap, cap_dot, |Dv|^3, F/cap, J, majorant")
    for delta0 in (.5, .25, .01, 1.e-4, 1.e-8, 1.e-12):
        coarse = bridge(delta0, 256)
        fine = bridge(delta0, 512)
        assert np.max(np.abs(coarse-fine)) < 2.e-9
        print(f"{delta0:7g}", *(f"{x:.8f}" for x in fine))
    print("1396: both weighted energies = cap/2; 1391: two derivatives agree within 4e-10")
    print("global 256/512 quadrature agreement <2e-9; finite tests only")
