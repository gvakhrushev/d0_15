"""Schwarzschild master equation: identities and all-neighbour quadrupole test."""

from math import pi

import numpy as np
import sympy as s
from scipy.integrate import quad

from common_sum import sample
from exchange_cell import reference


def exact():
    w, l = s.symbols("w l", positive=True)
    q = (1-w**2)/2
    mu = (l-1)*(l+2)
    big = mu+6*q
    W = w**2*(mu**2*(mu+2+6*q)+36*q**2*(mu+2*q))/big**2  # R^2 W
    A = l*w**2+(2*l+1)*w*q/(1+w)  # logarithmic derivative from (204)
    Z = 2*(1+2*(w**2-A)/big)/(mu+2)
    Z1 = s.factor((A+w*w)*Z+w*q*Z.diff(w))
    L = s.factor(-A*Z1-w*q*Z1.diff(w)+W*Z)
    assert s.cancel(L+w*q*(2*l+3*w+1)/big) == 0
    print("all l: R*L(B_l)/a_l = -w*q*(2*l+3*w+1)/Lambda")

    # Independent direct differentiations, mass unit set to 1.
    r = 1/q
    def dx(y):
        return w*q*q*y.diff(w)
    for k in (2, 3, 5):
        a = 4*r**k*((1+w)/2)**(2*k+1)
        B = 2*r/(k*(k+1))*(a+2*(w*w*a-r*dx(a))/big.subs(l, k))
        raw = s.factor(-dx(dx(B))+q**2*W.subs(l, k)*B)
        assert s.cancel(raw-L.subs(l, k)*a/r) == 0
        assert raw.subs(w, s.Rational(1, 2)) < 0
        wrong = s.factor(-dx(dx(B))+q**2*W.subs(l, k)*B/w**2)
        assert wrong.subs(w, s.Rational(1, 2)) != raw.subs(w, s.Rational(1, 2))
        if k == 2:
            g = raw
    assert s.limit(g, w, 1) == -8 and s.limit(g/w, w, 0) == -s.Rational(5, 56)
    print("direct l=2,3,5: verified, missing factor f rejected; l=2 limits -5/56 and -8")
    # Integrand for A2 after multiplying by dx/dw. Smooth at both ends.
    integrand = s.cancel((dx(g)**2+q*q*W.subs(l, 2)*g**2)/(w*q**2))
    assert s.limit(integrand, w, 0) == 0
    assert s.limit(integrand, w, 1) == 6*64
    primitive = s.integrate(integrand, w, risch=True)
    assert primitive.is_rational_function(w)
    assert s.cancel(primitive.diff(w)-integrand) == 0
    J = s.factor(primitive.subs(w, 1)-primitive.subs(w, 0))
    assert J == s.Rational(15674033, 512512)
    print("rational primitive differentiated back, exact integral:", J)
    return s.lambdify(w, integrand, "math")


def quadrupole(n):
    k, nodes, alpha = sample(n)
    pos = np.all(k == [n//4, 0, 0], axis=1)
    p = nodes[pos][0]
    y = nodes[~pos]-p
    r2 = (y*y).sum(axis=1)
    v = alpha[~pos]/(2*np.sqrt(r2))
    A = 1+v.sum()
    g = np.einsum("i,ij->j", v/r2, y)/A**3
    H = (3*np.einsum("i,ij,ik->jk", v/r2**2, y, y)-np.eye(3)*(v/r2).sum())/A**5
    K = H-3*np.outer(g, g)+np.eye(3)*(g*g).sum()
    assert abs(K.trace()) < 1.e-11
    # Compare with the trace-free smooth tidal field. No grid derivatives.
    f, df, sigma, _, _ = reference(p)
    tang = df[0]/p[0]
    radial = -2*pi*sigma-2*tang
    E = np.diag([radial, tang, tang])/f**5-3*np.outer(df, df)/f**6
    E -= np.eye(3)*E.trace()/3
    # Test (197) independently at opposite points of two small spheres.
    b = -g
    def regular(z):
        d = 1-2*(b*z).sum()+(b*b).sum()*(z*z).sum()
        F = (z-b*(z*z).sum())/d
        disp = y-F/A**2
        val = 1+(alpha[~pos]/(2*np.sqrt((disp*disp).sum(axis=1)))).sum()
        return val/(A*np.sqrt(d))-1
    axis = np.array([2., -1., 2.])/3
    def curvature(delta):
        return (regular(axis*delta)+regular(-axis*delta))/delta**2
    eps = .06/n
    extrap = (4*curvature(eps/2)-curvature(eps))/3
    assert abs(extrap-(np.outer(axis, axis)*K).sum()) < 2.e-5
    assert np.linalg.norm(K-E) < np.linalg.norm(H-E)
    norm2 = 2*pi*(K*K).sum()/15
    return A*alpha[pos].item(), norm2, np.linalg.norm(K-E), sigma*f*(2*pi*(E*E).sum()/15)


def measure():
    integrand = exact()
    j_inf, err = quad(integrand, 0, 1, epsabs=1.e-11, epsrel=1.e-12)
    assert err < 1.e-9 and abs(j_inf-15674033/512512) < 1.e-10
    print(f"integral for A2/(12 h^4 m sum c_2k^2) at b/m=infinity: {j_inf:.8f}")
    print("static subtraction, selected site (1/4,0,0), b=h/12, all neighbours")
    print("n m/h^3 sum_c2^2 Hess_error A2_l2/h^7")
    rows = []
    for n in (8, 12, 16, 24, 32, 48, 64):
        h = 1/n
        m, norm2, error, smooth = quadrupole(n)
        w = np.sqrt(1-24*m/h)
        integral, err = quad(integrand, 0, w, epsabs=1.e-11, epsrel=1.e-12)
        assert 0 < integral < j_inf and err < 1.e-9
        row = m/h**3, norm2, error, 12*m*norm2*integral/h**3
        rows.append(row)
        print(n, *(f"{a:.6e}" for a in row))
    limit = 12*smooth*j_inf
    print(f"continuum coefficient of h^7 at this site: {limit:.8f}")
    assert rows[-1][2] < rows[0][2]/10
    assert rows[-1][3] > 0
    assert abs(rows[-1][3]/rows[-2][3]-1) < .05
    assert abs(rows[-1][3]/limit-1) < .05


if __name__ == "__main__":
    measure()
