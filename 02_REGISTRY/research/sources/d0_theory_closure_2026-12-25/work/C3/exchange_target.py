"""Independent algebra checks for the full-slice wave map (523)-(544)."""

from fractions import Fraction
import sympy as s


def initial_speed():
    A, psi0, D, V, p, r, rho, m = s.symbols(
        "A psi0 D V p r rho m", positive=True)
    f = A*s.sqrt(D)*(1+m/(2*rho)+V)
    N = (1-m**2/(4*rho**2))/(1+m/(2*rho)+V)**2
    k = psi0**2/A**2
    chi = D*psi0**2/p**2
    assert s.cancel(k*N*(f/p)**2-chi*(1-m**2/(4*rho**2))) == 0
    # Keep the linear, quadratic and cubic terms in the smooth multiplier.
    C1, C2, C3 = s.symbols("C1 C2 C3")
    smooth = lambda x: 1+C1*x+C2*x**2+C3*x**3
    rho0 = (r+s.sqrt(r**2-m**2))/2
    assert s.simplify(rho0+m**2/(4*rho0)-r) == 0
    actual = smooth(rho)*(1-m**2/(4*rho**2))
    delta = actual.subs(rho, rho0)-smooth(r)
    coef = s.simplify(delta.diff(m, 2).subs(m, 0)/2)
    assert s.limit(r**2*coef, r, 0) == -s.Rational(1, 4)
    # Negative control: changing inner normal data can cancel this coefficient.
    reset = actual/(1-m**2/(4*rho**2))
    reset_coef = reset.subs(rho, rho0).diff(m, 2).subs(m, 0)/2
    assert s.limit(r**2*reset_coef, r, 0) == 0
    print("target data: r^-2 coefficient -1/4, after cancelling the inner factor 0")


def time_derivative():
    k, A, m, R, q = s.symbols("k A m R q", positive=True)
    eps, t = s.symbols("eps t", positive=True)
    # Invert the Jacobian before differentiating the metric at fixed spatial labels.
    pulse = -m**2/(8*R)*s.log((R+t)/(R-t))
    Z = s.Matrix([pulse]+[s.Function("Z"+str(j))(t, R) for j in range(3)])
    J1 = s.Matrix.hstack(Z.diff(t), Z.diff(R), s.zeros(4, 2))
    kmap = s.diag(k, A**2, A**2, A**2)
    # Linear term in inverse Jacobian. All spatial time derivatives are left free.
    T = (s.eye(4)-eps*J1)*kmap
    comp = (T.T*s.diag(-1, 1, 1, 1)*T)[0, 0]
    lead = s.cancel(k*comp.diff(t, eps).subs(eps, 0))
    assert s.cancel(lead+k**3*m**2*t/(R**2-t**2)**2) == 0
    assert s.limit(lead.subs(t, R-q)*q**2, q, 0) == -k**3*m**2/(4*R)
    assert s.cancel(lead+k**2*m**2*t/(R**2-t**2)**2) != 0
    print("metric 00 at fixed labels: leading coefficient -k^3 m^2/(4 R Q^2)")


def finite_differences():
    x, y, ell, h = s.symbols("x y ell h", positive=True)
    triangle = (s.integrate(x**2, (x, 0, ell))
                + s.integrate((2*ell-x)**2, (x, ell, 2*ell)))
    assert triangle == 2*ell**3/3
    w = (1+x/ell)**-2
    d2 = w.subs(x, 2*ell)-2*w.subs(x, ell)+w.subs(x, 0)
    assert d2 == s.Rational(11, 18)
    assert d2-4*s.Rational(1, 16) > s.Rational(1, 3)
    curv = s.integrate(w.diff(x, 2)**2, (x, 0, 2*ell))
    assert s.simplify(curv*triangle-d2**2) > 0
    # Compute the powers by integrating the scaled pulse, including shell measure.
    f = 1/h/(1+x/h**3)**2
    contributions = []
    for j in range(3):
        z = f.diff(x, j).subs(x, y*h**3)
        cell = h**2*h**3*s.integrate(z**2, (y, 0, 2))
        total = s.cancel(h**(2*j)*cell/h**3)
        contributions.append(total.as_powers_dict().get(h, 0))
    assert contributions == [0, -4, -8]
    print("second difference 11/18, error 1/16 tolerated; triangular weight norm^2 2 ell^3/3")
    print("all cells, squared scaled norms for j=0,1,2: h^0, h^-4, h^-8")


def commutators():
    for j in range(5):
        for b in range(5-j):
            for l in range(j+1):
                for lost in range(b+1):
                    if l+lost == 0:
                        continue
                    target = j+1-l
                    assert target >= 1 and target+b-lost <= 4
    p = Fraction(1, 2)
    # Relative h powers after integration for (533) and (531).
    assert 3+p+1 == 3*3*p
    assert 6-3*p+1 == 3*3*p+1
    assert 3+5*p >= 3*3*p
    print("spatial commutators preserve j>=1; derivative source gains h after integration")


if __name__ == "__main__":
    initial_speed()
    time_derivative()
    finite_differences()
    commutators()
