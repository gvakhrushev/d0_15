"""Test rank relative to spread, local collapse, and geometric distortion."""

import numpy as np
import sympy as sp
from scipy.special import i1e


def quotient():
    x, y, z, k = sp.symbols("x y z k", positive=True)
    point = {x: 0, y: 0, z: 0}
    axes = (x, z, y)
    u = sp.Matrix([sp.exp(k*x)*sp.cos(k*z)/k,
                   sp.exp(k*x)*sp.sin(k*z)/k, y])
    assert u.jacobian(axes).subs(point) == sp.eye(3)
    assert all(sp.simplify(sum(f.diff(v, 2) for v in axes)) == 0 for f in u)
    print("1108: flat quotient, differential=I at center, all three harmonic exactly")
    # Direct 3D cubature in ball vs analytic disk integral of exp(2*k*x).
    z0, weights = np.polynomial.legendre.leggauss(68)
    radius0, rw = np.polynomial.legendre.leggauss(80)
    angle = np.arange(256)*(2*np.pi/256)
    previous = 1.
    for ell in (1., .5, .25, .125, .0625):
        freq = 2*np.pi/ell
        a = .5*ell*z0
        radius = np.sqrt(1.-a*a)
        vol = np.pi*ell*(1-ell*ell/12)
        assert abs(.5*ell*np.sum(weights*np.pi*radius**2)/vol-1) < 1.e-14
        disk = np.pi*radius*i1e(2*freq*radius)*np.exp(2*freq*radius)/freq
        factor = .5*ell*weights*(np.sin(freq*a)/freq)**2
        sd2 = np.sum(disk*factor)/vol
        rho = radius[:, None]*(1+radius0)*.5
        direct = np.mean(np.exp(2*freq*rho[:, :, None]*np.cos(angle)), axis=2)
        check = np.sum(factor*radius*np.pi*np.sum(rw*rho*direct, axis=1))/vol
        assert abs(check/sd2-1) < 2.e-12
        bound = 1/np.sqrt(sd2)
        assert bound < previous and bound**3 < vol
        print(f"ell={ell:.4f} vol={vol:.6g} spread ratio upper bound={bound:.5g}")
        previous = bound


def inner_end():
    # Schwarzschild single end centered at the origin: U=x/f.
    r, a = sp.symbols("r a", positive=True)
    f = 1+a/r
    tangential = (r/f)/r/f**2
    radial = sp.diff(r/f, r)/f**2
    assert sp.cancel(tangential*f**3-1) == 0
    assert sp.cancel(radial*f**3-1-a/(r+a)) == 0
    print("1112: single puncture singular values times f^3 = 1, 1, 1+a/(r+a) exactly")


def distortion():
    # Test (1119) on a smooth family of determinant-one metrics with drift
    # in non-commuting directions. This is a transport test only.
    from scipy.integrate import solve_ivp
    b = np.array([[1., 0., 1.], [0., -2., 0.], [1., 0., 1.]])
    c = np.array([[0., 2., 0.], [2., .4, -.2], [0., -.2, -.4]])
    e = np.array([1., .5, -.7])
    def field(s):
        return .7*b*np.cos(4*s)+.5*c*np.sin(4*s)
    def step(s, v):
        mat = v[:9].reshape(3, 3)
        rate = field(s)
        grad = np.linalg.norm(np.linalg.solve(mat.T, e))
        return np.r_[np.einsum("ij,jk->ik", rate, mat).ravel(),
                     np.linalg.norm(rate), grad*np.exp(v[9]), grad**2]

    out = solve_ivp(step, (0., 1.), np.r_[np.eye(3).ravel(), 0., 0., 0.],
                    method="DOP853", rtol=2.e-12, atol=1.e-14)
    assert out.success
    vec = out.y[:, -1]
    length = vec[9]
    left = np.linalg.norm(e)*np.exp(-length)
    middle = vec[10]*np.exp(-length)
    upper = np.sqrt(vec[11])
    assert abs(np.linalg.det(vec[:9].reshape(3, 3))-1) < 2.e-10
    assert left < middle < upper
    print(f"1119: determinant-one transport, damped derivative={left:.6f}"
          f" integral bound={middle:.6f} Cauchy bound={upper:.6f}")


if __name__ == "__main__":
    quotient()
    inner_end()
    distortion()
    print("The flat quotient and the transport curve are not B19 evolutions.")
