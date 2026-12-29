"""Independent exact checks for horizon crossing, sphere flux and storage."""

import sympy as s


def crossing():
    R, t = s.symbols("R t")
    f, a, d, V = [s.Function(k)(R) for k in ("f", "a", "d", "V")]
    z, X, U, P, Y = [s.Function(k)(R, t) for k in ("z", "X", "U", "P", "Y")]

    def dx(z):
        return f*z.diff(R)+d*z.diff(t)

    L = lambda z: (a*z.diff(t, 2)-2*d*z.diff(R, t)-d.diff(R)*z.diff(t)
                   -(f*z.diff(R)).diff(R)+V*z)
    raw = z.diff(t, 2)-dx(dx(z))+f*V*z
    assert s.expand(raw-f*L(z).subs(a, (1-d**2)/f)) == 0
    e = (a*P**2+Y**2/f+V*U**2)/2
    j = -P*(d*P+Y)
    p = a*P.diff(t)-2*d*P.diff(R)-d.diff(R)*P-Y.diff(R)+V*U
    y = Y.diff(t)/f-P.diff(R)
    u = U.diff(t)-P
    assert s.expand(e.diff(t)+j.diff(R)-P*p-Y*y-V*U*u) == 0
    assert j.subs({d: 1, Y: 0}) == -P**2
    assert s.expand(p.subs({P: z.diff(t, 2), U: z.diff(t), Y: f*z.diff(t, R)}).doit()
                    -L(z).diff(t)) == 0
    print("tilted operator (225), hybrid work (240), horizon flux = -P^2")

    # Wronskian with independent auxiliary fields, including both residuals.
    phi = s.Function("phi")(R, t)
    D = f*phi.diff(R)-X
    N = a*P-2*d*U.diff(R)-d.diff(R)*U-X.diff(R)+V*phi
    w = s.Function("w")(R)
    wr = (w*X-f*w.diff(R)*phi+2*d*w*U).diff(R)
    rhs = w*a*P-w*N-w.diff(R)*D+(2*d*w.diff(R)+d.diff(R)*w)*U
    eq = (f*w.diff(R)).diff(R)-V*w
    assert s.expand(wr-rhs+eq*phi) == 0
    assert s.expand(wr-rhs+eq*phi+w.diff(R)*D) != 0
    print("Wronskian (244), omitting the radial residual fails")


def sphere():
    R, n = s.symbols("R nu", positive=True)
    m, lam = n-2, n*(n-2)
    A, b, c, S, Z = s.symbols("A beta c S Z")
    k = -lam/4
    phi, X, U = A/k, n*b/(R*k), -n*c/(R*k)
    P = n*(m*S/2-A/2-b)/(R**2*k)
    Y = n*(c-m*Z/2)/(R**2*k)
    D = (X*X+U*U)/R+n*phi*X/R**2+n*phi**2/(2*R**3)
    time = (-n*c, c-m*Z/2, A/2+b-m*S/2)
    radial = (n*b, (A+m*S)/2, m*Z/2)

    def deriv(expr, direction):
        return sum(expr.diff(p)*q/R for p, q in zip((A, b, c), direction))

    flux = (2*n*b*c+lam*S*Z)/R**4
    density = (3*A*A/2+2*n*(b*b+c*c)+lam*(S*S+Z*Z)/2)/R**4
    assert s.cancel(flux+lam*(P*Y+deriv(D, time)/2)/4) == 0
    assert s.cancel(density-lam*(P*P+Y*Y+n*U*U/R**2+D.diff(R)+deriv(D, radial))/8) == 0
    assert s.cancel(flux+lam*P*Y/4) != 0
    print("all l>=2: (236) and (245) exact, missing sphere storage rejected")
    D1 = (2*A*b+A*A/2)/R**3
    assert s.cancel((flux+deriv(D1, time)).subs(n, 2)) == 0
    E = s.simplify(D1+(A-2*b)**2/(6*R**3))
    assert s.expand(E*6*R**3-(2*A+2*b)**2) == 0
    print("dipole flux exact, D1 >= -(A-2 beta)^2/(6 R^3)")

    # Axisymmetric dipole with both radial powers: a nonzero pure endpoint.
    y, v = s.symbols("y v", positive=True)
    data = {R: 3, A: y, b: -y/2, c: v, n: 2}
    assert flux.subs(data) != 0 and D1.subs(data) < 0
    print("nonzero pure dipole endpoint model: Q =", flux.subs(data), "D1 =", D1.subs(data))


def sign():
    n, x, b, y, z = s.symbols("nu X b y z")
    expr = x*x+n*y*x+n*y*y/2
    # y=Phi/b, z=b f z'(b), J=X-z y
    k = n*(n-2)/(4*(z*z+n*z+n/2))
    assert s.factor(expr+k*(x-z*y)**2-((2*z+n)*x+n*(z+1)*y)**2/
                    (4*(z*z+n*z+n/2))) == 0
    assert expr.subs({x: -3, y: 1, n: 6}) == -6
    print("completion of square (243) exact, l=2 negative sample = -6")
    l = s.symbols("l")
    # Certified polynomial tests on l>=3, separately at l=2.
    n = l*(l+1)
    mu = n-2
    diff = s.expand((mu**2-l*(l-1)*(mu+3)).subs(l, l+3))
    assert all(c >= 0 for c in s.Poly(diff, l).all_coeffs())
    assert s.Rational(16, 7) >= 2
    assert s.cancel((s.Rational(3, 20)-(l+1)/(4*(2*l+1)))*(20*(2*l+1))) == l-2
    print("stationary comparison (242): polynomial certificate, limiting gain bound 3/20")


def overlap():
    # A spatially constant trace-free tide has degree 2, a linear
    # harmonic gradient (symmetric trace-free rank 3) has degree 3.
    R, t = s.symbols("R t", positive=True)
    ph, x, u, p, y = s.symbols("ph x u p y")
    g = s.Function("g")(t)
    for l in (2, 3):
        n = l*(l+1)
        m = n-2
        k = s.Rational(-n*m, 4)
        tide = g*R**(l+1)
        ta = k*tide
        tb = k*R*tide.diff(R)/n
        ts = (ta+2*tb)/m
        assert s.simplify(R*ta.diff(R)-n*tb) == 0
        assert s.simplify(R*tb.diff(R)-(ta+m*ts)/2) == 0
        assert s.simplify(tide.diff(R, 2)-n*tide/R**2) == 0

        def stored(z, v):
            return (v**2+u**2)/R+n*z*v/R**2+n*z**2/(2*R**3)

        def derivative(d, q, v, w, axis):
            return d.diff(axis)+d.diff(ph)*q+d.diff(x)*v+d.diff(u)*w

        dc = stored(ph-tide, x-tide.diff(R))
        d = stored(ph, x)
        shifted = {ph: ph-tide, x: x-tide.diff(R)}
        dt = derivative(d, u, y, p, t).subs(shifted)
        dr = derivative(d, x, p+n*ph/R**2, y, R).subs(shifted)
        assert s.simplify(derivative(dc, x, p+n*ph/R**2, y, R)-dr) == 0
        error = derivative(dc, u, y, p, t)-dt
        assert s.simplify(error+dc.diff(ph)*tide.diff(t)
                          +dc.diff(x)*tide.diff(t, R)) == 0
        assert s.expand(error) != 0 and s.simplify(error.subs(g, 1).doit()) == 0
        assert s.expand(dt-derivative(d, u, y, p, t)) != 0
        slope = s.Symbol("slope")
        shifted_j = (x-slope*ph/R).subs(shifted)
        assert s.expand(shifted_j-(x-slope*ph/R)-(slope-l-1)*tide/R) == 0
        print("l =", l, "tidal correction: shifted radial identity, nonzero time cost, sign verified")

    q, e = s.symbols("q e")
    z = s.Rational(7, 10)  # h=s**z
    inner = 1+4*q-2*z
    outer = 4*z+2*q-3
    mixed = 3*z-1+q-1
    shell = 1+2*mixed-2*z
    assert s.simplify(outer-shell) == 0
    assert s.simplify(inner-2*outer) == 0
    assert s.simplify(outer-2*(q-s.Rational(1, 10))) == 0
    assert 1-z == mixed.subs(q, s.Rational(1, 5))
    assert 4*(3*z-1)-1 == s.Rational(17, 5)
    assert s.simplify((1-3*z+2*mixed+z).subs(q, e+s.Rational(1, 10))) == 2*e
    assert (1-2*z) < 0  # omitting the bounded neighbour term fails in this estimate
    print("h=s^(7/10), q=1/10+e: h-weighted powers in s = 2e, 4e, 2e")
    print("uncorrected O(1) neighbour mismatch would give s^(-2/5) in this bound")


if __name__ == "__main__":
    crossing()
    sphere()
    sign()
    overlap()
