"""C3 (3134)–(3171). Exact component, surface, scaling and sign checks."""
from fractions import Fraction as Q
from itertools import product

import sympy as sp


space = range(3)
four = range(4)
pi = sp.pi


def curvature():
    # Build every covariant component, including positions with one time index.
    def tf(a, b, c, d, e):
        return sp.Matrix([[a, b, c], [b, d, e], [c, e, -a-d]])

    E = tf(*sp.symbols("e:5"))
    B = tf(*sp.symbols("b:5"))
    delta = sp.eye(3)

    def R(i, j, k, l):
        if i == j or k == l:
            return 0
        if j == 0:
            return -R(j, i, k, l)
        if l == 0:
            return -R(i, j, l, k)
        if i == 0 and k == 0:
            return E[j-1, l-1]
        if i == 0:
            return R(k, l, i, j)
        if k == 0:
            return sum(sp.LeviCivita(a, i-1, j-1)*B[a, l-1] for a in space)
        a, b, c, d = i-1, j-1, k-1, l-1
        return (delta[a, c]*E[b, d]+delta[b, d]*E[a, c]
                - delta[a, d]*E[b, c]-delta[b, c]*E[a, d])

    sign = (-1, 1, 1, 1)
    scalar = 0
    for i, j, k, l in product(four, repeat=4):
        r = R(i, j, k, l)
        assert sp.expand(r+R(i, k, l, j)+R(i, l, j, k)) == 0
        scalar += sign[i]*sign[j]*sign[k]*sign[l]*r**2
    for j, k in product(four, repeat=2):
        assert sp.expand(sum(sign[i]*R(i, j, i, k) for i in four)) == 0
    assert sp.expand(scalar-8*(E*E-B*B).trace()) == 0
    magnetic = {x: 0 for x in E.free_symbols | B.free_symbols}
    magnetic.update({B[0, 0]: -2, B[1, 1]: 1})
    assert scalar.subs(magnetic) == -48
    print("256 components, vacuum and Bianchi exact. Pure magnetic scalar", -48)


def shells():
    m, z, q, s, A, alpha = sp.symbols("m z q s A alpha", positive=True)
    # Harmonic vs isotropic Schwarzschild radius and radial proper length.
    y = z+m**2/(4*z)
    r = y+m
    f = 1+m/(2*z)
    assert sp.cancel(z*f**2-r) == 0
    assert sp.cancel(f**4/y.diff(z)**2-(y+m)/(y-m)) == 0
    dr = r.diff(z)/f**2
    assert sp.cancel(dr**2-1+2*m/r) == 0
    assert sp.cancel(dr.diff(z)/f**2-m/r**2) == 0
    radial = -2*m/q**3
    tangent = m/q**3
    E2 = radial**2+2*tangent**2
    V = sp.integrate(4*pi*q**2, (q, s, 2*s))
    scalar_mass = sp.integrate(4*pi*q**2*8*E2, (q, s, 2*s))
    assert sp.cancel(3*V*scalar_mass/(1568*pi**2)-m**2) == 0
    assert sp.cancel(-4*pi*q**2*radial*q/(8*pi)-m) == 0
    # The common time and spatial rows have different weights.
    L = 2*sp.diag(1/A, A**3, A**3, A**3)
    coefficient = 4*pi*(L.T*L).trace()
    assert sp.expand(coefficient-16*pi*(1/A**2+3*A**6)) == 0
    # Constant spatial block A^4 I in (3165).
    spatial_flux = 4*pi*q**2*A**6*(1-3)*(-2*A**3*alpha/q**2)/(16*pi*A**8)
    assert sp.cancel(spatial_flux-A*alpha) == 0
    print("shell scalar integral", scalar_mass, "squared recovery factor",
          sp.cancel(V*scalar_mass/m**2), "signed mass", A*alpha)
    print("gradient coefficient", coefficient.expand())


def surfaces():
    # Nonround star-shaped graph q=f(theta,phi), no small derivatives assumed.
    a, b, f, m, theta, phi = sp.symbols("a b f m theta phi", real=True)
    n = sp.Matrix([sp.sin(theta)*sp.cos(phi), sp.sin(theta)*sp.sin(phi),
                   sp.cos(theta)])
    area = (f*n.diff(theta)+a*n).cross(f*n.diff(phi)+b*n)
    X = f*n
    E = m*(sp.eye(3)-3*n*n.T)/f**3
    flux = sp.trigsimp(sp.expand(area.dot(E*X)))
    assert sp.trigsimp(flux+2*m*sp.sin(theta)) == 0
    assert sp.integrate(-flux/(8*pi), (theta, 0, pi), (phi, 0, 2*pi)) == m
    print("one surface with arbitrary radial derivatives: integral", m)


def linear():
    # Nonorthogonal spatial block and nonzero shift. Independent 3d/4d variations.
    S = sp.Matrix([[2, 0, 0, 0], [1, 2, 1, 0], [0, 1, 2, 0], [0, 0, 1, 3]])
    G = S.T*sp.diag(-1, 1, 1, 1)*S
    g = G[1:, 1:]
    V, v = G.inv(), g.inv()
    N2, L2 = -G[0, 0], -1/V[0, 0]
    assert L2 == N2+(G[0, 1:]*v*G[1:, 0])[0] and L2 != N2

    def vary(J, A, p):
        d = (p.T*J*p)[0]
        R = ((A*J*p)*p.T+p*(p.T*J*A)-d*A-(J*A).trace()*p*p.T)/2
        r = (J*R).trace()
        return J*R-sp.eye(A.rows)*r/2, r

    # Arbitrary stationary symbol. Check all 10 independent metric directions.
    P = sp.Matrix([0, *sp.symbols("a:3")])
    for i, j in product(four, repeat=2):
        if i > j:
            continue
        H = sp.zeros(4)
        H[i, j] = H[j, i] = 1
        T, _ = vary(V, H, P)
        t, r = vary(v, H[1:, 1:], P[1:, :])
        assert sp.expand(2*L2*(T*V)[0, 0]-r) == 0
        assert sp.expand(t.trace()+r/2) == 0
        assert (P[1:, :].T*t).expand() == sp.zeros(1, 3)
    # Injection of the time-time trace reverse gives a rank-one polar coefficient.
    A = G[:, 0]*G[0, :]-G*G[0, 0]/2
    assert V*A*V-V*(V*A).trace()/2 == sp.diag(1, 0, 0, 0)
    c = sp.Symbol("c")
    D = g*(1+c/2)
    assert D.cofactor_matrix().diff(c).subs(c, 0) == g.cofactor_matrix()
    print("10 stationary directions, arbitrary covector. L^2", L2,
          "N^2", N2, "cofactor derivative exact")


def scales():
    nu, eta = Q(1, 100), Q(49, 50)
    rho, ell = Q(3, 2), 3
    def early(s):
        return min(ell-s, s, 3*s-ell, eta+2*s-ell)
    assert early(rho) == eta and early(Q(101, 100)) == 0
    assert early(Q(4, 3)) > 0
    assert 2-2*nu == ell-(1+2*nu)
    assert Q(5, 2)*Q(6, 5) == ell
    assert Q(5, 2)*Q(4, 3)-ell == Q(1, 3)
    assert 2*rho == ell and rho-ell == -rho
    # Integrating the nonlinear term on dyadic shells does not cost a log.
    for b in [Q(2)**k for k in range(-20, 21)]:
        assert b**3*(1+1/b**2)**2 <= 2*(b**3+1/b)
    print("early h power", early(rho), "at s=h^(3/2),",
          "outer h power", Q(1, 3), "in s^(5/2)/ell for s=h^(4/3)")


if __name__ == "__main__":
    curvature()
    shells()
    surfaces()
    linear()
    scales()
