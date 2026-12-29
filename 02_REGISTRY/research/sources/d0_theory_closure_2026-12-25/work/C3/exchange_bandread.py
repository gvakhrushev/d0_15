"""Exact tests for (3522), (3528)-(3529), (3534)-(3536), (3546), (3550)."""

from fractions import Fraction as F

import sympy as s


def timelike():
    a = s.Matrix([[2, 1, 0], [1, 3, 1], [0, 1, 4]]) / 4
    b = s.Matrix([1, -1, 2]) / 5
    n = s.Matrix([2, 3, 6]) / 7
    p = s.Matrix([[1]]).row_join(-b.T).col_join((-b).row_join(-a))
    y = s.Matrix([-4, *n])
    assert n.dot(n) == 1 and (y.T*p.inv()*y)[0] > 0
    q = -p + 2*y*y.T
    minors = [q[:k, :k].det() for k in range(1, 5)]
    assert all(d > 0 for d in minors)
    # Null direction if the speed is chosen on the cone instead.
    z = s.Matrix([1, *n])
    p0 = s.diag(1, -1, -1, -1)
    assert (z.T*p0*z)[0] == 0 and s.Matrix([-1, *n]).dot(z) == 0
    print("tilted cone: positive minors", len(minors), "null-speed failure witnessed")
    return a, b, n


def ricci(jet, inv):
    # Metric is identical at the evaluation points, its jets are not.
    ids = range(4)
    d, dd = jet
    dinv = [-inv*d[i]*inv for i in ids]
    gamma = s.MutableDenseNDimArray.zeros(4, 4, 4)
    dg = s.MutableDenseNDimArray.zeros(4, 4, 4, 4)
    for i in ids:
        for j in ids:
            l = s.Matrix([d[i][j, m]+d[j][i, m]-d[m][i, j] for m in ids])/2
            for k in ids:
                gamma[k, i, j] = inv.row(k).dot(l)
            for t in ids:
                dl = s.Matrix([dd[t][i][j, m]+dd[t][j][i, m]-dd[t][m][i, j]
                               for m in ids])/2
                dx = dinv[t]*l + inv*dl
                for k in ids:
                    dg[t, k, i, j] = dx[k]
    gauge = [sum(inv[i, j]*gamma[k, i, j] for i in ids for j in ids) for k in ids]
    curvature = [
        sum(dg[k, k, i, j]-dg[j, k, i, k] for k in ids) +
        sum(gamma[k, k, m]*gamma[m, i, j]-gamma[k, j, m]*gamma[m, i, k]
            for k in ids for m in ids) for i in ids for j in ids]
    return s.Matrix(gauge + curvature)


def rays(a, b, n):
    # Compute derivatives in the original Cartesian coordinates, then sample
    # the SAME (v,n) on four radii. The jets include mixed v/angle terms.
    t, x, y, z = coords = s.symbols("t x y z", real=True)
    r = s.sqrt(x*x + y*y + z*z)
    v = t + 4*r
    ang = x*y/r**2 + z/r
    base = s.Matrix([[-3, 1, 0, 0], [1, 4, 1, 0], [0, 1, 5, 1], [0, 0, 1, 6]])
    assert base.inv()[0, 0] < 0 and base[0, 0] < 0
    coeff = [s.Matrix(4, 4, lambda i, j: ((i+j+2)*(1+i*j+k) % 11-5)/s.Integer(7))
             for k in range(4)]
    polys = [ang, v, v**2, v*ang]
    jets = [(s.Matrix([f.diff(c) for c in coords]), s.hessian(f, coords))
            for f in polys]
    inv = (base+coeff[0]*(n[0]*n[1]+n[2])).inv()
    ids = range(4)

    def sample(radius, freeze):
        point = dict(zip(coords, [-4*radius, *list(radius*n)]))
        cs = coeff[:1] if freeze else coeff
        grad = [j[0].subs(point) for j in jets]
        hess = [j[1].subs(point) for j in jets]
        d = [sum((u*p[i] for u, p in zip(cs, grad)), s.zeros(4)) for i in ids]
        dd = [[sum((u*p[i, j] for u, p in zip(cs, hess)), s.zeros(4))
               for j in ids] for i in ids]
        assert sum((d[k]*q for k, q in enumerate([-4, *n])), s.zeros(4)) == s.zeros(4)
        return ricci((d, dd), inv)

    rr = [2, 3, 5, 7]
    vs = [sample(k, False) for k in rr]
    mat = s.Matrix([[1, 1/s.Integer(k), 1/s.Integer(k)**2] for k in rr[:3]])
    c = mat.inv()*s.Matrix.hstack(*vs[:3]).T
    assert s.Matrix([[1, s.Rational(1, 7), s.Rational(1, 49)]])*c == vs[3].T
    frozen = sample(1, True)
    assert c[2, :4] == s.zeros(1, 4)
    assert c[1, :4] == frozen[:4, :].T and c[2, 4:] == frozen[4:, :].T
    assert any(c[1, :4]) and any(c[2, 4:])
    # Cross derivatives with the shift enter the constant term only.
    p = s.Matrix([[1]]).row_join(-b.T).col_join((-b).row_join(-a))
    f = 3*v+v**2
    hf = s.hessian(f, coords)
    q = (s.Matrix([1, *list(4*n)]).T*p*s.Matrix([1, *list(4*n)]))[0]
    lin = -12*(a.trace()-n.dot(a*n))
    for k in rr:
        point = dict(zip(coords, [-4*k, *list(k*n)]))
        assert (p*hf.subs(point)).trace() == 2*q + lin/k
    assert lin < 0
    print("Cartesian jets: gauge 4 Ricci 16 radii", rr, "radial coefficient", lin)


def intervals():
    x = s.symbols("x")
    for j in range(3):
        assert sum(w*(-k)**j for k, w in enumerate([6, -8, 3], 1)) == 1
    for m in range(1, 8):
        q = (x**m-1)*(1+2*x)
        lhs = s.integrate(q*q, (x, 0, 1))
        rhs = s.integrate(x**2*q.diff(x)**2, (x, 0, 1))
        assert lhs == s.integrate(-2*x*q*q.diff(x), (x, 0, 1)) <= 4*rhs
    n = 14
    a = s.Matrix(n, n, lambda i, j: 1 if abs(i-j) <= 1 else 0)/10
    r = (s.eye(n)-a).inv()
    for i in range(n):
        for j in range(n):
            assert 0 <= r[i, j] <= s.Rational(3, 10)**abs(i-j)*s.Rational(10, 7)
    print("extension jets 3 Hardy polynomials 7 resolvent entries", n*n)


def scales():
    # Force one node to carry all the high norm. Unit-length time windows
    # are in tau, not physical time. No uniform pointwise E_i is assumed.
    for m in range(2, 13):
        rho = F(1, m**6)
        ell = rho**2
        e, k = 1/rho, 1+m**4
        assert ell*e**2 == 1 and ell*k*k+(1-ell) <= 3
        assert rho*k <= F(2, m**2)
        assert F(1, m**3)*e <= k
        assert rho*(rho**2*e**2/rho) == rho**2*e**2
        assert rho**6*e**2/rho == rho**3
    print("single-node high budget: 11 exact scales, max E=1/rho")


def pulse():
    t, r, a, lam, ell = s.symbols("t r a lambda ell", positive=True)
    for sign in (1, -1):
        w = (t-sign*a*r)/ell
        f = ell**3 * s.exp(-w*w)/(a*r)
        u = f.diff(t, 2)
        val = u.diff(r) - lam*u.diff(t)
        assert s.simplify(val+(lam+sign*a)*u.diff(t)+u/r) == 0
    rho = s.symbols("rho", positive=True)
    val = s.integrate((lam+a)**2/(a*r)**2*ell*r*r, (r, rho, 12*rho))
    assert s.simplify(val.subs(ell, rho**2)/rho**3 - 11*(1+lam/a)**2) == 0
    assert s.integrate((1/r)**2*r**2, (r, 2*rho, 3*rho)) == rho
    print("two pulse signs with 1/r term, annular factor 11*(1+lambda/a)^2")


if __name__ == "__main__":
    rays(*timelike())
    intervals()
    scales()
    pulse()
