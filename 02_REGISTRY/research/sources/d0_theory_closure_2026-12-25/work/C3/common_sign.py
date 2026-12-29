"""Exact polarization, energy-minimum and transport checks for the mass test."""

import sympy as sp


def null_polarization():
    # Basis l,k,e1,e2, with l.k=-1, xi=l_flat. H_{ll}=H_{lA}=0
    # and transverse trace is zero. The remaining 6 components are free.
    u, a, b, c, d, e = sp.symbols("u a b c d e", real=True)
    g = sp.Matrix([[0, -1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    h = sp.Matrix([[0, u, 0, 0], [u, a, b, c], [0, b, d, e], [0, c, e, -d]])
    xi = g[:, 0]
    inv = g.inv()
    assert xi.dot(inv*xi) == 0
    assert h*inv*xi == xi*(inv*h).trace()/2
    p = ((inv*h*inv*h).trace()-(inv*h).trace()**2/2).expand()
    assert p == 2*(d*d+e*e)
    gam = [inv*sp.Matrix(4, 4, lambda i, j:
           (xi[k]*h[i, j]+xi[j]*h[i, k]-xi[i]*h[j, k])/2) for k in range(4)]
    ric = sp.Matrix(4, 4, lambda i, j: sum(
        gam[k].trace()*gam[i][k, j] for k in range(4))-(gam[i]*gam[j]).trace())
    assert (ric+p/4*xi*xi.T).applyfunc(sp.expand) == sp.zeros(4)
    assert (inv*ric).trace() == 0
    # A nonzero pure longitudinal amplitude may carry no effective energy.
    assert h.subs({d: 0, e: 0}) != sp.zeros(4)
    assert ric.subs({d: 0, e: 0}) == sp.zeros(4)
    print("All 6 free harmonic amplitudes: Ricci correction = -(d^2+e^2)/2 xi*xi^T.")


def coordinate_mode():
    # A general covector xi and an independent covector u at a point.
    inv = sp.diag(-1, 1, 1, 1)
    xi = sp.Matrix(sp.symbols("x:4"))
    u = sp.Matrix(sp.symbols("u:4"))
    h = xi*u.T+u*xi.T
    xi2 = xi.dot(inv*xi)
    b = h*inv*xi-xi*(inv*h).trace()/2
    assert (b-xi2*u).applyfunc(sp.expand) == sp.zeros(4, 1)
    assert (xi2*h-xi*b.T-b*xi.T).applyfunc(sp.expand) == sp.zeros(4)
    gam = [(inv*sp.Matrix(4, 4, lambda i, j:
           (xi[k]*h[i, j]+xi[j]*h[i, k]-xi[i]*h[j, k])/2)).applyfunc(sp.expand)
           for k in range(4)]
    for k in range(4):
        assert gam[k] == inv*u*xi.T*xi[k]
    lhs = sp.Matrix(4, 4, lambda i, j: sum(
        gam[k].trace()*gam[i][k, j] for k in range(4)))
    rhs = sp.Matrix(4, 4, lambda i, j: (gam[i]*gam[j]).trace())
    assert (lhs-xi.dot(inv*u)**2*xi*xi.T).applyfunc(sp.expand) == sp.zeros(4)
    assert (lhs-rhs).applyfunc(sp.expand) == sp.zeros(4)
    # The same identity would not hold for arbitrary amplitudes.
    wrong = sp.eye(4)
    spacelike = sp.Matrix([0, 1, 0, 0])
    b0 = wrong*inv*spacelike-spacelike*(inv*wrong).trace()/2
    assert wrong-spacelike*b0.T-b0*spacelike.T != sp.zeros(4)
    print("Full Ricci symbol: arbitrary xi and 4 coordinate amplitudes give zero correction.")


def boost():
    # Parametrize boosts by their exponential E >= 1.
    E, y, m = sp.symbols("E y m", positive=True)
    cosh = lambda z: (z+1/z)/2
    sinh = lambda z: (z-1/z)/2
    # p=m(cosh(y),sinh(y),0,0). Rest-frame deficit is exactly a square.
    gap = m*(cosh(E)*cosh(y)-sinh(E)*sinh(y)-1)
    assert sp.factor(gap-m*(E-y)**2/(2*E*y)) == 0
    assert gap.subs({m: 3, E: 1, y: 2}) == sp.Rational(3, 4)
    assert gap.subs({m: 3, E: 2, y: 2}) == 0
    # With positive weights, distinct velocities still move different
    # amounts of rest mass even at equal lab energy.
    assert 4*cosh(sp.Integer(2)) == 5*cosh(sp.Integer(1))
    print("Bounded boost: exact rest-energy square. Equal lab energy can mask 4 vs 5.")


def transport():
    t, x = sp.symbols("t x")
    v = 1+t*x
    w = t**2*x+2*t+x*x
    F = x*x-t
    N = 1+t+x**3
    j = t*x**2
    S = sp.diff(N, t)+sp.diff(v*N+j, x)
    lhs = N*F*(sp.diff(w, t)+v*sp.diff(w, x))
    rhs = (sp.diff(N*F*w, t)+sp.diff((v*N+j)*F*w, x)
           -N*(sp.diff(F, t)+v*sp.diff(F, x))*w
           -j*sp.diff(F*w, x)-S*F*w)
    assert sp.expand(lhs-rhs) == 0
    assert sp.expand(lhs-rhs-2*j*sp.diff(F*w, x)) != 0
    print("Transport check with nonzero extra flux and source: both signs agree.")


if __name__ == "__main__":
    null_polarization()
    coordinate_mode()
    boost()
    transport()
