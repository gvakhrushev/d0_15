"""Exact tests for the joined exterior and radial evolution, C3 (699)-(720)."""

import sympy as s


def conformal_tide():
    x = s.Matrix(s.symbols("x:3"))
    v = s.Matrix(s.symbols("b:3"))
    a, e = s.symbols("A eps", positive=True)
    c, d, f, g, j = s.symbols("c d f g j")
    H = s.Matrix([[c, f, g], [f, d, j], [g, j, -c-d]])
    u = v/a**3
    # Exact special conformal transformation, evaluated by its Taylor jet.
    X = x*e
    D = 1+2*u.dot(X)+u.dot(u)*X.dot(X)
    y = (X+u*X.dot(X))/D
    t = (1+u.dot(y)+y.dot(H*y)/(2*a**5))/s.sqrt(D)
    first = t.diff(e).subs(e, 0)
    second = t.diff(e, 2).subs(e, 0)/2
    observed = -2*a**6*s.hessian(second, list(x))
    old = -2*a*H+6*v*v.T-2*v.dot(v)*s.eye(3)
    assert first == 0 and (observed-old).applyfunc(s.cancel) == s.zeros(3)
    assert (observed+2*a*H).subs(dict(zip(v, (1, 0, 0))))[0, 0].simplify() == 4
    print("conformal tide: linear jet zero; full Hessian matches (705)-(706)")
    print("delete gradient correction: b=(1,0,0) leaves xx defect 4")


def sphere_to_wave():
    t, R, n = s.symbols("t R nu", positive=True)
    m = n-2
    k = -n*m/4
    v = s.Function("v")(t, R)
    z = v.diff(t)
    # The differentiated wave. First use independent unconstrained v.
    A = k*z
    b = R*A.diff(R)/n
    c = -R*A.diff(t)/n
    S = (2*R*b.diff(R)-A)/m
    Z = 2*R*c.diff(R)/m
    L = z.diff(t, 2)-z.diff(R, 2)+n*z/R**2
    relations = (R*A.diff(t)+n*c, R*b.diff(t)-c+m*Z/2,
                 R*c.diff(t)-A/2-b+m*S/2+R**2*k*L/n,
                 R*A.diff(R)-n*b, R*b.diff(R)-(A+m*S)/2,
                 R*c.diff(R)-m*Z/2)
    assert all(s.cancel(q) == 0 for q in relations)
    P = n*(m*S/2-A/2-b)/(R**2*k)
    Y = n*(c-m*Z/2)/(R**2*k)
    assert s.cancel(P-z.diff(t, 2)+L) == 0
    assert s.cancel(Y-z.diff(R, t)) == 0
    Dt = (z.diff(R)**2+z.diff(t)**2)/R+n*z*z.diff(R)/R**2+n*z**2/(2*R**3)
    Q = (2*n*b*c+n*m*S*Z)/R**4
    wall = Q+n*m*(z.diff(t, 2)*Y+Dt.diff(t)/2)/4
    # Keep the full off-shell term, not just the zero residual on a solution.
    obstruction = s.factor(s.cancel(wall/L))
    assert s.cancel(wall-obstruction*L) == 0
    assert s.cancel(obstruction-n*m*(Y+z.diff(t)/R)/4) == 0
    print("symbolic nu: six overlap equations; (712) defect = lambda*(Y+z_t/R)*Lz/4")

    # Exact l=2 solution on any flat overlap: incoming and outgoing polynomial jet.
    sol = R**3*(t**2+R**2/7)
    data = {n: 6, v: s.integrate(sol, t)}
    def use(q):
        return s.cancel(q.subs(data).doit())

    assert use(L) == 0 and use(wall) == 0
    lost = use(Q+n*m*z.diff(t, 2)*Y/4).subs({t: 1, R: 1})
    assert lost != 0
    print("l=2 exact wave: omit endpoint at t=R=1, uncancelled flux", lost)

    ell = s.symbols("l", positive=True)
    n0 = ell*(ell+1)
    z0 = R**(ell+1)
    assert s.simplify(z0.diff(R, 2)-n0*z0/R**2) == 0
    # Scalar potential r^l Y_l from (204) vs. the electric tide (706).
    flat = 8*R**(ell+1)/n0*(1+2*(1-ell)/(n0-2))
    assert s.cancel(flat*n0*(n0-2)/4-2*ell*(ell-1)*z0) == 0
    print("all l>=2: static tide solves overlap equation; (707) leading factors match")


def dipole():
    R = s.Symbol("R", positive=True)
    a, q = s.symbols("a q")
    P = a*R**2+q
    A, beta = P/R, (a*R-q/R)/2
    # For zero divergence, quantify the portion invisible at just one wall.
    D = (2*A*beta+A**2/2)/R**3
    gram = s.hessian(s.integrate(P**2/R**6, (R, 1, 2)), [a, q])/2
    assert gram.det() > 0 and gram[0, 0] > 0
    assert A.subs({R: 1, q: -a}) == 0 and beta.subs({R: 1, q: -a}) == a
    dgram = s.hessian(s.integrate(D, (R, 1, 2)), [a, q])/2
    assert dgram.det() < 0
    print("dipole ring Gram determinant", gram.det(), "one-wall blind vector (1,-1)")
    print("integrated D1 indefinite: determinant", dgram.det())


if __name__ == "__main__":
    conformal_tide()
    sphere_to_wave()
    dipole()
