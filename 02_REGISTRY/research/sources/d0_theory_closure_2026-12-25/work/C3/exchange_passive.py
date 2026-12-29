"""Exact tests for the time window, dissipation and operator-change calculations."""

import sympy as s


def matrix_checks():
    # Two coupled sites, two fields at each. B is neither symmetric nor diagonal.
    I = s.eye(2)
    a = s.diag(1, 1, 2, 2)
    H = s.kronecker_product(s.Matrix([[3, -2], [-2, 4]]), I)
    B = s.diag(s.Matrix([[2, -3], [3, 0]]), s.Matrix([[0, 1], [-1, 3]]))
    assert a.is_positive_definite and H.is_positive_definite
    assert (B+B.T).is_positive_semidefinite
    f = s.Matrix([1+s.I, 2-s.I, 0, 0])
    g = s.Matrix([0, 0, s.I, 1])

    def P(z):
        return H + z*B + z**2*a

    def inner(u, v):
        return s.expand((v.H*u)[0])

    count = 0
    for b in (s.Rational(1, 64), s.Rational(1, 8)):
        for k in (-12, -1, 0, 1, 12):
            z, zz = b+s.I*k, 2*b+s.I*k
            u = s.simplify(P(z).inv()*f)
            p = s.simplify(P(zz).H.inv()*g)
            jump = (zz**2-z**2)*a+(zz-z)*B
            assert P(zz).H == H+s.conjugate(zz)*B.T+s.conjugate(zz)**2*a
            assert inner(f, z*u).as_real_imag()[0] == (
                b*(abs(z)**2*inner(a*u, u)+inner(H*u, u))
                + abs(z)**2*s.re(inner(B*u, u)))
            assert inner(u, g) == inner(f+jump*u, p)
            assert inner(u, g) != inner(f-jump*u, p)
            assert inner(u, g) != inner(f+(zz**2-z**2)*a*u, p)
            count += 1
    # With a source of energy the same inequality can fail, even on one mode.
    z = s.Rational(1, 2)
    assert z*(z*z+1-3*z) < 0
    print(f"3842/3851: {count} exact energy and adjoint identities, wrong jump and active control fail")


def scales():
    h, b, k = s.symbols("h b k", positive=True)
    ell, spacing = h**3, h**-2
    eps = b*ell
    alpha = eps+k/spacing**2
    assert s.simplify(alpha/eps - 1-h*k/b) == 0
    assert s.simplify(1/(eps*spacing)-1/(b*h)) == 0
    split = spacing
    low = s.integrate((h*k)**2/k**2, (k, 0, split))
    high = s.integrate(h**-2/k**2, (k, split, s.oo))
    assert low == high == 1
    loss = s.symbols("loss", positive=True)
    bad = s.integrate((loss*h)**2, (k, 0, split/loss))
    bad += s.integrate(h**-2/k**2, (k, split/loss, s.oo))
    assert s.simplify(bad-2*loss) == 0
    # The derivative of a reflected H1 function has no endpoint jump term.
    t, T = s.symbols("t T", positive=True)
    w = t**3-2*t**2
    mirror = w.subs(t, 2*T-t)
    assert mirror.subs(t, T) == w.subs(t, T) and mirror.subs(t, 2*T) == 0
    for j in (0, 1):
        assert s.expand(s.integrate(w.diff(t, j)**2, (t, 0, T)) -
                        s.integrate(mirror.diff(t, j)**2, (t, T, 2*T))) == 0
    assert s.simplify((s.sqrt(ell)+1/spacing)*s.sqrt(ell)/ell-1-s.sqrt(h)) == 0
    print("3847/3857/3859: ratio 1+h*k/b, two half-integrals 1+1, log control 2*loss")


def radial_coefficients():
    # Time-independent radial multiplier, arbitrary angular order.
    r, m, k, L = s.symbols("r m k L", positive=True)
    e, v = (s.Function(t)(r) for t in ("e", "v"))
    f = 1-2*m/r
    a = 1+e*(1/f-1)
    d = 1+e*(f-1)
    lap = v.diff(r, 2)+2/r*v.diff(r)-L*(L+1)*v/r**2
    principal = -a*k**2*v-lap-(d-1)*v.diff(r, 2)
    div_form = -a*k**2*v-(r**2*d*v.diff(r)).diff(r)/r**2+L*(L+1)*v/r**2
    correction = 2*m/r**2*(e+r*e.diff(r))*v.diff(r)
    assert s.simplify(div_form-principal-correction) == 0
    assert s.simplify(correction.subs({e: 1}).doit()) != 0
    assert s.simplify((a-1)/e-2*m/(r-2*m)) == 0
    print("3864/3865: same principal part, radial correction 2*m*(e+r*e')*v'/r^2 nonzero")


if __name__ == "__main__":
    matrix_checks()
    scales()
    radial_coefficients()
