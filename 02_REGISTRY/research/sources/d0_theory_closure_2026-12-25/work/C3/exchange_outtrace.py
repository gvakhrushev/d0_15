"""Checks for (3446)-(3509). Exact polynomial signs and rational scale tests."""

from fractions import Fraction as Q
from itertools import product

import sympy as sy


def conormal():
    # Independent quadratic metric coefficient and three non-collinear
    # spatial derivatives of three field components at one fixed boundary.
    t = sy.Symbol("t")
    n = sy.Matrix([2, 3, 6])/7
    a = sy.Matrix([[3+t*t, t, 1-t], [t, 5+2*t, t*t], [1-t, t*t, 4+t]])
    g = sy.Matrix([t**4+3*t, t**5-2*t*t, t**3+t**6])
    grad = sy.Matrix([[1+t, t*t, 2*t**3], [3+t*t, 2*t, 1+t],
                      [2-t**4, t, t**5-1]])
    trace = grad*a*n-g.diff(t)
    L = grad*a.diff(t, 2)*n+2*grad.diff(t)*a.diff(t)*n
    ut = g.diff(t, 3)
    main = grad.diff(t, 2)*a*n
    assert sy.simplify(trace.diff(t, 2)-main-L+ut) == sy.zeros(3, 1)
    assert sy.simplify(L.dot(ut)).subs(t, 1) != 0
    b = sy.Symbol("b")
    current = -ut.dot(main+L)-b*ut.dot(ut)
    err = sy.expand(current+ut.dot(trace.diff(t, 2))+(1+b)*ut.dot(ut))
    assert err == 0
    # Difference between upper bound and measured flux at worst b.
    gap = trace.diff(t, 2).dot(trace.diff(t, 2))-ut.dot(ut)/4-current.subs(b, -sy.S.Half)
    sq = trace.diff(t, 2)+ut/2
    assert sy.expand(gap-sq.dot(sq)) == 0
    print("3452: polynomial residual", err,
          "missing coefficient terms at t=1", L.dot(ut).subs(t, 1),
          "worst gap is a square")


def angular_parameters():
    cases = 0
    for k in range(2, 22):
        eta = Q(1, 2**k)
        gamma = 1+eta
        p = 1/(Q(2, 3)-eta/6)
        q = 1/(Q(1, 3)-eta/8)
        assert Q(3, 2) < p < 2 and 3 < q < 3*p/(3-p)
        assert gamma/3-(1-1/p) == eta/6
        assert gamma-(1-1/q+2*(Q(1, 2)-1/q)) == 5*eta/8
        assert 1/p-Q(1, 3) < 1/q
        assert 3/p-2 < 0
        for j, level in product(range(9), range(8)):
            # dyadic frequency exponent j and log_2(1+e_i)=level.
            duration = -2*gamma*j/3-Q(2, 3)*level
            left = -gamma*j-duration
            right = duration/2+level
            assert left == right == -gamma*j/3+Q(2, 3)*level
            cases += 1
    print("3454-3458: interpolation tests", cases, "angular margins eta/6 and 5*eta/8")


def neumann():
    # One growing and one decaying branch, tested on an annulus.
    r = sy.Symbol("r", positive=True)
    R = sy.Integer(17)
    for k in range(26):
        exterior = -r**(-k-1)/(k+1)
        reflected = r**k-k*exterior
        for v in (exterior, reflected):
            eq = (r*r*v.diff(r)).diff(r)-k*(k+1)*v
            assert sy.expand(eq) == 0
        assert exterior.diff(r).subs(r, 1) == 1
        assert reflected.diff(r).subs(r, 1) == 0
        assert reflected.subs(r, 1) <= reflected.subs(r, R)
    print("3475-3477: radial Laplacian, Neumann sign and outer maximum for degrees 0..25")


def budgets():
    # Exponents with respect to the physical sphere radius s.
    h, ell, theta = Q(2, 3), 2, Q(1, 3)
    omega = min(ell-Q(1, 2), ell-1+theta)
    square_sum = 2
    assert omega == Q(4, 3)
    assert omega-(1-h)/4 == Q(5, 4)
    assert omega+h/4-Q(5, 4) == Q(1, 4)
    assert 3*square_sum-9*h == 0
    assert -3+omega+square_sum == Q(1, 3)
    assert -5+2*omega+square_sum == -Q(1, 3)  # L4 cannot be used here.
    assert Q(1, 2)-theta == Q(1, 6)
    K = min(-Q(1, 2), omega-2)
    assert 3+K-ell == Q(1, 3)
    assert (3+K)/h == Q(7, 2)
    print("3464-3502: omega", omega, "cubic cost 1/3, quartic cost -1/3,"
          " individual mass error h^(7/2)")


def spherical_pulse():
    t, r, a = sy.symbols("t r a", positive=True)
    # An outgoing spherical exact solution outside the origin.
    phase = t-a*r
    v = (phase**5-3*phase**4+2*phase**3)/(a*r)
    assert sy.simplify(v.diff(t, 2)-(v.diff(r, 2)+2*v.diff(r)/r)/a**2) == 0
    signal = (v.diff(r)/a**2-v.diff(t)).diff(t, 2)
    error = sy.simplify(signal+(1+1/a)*v.diff(t, 3))
    assert sy.simplify(error+v.diff(t, 2)/(r*a**2)) == 0
    input_signal = ((t+a*r)**5/(a*r))
    incoming = (input_signal.diff(r)/a**2-input_signal.diff(t)).diff(t, 2)
    residual = incoming-(1/a-1)*input_signal.diff(t, 3)
    assert sy.simplify(residual+input_signal.diff(t, 2)/(r*a**2)) == 0
    assert sy.simplify((1+1/a)**2/a**2-(a+1)**2/a**4) == 0
    print("3507-3509: outgoing price (a+1)^2/a^4, incoming (a-1)^2/a^4,"
          " spherical 1/r correction retained")


def moving_cone():
    t = sy.Symbol("t")
    speed = 2+t+t**2
    shift = t-t*t
    a = sy.expand(speed**2-shift**2)
    d = speed-shift
    g, gx = 3*t**5-2*t, t**3+7*t**2
    w, u, ut = (sy.diff(g, t, k) for k in (1, 2, 3))
    B = a*gx-d*w
    true_flux = -ut*sy.diff(a*gx, t, 2)-shift*ut**2
    correction = 2*d.diff(t)*u+d.diff(t, 2)*w
    assert sy.expand(true_flux+ut*(B.diff(t, 2)+correction)+speed*ut**2) == 0
    assert correction.subs(t, 1) != 0
    for factor, expected in ((speed-shift, 0), (-speed-shift, -2*speed)):
        assert sy.cancel(1-2*shift*factor/a-factor**2/a) == 0
        assert sy.expand(factor-d-expected) == 0
    print("3510-3513: normal incidence cancels, outgoing factor -2*speed,"
          " variable-speed work residual 0")



if __name__ == "__main__":
    conormal()
    angular_parameters()
    neumann()
    budgets()
    spherical_pulse()
    moving_cone()
