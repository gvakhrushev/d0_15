"""Exact identities and finite scale tests for (4335)-(4376), not a spacetime evolution."""

from fractions import Fraction as F

import sympy as sp


def integrate(p, x, lo=0, hi=1):
    f = sp.Poly(p, x).integrate().as_expr()
    return sp.expand(f.subs(x, hi)-f.subs(x, lo))


def flux_twice():
    # One spatial derivative, two independent travelling polynomials.
    # Compute one flux as a divergence, then as three time primitives.
    t, x, u = sp.symbols("t x u")
    v = (x+t)**3 + (x-t)**2 + 2*(x-t)**4
    k = (x-2*t)**2 + x*t + 3
    a = (1-x*x)**3
    avg = lambda p: integrate(p, x, -1, 1)
    assert sp.expand(v.diff(t, 2)-v.diff(x, 2)) == 0
    G, K = avg(a*v)/avg(a), avg(a*k)/avg(a)
    P = k*v.diff(x)+v.diff(t)
    flux = -avg(a*P.diff(t))
    # Space derivative moved, temporal part and product-rule remainder.
    f0 = -avg(a.diff(x, 2)*(v-G))
    f1 = avg(a.diff(x)*k*v.diff(t))
    err = avg(a*(k.diff(x)*v.diff(t)-k.diff(t)*v.diff(x)))
    assert sp.expand(flux-f0-f1-err) == 0
    V1 = avg(a.diff(x)*K*(v-G))
    V2 = -avg(a*(k-K)*v.diff(x))
    V3 = -avg(a*v.diff(t))
    assert sp.expand((V1+V2+V3).diff(t)-flux) == 0
    beta = 30*u**2*(1-u)**2
    assert integrate(beta, u) == 1 and beta.subs(u, 0) == beta.subs(u, 1) == 0
    assert err != 0 and f1 != 0 and V2 != 0
    count = 0
    for R in [sp.Rational(2, 5), sp.Rational(7, 19)]:
        mean = lambda p, w=beta: integrate(w*p.subs(t, t+R*u), u)
        er = f1+err
        pieces = [er-mean(er), f0-mean(f0), mean(V1.diff(t)),
                  -mean(V2, beta.diff(u))/R, -mean(V3, beta.diff(u))/R]
        assert sp.expand(sum(pieces)-flux) == 0
        for omit in pieces:
            assert sp.expand(sum(pieces)-omit-flux) != 0
            count += 1
        assert sp.expand(sum(pieces)+(R-1)*(pieces[-1]+pieces[-2])-flux) != 0
    print("4353-4360: two flux decompositions, 2 kernel widths,",
          count, "omitted terms detected")


def projection():
    # Time direction has unit tangent e0/N, the normal is (1,-beta)/L.
    q = sp.Integer(17)
    for i in range(1, 6):
        C = sp.Matrix([[3, 1, 0], [1, 2, 1], [0, 1, 4]])
        b = sp.Matrix([i, 1-i, -2])
        b0 = C*b
        n2 = 4+i
        l2 = n2+b.dot(b0)
        G = sp.Matrix([[-n2]]).row_join(b0.T).col_join(b0.row_join(C))
        assert G.inv()[0, 0] == -1/l2
        residual = sp.Matrix([2*i, -1, 1])
        Q = sp.Matrix([q]).col_join(-q*b0/n2+residual)
        X = sp.Matrix([1]).col_join(-b)/sp.sqrt(l2)
        assert (X.dot(G*X)).simplify() == -1
        assert all(X.dot(G[:, a]) == 0 for a in range(1, 4))
        rhs = sp.sqrt(l2)*q/n2-b.dot(residual)/sp.sqrt(l2)
        assert sp.simplify(X.dot(Q)-rhs) == 0
        assert sp.simplify(X.dot(Q)-q/sp.sqrt(n2)) != 0
    print("4358/4368: 5 nonzero shifts, four charges, normal projection")


def spikes():
    # Fubini and Cauchy in (4345), (4349). No bound on the tallest spike.
    for n in (25, 49, 121, 289):
        k = [F((i % 3)+1, 8) for i in range(n)]
        k[n//2] = F(3*n, 7)
        for m in (1, 2, 5):
            r, dt = F(m, n), F(1, n)
            norm2 = dt*sum(v*v for v in k)
            windows = [dt*sum(v*v for v in k[j:j+2*m]) for j in range(n-2*m+1)]
            assert dt*sum(windows) <= 2*r*norm2
            # Check the mixed term with a second sequence on the shorter domain.
            mu = [v*((j % 5)+1)/4 for j, v in enumerate(k[:len(windows)])]
            mixed_square_bound = r**3*dt*sum(windows)*dt*sum(v*v for v in mu)
            assert mixed_square_bound <= 4*r**4*norm2**2
            assert dt*sum(windows) > r*norm2
    print("4345/4349: 12 finite window sums with spikes, factor 2 needed")


def powers():
    for tau in (F(1501, 1000), F(7, 4), F(2), F(2999, 1000)):
        # r=h^tau. Initial, window, filled volume and cell comparison prices.
        assert min(3-tau, 2*tau-3, 3*tau-3, (3-tau)/2) > 0
        assert 3*tau-3 > F(3, 2)
    assert 2*F(3, 2)-3 == 0 and 3-F(3) == 0
    for j in (2, 7, 19):
        s = F(1, j**60)
        ell = s*s
        r, m, a2 = s/j, j**12, s/j**8
        assert a2*j**4/(s*m) == F(1, j**16)
        assert r*a2*j**4/ell == F(1, j**5)
        assert m*a2/s == j**4
        assert r*(s+ell/r)**2/ell < F(1, j**5)
    print("4335/4364/4376: endpoints excluded, speed j^-16, product budget j^-5, X^2 >= c j^4")


if __name__ == "__main__":
    flux_twice()
    projection()
    spikes()
    powers()
