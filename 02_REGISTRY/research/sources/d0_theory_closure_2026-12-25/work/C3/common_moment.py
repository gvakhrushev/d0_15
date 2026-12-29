"""Independent checks for the first spatial moment of the energy, C3."""

import sympy as sp
import numpy as np


def static_lapse():
    R, d = sp.symbols("R d", positive=True)
    f = 1+1/(2*R)
    lapse = (2*R-1)/(2*R+1)
    s = R-sp.Rational(1, 2)
    # Orthogonal radial chart dl^2+B(l)^2 dOmega^2.
    def dl(v):
        return sp.factor(v.diff(R)/f**2)
    B = R*f**2
    assert sp.factor(B-2-s**2/R) == 0
    assert dl(B).subs(R, sp.Rational(1, 2)) == 0
    rr = -2*dl(dl(B))/B
    tt = (1-dl(B)**2-B*dl(dl(B)))/B**2
    assert sp.factor(rr+2*tt) == 0
    assert sp.factor(dl(dl(lapse))-lapse*rr) == 0
    assert sp.factor(dl(lapse)*dl(B)/B-lapse*tt) == 0
    v = sp.Rational(1, 2)+d
    assert sp.factor(lapse.subs(R, v)-d/(1+d)) == 0
    assert sp.factor(dl(lapse).subs(R, v)-1/(f.subs(R, v)**2*(1+d)**2)) == 0
    print("Static lapse: both Hessian eigenvalues, trace, surface gravity and area radius agree.")


def affine_flux():
    # Linearized conformal perturbation k_ij=delta_ij (c/r + D*n_1/r^2).
    # Keep both normal derivatives and the undifferentiated metric term.
    a, z, c, D = sp.symbols("a z c D")
    f = c/a+D*z/a**2
    weight, dweight = sp.symbols("L grad")
    def flux(test, dn_test):
        integrand = (-2*test*f.diff(a)+2*f*dn_test)
        return sp.simplify(a**2*sp.integrate(integrand, (z, -1, 1))/8)
    assert flux(1, 0) == c/2
    assert flux(a*z, z) == D/2
    assert flux(a*z, 0) == D/3
    assert flux(weight+dweight*a*z, dweight*z) == (c*weight+D*dweight)/2
    # LL 00 block at a Minkowski frame: differentiate without an inverse.
    a0, b0, c0, d0, e0, f0, t = sp.symbols("a0 b0 c0 d0 e0 f0 t")
    k = sp.Matrix([[a0, b0, c0], [b0, d0, e0], [c0, e0, f0]])
    H = -(sp.eye(3)+t*k).adjugate()
    assert H.diff(t).subs(t, 0) == k-k.trace()*sp.eye(3)
    print("Affine charge: E=c/2, C=D/2. Omitting the derivative of the weight gives D/3.")


def sphere_flow():
    # C^2 profile for integration. The proof allows smooth versions as well.
    u = sp.symbols("u", positive=True)
    y = (u-1)/3
    ramp = 10*y**3-15*y**4+6*y**5
    fmid = (1-ramp*(1-1/u)).expand()
    G = sp.integrate(fmid, u)
    G = G-G.subs(u, 1)+1
    assert sp.simplify(G.diff(u)-fmid) == 0
    g4 = float(G.subs(u, 4))
    gmid = sp.lambdify(u, G, "numpy")
    fm = sp.lambdify(u, fmid, "numpy")
    # rho=2*sin(theta/2). Integrals use dOmega = pi*d(rho^2)
    # after eliminating phi. beta=8*(rho^2/2-1)_+^3 has average one.
    assert sp.integrate(8*(u/2-1)**3, (u, 2, 4)) == 4
    def test(a, factor):
        l = 8*a
        d = factor*a*(1+abs(np.log(a)))
        r = np.unique(np.r_[np.geomspace(l/10, 1., 1800), np.linspace(1., 1.99999, 500)])
        t = (r/l)**2
        m = np.clip(t, 1, 4)
        f = np.where(t <= 1, 1., np.where(t >= 4, 1/t, fm(m)))
        integral = np.where(t <= 1, t, np.where(t >= 4, g4+np.log(t/4), gmid(m)))
        mean = l*l*(g4+np.log(1/l**2))/4
        beta = np.maximum(0., r*r/2-1)
        U = f-8*mean*beta**3
        V = (l*l*integral-4*mean*beta**4)/(2*r*np.sqrt(1-r*r/4))
        # Compare tangential cost with available margin, avoiding
        # cancellation from subtracting two numbers close to 1.
        worst = -np.inf
        for j in range(1, 181):
            x = j/180.
            s = d*(1+x)/8
            chi = x**3*(10-15*x+6*x*x)
            dc = 8*30*x*x*(1-x)**2/d
            add = s**2/(.5+s)
            spatial = 2+add
            ell = (1+1/(1+2*s))**2
            B = 1-chi*chi*U
            W = 2*chi*dc*V
            gap = (add*(4+add)+4*chi*chi*U)*(spatial**2+4*B)/spatial**4
            if np.min(gap) <= 0:
                return np.inf
            worst = max(worst, np.max((4*W/(spatial*ell))**2/gap))
        assert np.all(B[r < l] == 0.)
        return worst
    for a in (1.e-6, 1.e-8, 1.e-10):
        good = test(a, 256)
        bad = test(a, 1)
        assert 0 < good < 1 < bad
        print("Area form: a=%.0e, max sampled tangential cost/margin=%.6f. Thin transition fails." % (a, good))


def oscillation():
    # Critical algebraic example for (77), not vacuum data.
    n, t = sp.symbols("n t", positive=True)
    h, b, m = n**-5, n**-6, n**-15
    om = 2*sp.pi*n**3
    P = m*sp.sin(om*t)
    Q = m*(1-sp.cos(om*t))/om
    assert sp.simplify(Q.diff(t)-P) == 0
    assert sp.simplify(m/om/b**3) == 1/(2*sp.pi)
    assert sp.simplify(m*om/b**2) == 2*sp.pi
    assert sp.simplify(b**5/h**6) == 1
    assert sp.limit((b/h)**3*(1+6*sp.log(n)), n, sp.oo) == 0
    z = sp.symbols("z", real=True)
    energy = m+b**3+m*z*z
    assert sp.expand(energy**2-m**2*z**2-(m+b**3)**2-m*z**2*(m+2*b**3+m*z**2)) == 0
    # At om*t=pi, the ratio Q/(b*L*energy) diverges.
    assert sp.limit(2*m/(om*b*(1+6*sp.log(n))*(m+b**3)), n, sp.oo) == sp.oo
    print("Oscillating momentum control: (77) alone permits stress >=1/6. It violates (145).")


if __name__ == "__main__":
    static_lapse()
    affine_flux()
    sphere_flow()
    oscillation()
