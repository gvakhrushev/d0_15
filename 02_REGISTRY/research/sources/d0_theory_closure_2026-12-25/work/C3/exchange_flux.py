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


if __name__ == "__main__":
    crossing()
    sphere()
    sign()
