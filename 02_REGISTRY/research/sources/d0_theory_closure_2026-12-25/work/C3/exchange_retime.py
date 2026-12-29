"""Tests of the clock law in C3. No numerical evolution of B19."""

from fractions import Fraction as Q
from itertools import product
import sympy as s


def clock_law():
    r = s.Symbol("r", positive=True)
    V, B, L = s.symbols("V B L")
    w = s.Function("w")(r)
    A = s.Function("zeta")(r)
    # For Psi = x1 * a(r) the average of its gradient is a + r*a'/3.
    def radial_force(q):
        return s.diff(r*(q+r*s.diff(q, r)/3), r)
    a = B*A+w/2
    after = V+L-2*(B+L/2)
    assert s.expand(after-(V-2*B)) == 0
    F = after+2*radial_force(a)
    assert s.simplify(F.subs({V: 2*B, w: -2*B*A}).doit()) == 0
    assert s.simplify(F.subs({V: 0, w: -2*B*A}).doit()+2*B) == 0
    # Compactly supported radial shape times x1. All arguments of the
    # test lie inside its polynomial piece. It has zero gradient at r=0.
    t = (r-s.Rational(1, 8))*(s.Rational(1, 4)-r)
    p = s.Rational(3, 16)
    extra = (t/t.subs(r, p))**6
    adverse = radial_force(extra).subs(r, p)
    assert adverse != 0
    print("clock law residual 0. Local changes alone leave -2 B.",
          "Annular force with unchanged nodal jet =", adverse)


def relaunch():
    x = s.symbols("x y z")
    N, th, f = [s.Function(k)(*x) for k in ("N", "th", "f")]
    grad = lambda v: s.Matrix([v.diff(q) for q in x])
    def Hess(v):
        a, b = grad(f), grad(v)
        return s.hessian(v, x)-2*(a*b.T+b*a.T-a.dot(b)*s.eye(3))/f
    R = s.Matrix(3, 3, lambda i, j: s.Symbol(f"R{min(i,j)}{max(i,j)}"))
    acc = lambda v: 2*v*(Hess(v)-v*R)
    t = grad(th)*grad(N).T
    lhs = acc(N*th)-th**2*acc(N)-2*th*N**2*Hess(th)
    assert (lhs-2*th*N*(t+t.T)).applyfunc(s.expand) == s.zeros(3)
    assert (lhs-2*th*N*t).applyfunc(s.expand) != s.zeros(3)
    X, h, D, M, W, d = s.symbols("X h D M W d")
    # Local jet with derivatives d/dp = h^(-1) d/dX and a dipole cutoff.
    z = d*X*(1+X**2)
    Nh = 2*(D+h**3*z)/(D+h**2*M)-1
    factor = 1+h*h*W-2*h**3*z/D
    c = s.series((factor*Nh)**2, h, 0, 4).removeO().expand()
    assert c.coeff(h, 3) == 0
    assert c.coeff(h, 2) == 2*W-4*M/D
    assert s.series((Nh**2), h, 0, 4).removeO().expand().coeff(h, 3) == s.expand(4*z/D)
    print("9 Hessian product identities. Cubic cutoff in the new squared lapse = 0")


def regularity():
    # Check the radial primitive on a compact C7 profile in its interior.
    r, t, C = s.symbols("r t C", positive=True)
    sigma = (1-r*r)**8
    M = 2*s.pi*s.integrate(t*t*sigma.subs(r, t), (t, 0, r))
    psi = 1+M/r+2*s.pi*s.integrate(t*sigma.subs(r, t), (t, r, 1))
    assert s.simplify(s.diff(psi, r)+M/r**2) == 0
    q_prime = 2*C*sigma.diff(r)/psi
    assert s.simplify(q_prime/psi**2-2*C*sigma.diff(r)/psi**3) == 0
    assert (q_prime-2*C*sigma.diff(r)).subs(r, s.Rational(1, 2)).simplify() != 0
    # Nodal gradient correction including nonzero next orders.
    h, a, b, e = s.symbols("h a b e")
    x = s.Rational(1, 2)
    grad = (h*h*q_prime - 2*(h*h*C*sigma.diff(r)+h**3*a)/(psi+h*h*b)
            + 2*h**4*e/(psi+h*h*b)**2).subs(r, x)
    g = s.series(grad, h, 0, 4).removeO().expand()
    assert g.coeff(h, 2) == 0 and g.coeff(h, 3) != 0
    print("radial test. Nodal gradient h^2 coefficient vanishes, h^3 allowed")


def scales():
    count = 0
    for k, j in product(range(2, 25), range(0, 49)):
        h = Q(1, 2**k)
        ell, R = h**3, 2**j
        m = ell*R
        if m > h:
            continue
        for d in (m, (m+h)/2, h):
            assert h*h <= ell/d and h <= ell/d**2 and d**4 <= d*ell
            assert d**3/ell*(ell/d**2)**2 == ell/d
            price = ell/d**2*(1+ell/d**3)+(1+ell/d**2)*(ell/d**2)**2
            assert price <= 4*ell**2/d**5
            assert 0 <= ell*(1/m-1/d) <= Q(1, R)
            assert 0 <= ell*(d-m) <= h**4
            count += 1
    print("slice, sphere and volume tests =", count)


if __name__ == "__main__":
    clock_law()
    relaunch()
    regularity()
    scales()
