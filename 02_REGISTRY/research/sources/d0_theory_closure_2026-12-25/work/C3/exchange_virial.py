"""C3 (3044)–(3085). Exact finite checks. No integration of Einstein evolution."""
from fractions import Fraction as Q

import sympy as s


def powers():
    # All tested exponent expressions are affine on this closed interval.
    left, right = Q(15, 8), Q(2)
    for t in (left, right):
        # W_i, extra term after second filling, the two sums on (3060),
        # concentration of grad z on (3061), source with epsilon on (3063).
        assert min(3-Q(3, 2)*t, 4-2*t, 7-3*t, 9-4*t, 6-3*t) >= 0
        assert min(t-Q(13, 8), 2*t-3, 3-t, 3-Q(7, 5)*t) > 0
        for x in (Q(1), t):  # s=h^x
            # epsilon^2 A_s(1+s/ell) and epsilon^2 rho^2/s^3
            assert min(2*(3-t)+k+j for k in (0, 3-2*x) for j in (0, x-3)) >= 0
            assert 6-3*x >= 0
        # Unweighted L2 norm squared of a sum of Coulomb Hessians
        # in disjoint shells grows like ell/rho^3.
        assert 3-3*t < 0
    t = Q(19, 10)
    lam = Q(151, 100)
    assert Q(3, 2) < lam < 4*t/5
    assert 2-right == 0  # h penalty no longer dominates epsilon at this endpoint.
    print("tau", t, "lambda", lam, "first flux power", 3-t, "epsilon/h power", 2-t,
          "bare Hessian squared power", 3-3*t)
    # Saturate the max allowed in (3051), with many but not all equal contributions.
    # One exceptional amplitude sqrt(ell) would violate the separate max at this tau.
    assert 2*t-3 > 0 and Q(3, 2)-t < 0
    assert (3-2*t)+Q(12, 5)*t-Q(9, 5)*t == 3-Q(7, 5)*t > 0
    print("aggregate alone permits amplitude/rho power", Q(3, 2)-t,
          "sum of gradient 12/5 powers with max", 3-Q(7, 5)*t)


def current():
    # Verify (3068) with independent spacetime jets, including all coefficient terms.
    X = s.symbols("t x y z")
    v = s.Matrix(X)
    P = s.Matrix([[1, 2, -1, 3], [2, -4, 1, 0], [-1, 1, -2, 1], [3, 0, 1, -3]])
    for i in range(4):
        for j in range(i, 4):
            if i+j:
                P[i, j] += sum(((j+2)*k+i-1)*a for k, a in enumerate(X))
                P[j, i] = P[i, j]
    origin = dict.fromkeys(X, 0)

    def at(f):
        return f.subs(origin)

    def grad(f):
        return s.Matrix([s.diff(f, a) for a in X])

    def div(f):
        return sum(s.diff(g, a) for g, a in zip(f, X))

    u = 3+2*X[0]-X[1]+4*X[2]+X[3]+sum(v)**2+X[0]*X[3]+2*X[1]*X[2]
    mean = 1+5*X[0]
    V = u-mean
    q = 2+3*X[0]+4*X[1]+5*X[2]+7*X[3]+sum(v)**2
    Y = s.Matrix([1, 2, -1, 5])+s.Matrix(4, 4, range(1, 17))*v
    H = Y.dot(grad(u))+q*V
    U = grad(u).dot(P*grad(u))
    q_sp = grad(q)
    q_sp[0] = 0
    J = P*grad(u)*H-Y*U/2-P*q_sp*V**2/2
    lhs = at(sum(P[i, j]*s.diff(u, X[i], X[j]) for i in range(4) for j in range(4))*H)
    basic = (div(J)-(P*grad(u)).dot(Y.jacobian(v).T*grad(u))
             +(div(Y)/2-q)*U+div(P*q_sp)*V**2/2)
    dp = s.Matrix([div(P[:, i]) for i in range(4)])
    R = [-dp.dot(grad(u))*H,
         sum(Y[i]*grad(u).dot(P.diff(a)*grad(u))/2 for i, a in enumerate(X)),
         -(P*grad(u))[0]*(q.diff(X[0])*V-q*mean.diff(X[0])),
         -(P*q_sp)[0]*V*mean.diff(X[0])]
    assert lhs == at(basic)+sum(map(at, R))
    assert all(at(r) for r in R)
    print("variable current, both sides", lhs, "four nonzero corrections", *map(at, R))


def radial():
    # Non-diagonal A and a shift. Check equality of quadratic forms, not just a sign.
    S = s.Matrix([[2, 1, 0], [1, 3, 0], [0, 0, 2]])
    a = S*S
    c = s.Matrix([1, -2, 1])/4
    b = a*c
    P = s.diag(s.Integer(1), -a)
    P[0, 1:] = -b.T
    P[1:, 0] = -b
    beta = 1+b.dot(c)
    x = s.Matrix(s.symbols("x y z"))
    R = s.sqrt(x.dot(a.inv()*x))
    eps, rho, lam = s.Rational(1, 17), s.Integer(1), s.Rational(1, 20)
    f = eps*(1-lam*rho/R)
    q = f/R
    F = f*x/R
    Y = s.Matrix([c.dot(F), *F])
    J = s.zeros(4)
    J[:, 1:] = Y.jacobian(x)
    qgrad = s.Matrix([q.diff(xi) for xi in x])
    lap = (a*qgrad.jacobian(x)).trace()
    D = S*c.row_join(s.eye(3))
    for n in [s.Matrix([1, 0, 0]), s.Matrix([0, 3, 4])/5, s.Matrix([2, -2, 1])/3]:
        p = dict(zip(x, S*n))
        fp = eps*lam*rho
        assert R.subs(p) == 1 and -lap.subs(p)/2 == eps*lam*rho
        assert (x.dot(a*qgrad)).subs(p) < 0
        J0 = J.subs(p)
        B = -(J0*P+P*J0.T)/2+(J0.trace()/2-q.subs(p))*P
        C = (fp*(s.diag(beta, 0, 0, 0)+D.T*n*n.T*D)/2
             +(f.subs(p)-fp/2)*D.T*(s.eye(3)-n*n.T)*D)
        assert B == C and all(C[:j, :j].det() > 0 for j in range(1, 5))
        J0[0, :] = s.zeros(1, 4)
        wrong = -(J0*P+P*J0.T)/2+(J0.trace()/2-q.subs(p))*P
        assert wrong != C
    print("radial identity on three axes, all four minors positive, dropping Y^0 fails")


def transferred():
    # Test the two integrations for a vector with a coupled time-dependent metric.
    t, x, y = s.symbols("t x y")
    g = s.Matrix([1+t*x+t*t*y+x*x+t**3*y, 2+x*y+t*y**2+t**2*x+t**3*x*y])
    w, u = g.diff(t), g.diff(t, 2)
    ut = u.diff(t)
    a = s.Matrix([[3+g[0]**2, g[0]*g[1]], [g[0]*g[1], 5+g[1]**2]])
    p = {t: 1, x: 2, y: 3}
    value = lambda z: z.subs(p)
    lhs = rhs = flux = edge = 0
    for i, xi in enumerate((x, y)):
        for j, xj in enumerate((x, y)):
            for coeff, field in [(a[i, j].diff(t, 2), g), (2*a[i, j].diff(t), w)]:
                L = coeff*field.diff(xj)
                lhs += value(ut.dot(coeff*field.diff(xi, xj)))
                flux += value(ut.dot(L).diff(xi))
                edge -= value(u.diff(xi).dot(L).diff(t))
                rhs += value(u.diff(xi).dot(L.diff(t))-ut.dot(coeff.diff(xi)*field.diff(xj)))
    assert lhs == rhs+flux+edge and flux and edge
    B = s.Matrix([[g[0], t], [t, g[1]]])
    z = w.diff(x)
    D2 = s.Matrix([z.dot(B*z), z.dot(z)])
    result = u.dot(D2).diff(t)-u.dot(s.Matrix([z.dot(B.diff(t)*z), 0]))
    cross = 2*u.dot(s.Matrix([u.diff(x).dot(B*z), u.diff(x).dot(z)]))
    assert value(ut.dot(D2)) == value(result-cross) and value(cross)
    print("double transfer", lhs, "volume, divergence, time edge", rhs, flux, edge,
          "quadratic correction", value(cross))


def signals():
    h, v, w, x = s.symbols("h v w x")
    diff = ((1+2*h)*(v-w)**2-(1-2*h)*(v+w)**2)/4
    assert s.expand(diff+v*w-h*(v*v+w*w)) == 0
    bump = x**4*(1-x)**4
    work = s.integrate(bump.diff(x)**2, (x, 0, 1))
    assert work > 0 and s.integrate(bump.diff(x)*bump, (x, 0, 1)) == 0
    print("retarded and advanced fluxes divided by 4 pi", work, -work)


if __name__ == "__main__":
    powers()
    current()
    radial()
    transferred()
    signals()
