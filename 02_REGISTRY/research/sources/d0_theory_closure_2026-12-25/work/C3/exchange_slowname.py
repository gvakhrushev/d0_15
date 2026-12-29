"""Finite calculations for (4294)-(4312), not an integration of B19."""

import sympy as sp


def outgoing():
    r, t, a, M = sp.symbols("r t a M", positive=True)
    phi = sp.Function("f")
    for speed in (a, 1/a):
        W = phi((t-speed*r)/M)/r
        wave = (-W.diff(t, 2)+(W.diff(r, 2)+2*W.diff(r)/r)/a**2).expand()
        assert (wave == 0) == (speed == a)
    print("4299: arbitrary radial profile, travel factor a, reciprocal rejected")


def flux():
    # Independent calculation directly on a fixed y-sphere. No use of
    # Delta(-log J), change of integration region, or harmonic gauge.
    r, z, a, eps = sp.symbols("r z a eps", positive=True)
    y = sp.Matrix(sp.symbols("y:3"))
    axis = sp.Matrix([1, 0, 0])
    # r=|y|, kept as an auxiliary variable when differentiating.
    def derivative(f, i):
        return sp.expand(f.diff(y[i])+y[i]*f.diff(r)/r)
    def grad(f):
        return sp.Matrix([derivative(f, j) for j in range(3)])
    def divergence(A):
        return sp.Matrix([sum(derivative(A[i, j], j) for j in range(3))
                          for i in range(3)])
    p = -1/r
    q = -y[0]/r**4
    # Inverse y=x+eps*e1/|x| through order two.
    assert p+1/r == 0 and sp.expand(q+p*derivative(1/r, 0)) == 0
    u, v = grad(p), grad(q)
    Id = sp.eye(3)
    # B=dx/dy. The cofactor of gamma=a^2 B^t B is a^4 adj(B) adj(B)^t.
    A1, A2 = (w[0]*Id-axis*w.T for w in (u, v))
    B = Id+axis*(eps*u+eps**2*v).T
    adj = Id+eps*A1+eps**2*A2
    assert (B*adj-B.det()*Id).applyfunc(sp.expand) == sp.zeros(3)
    C1 = A1+A1.T
    C2 = A2+A2.T+A1*A1.T
    div1, div2 = divergence(C1), divergence(C2)
    # Original sign of (2967). dS/(16*pi) after azimuthal integration.
    def integrate_sphere(field):
        density = -a*r*y.dot(field)/8
        f = sp.expand(density.subs({y[0]: r*z, y[1]: r*sp.sqrt(1-z*z), y[2]: 0}))
        return sp.simplify(sp.integrate(f, (z, -1, 1)))
    assert integrate_sphere(div1) == 0
    coef = integrate_sphere(div2-u[0]*div1)
    assert sp.simplify(coef-a/(6*r**3)) == 0
    assert integrate_sphere(div2) != coef and -coef != coef
    mixed = sp.Matrix([y[0]*y[1]**2, y[1]+y[2]**3, y[0]**3*y[1]])
    L = mixed.jacobian(y)
    lin = divergence(L+L.T-2*L.trace()*Id)
    assert sum(derivative(lin[i], i) for i in range(3)).expand() == 0
    print("4307-4311: direct cofactor on fixed sphere; linear 0, quadratic",
          coef, "wrong sign and dropped determinant rejected")


def scales():
    j, s = sp.symbols("j s", positive=True)
    eps = j*sp.sqrt(s)
    L, M = 1/j, j**8
    assert sp.cancel(eps**2/(s*M*L**4)) == j**(-2)
    assert sp.cancel(eps**2*M/s) == j**10
    assert sp.cancel(s*eps**2/s**2) == j**2
    # Explicit diagonal for the scales only. No assumptions about unknown
    # constants in the solution estimates are made by this finite check.
    for n in range(4, 101):
        h = sp.Rational(1, 2**(4*n**2))
        assert n**9*sp.sqrt(h) < 1 and n*h**sp.Rational(1, 4) < 1
    print("4294-4297: speed cost j^-2, variance j^10, energy and charge ratio j^2")


if __name__ == "__main__":
    outgoing()
    flux()
    scales()
