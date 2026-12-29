"""Local algebra only. These checks do not prove existence of a causal slab."""

import sympy as sp


def cone_kernels():
    x, y, z = coord = sp.symbols("x y z", real=True)
    u = sp.Matrix(coord)
    r = sp.sqrt(u.dot(u))
    n = u/r
    # A general angular factor exercises the degree-zero derivatives.
    w = sp.Function("w")(x/z, y/z)

    def div(a):
        return sp.Matrix([sum(a[i, j].diff(coord[j]) for j in range(3))
                          for i in range(3)]).applyfunc(sp.simplify)

    d = div(n*n.T*w/r)
    assert (d-w*n/r**2).applyfunc(sp.simplify) == sp.zeros(3, 1)
    assert div(n*n.T*w/r**2) == sp.zeros(3, 1)
    assert sp.simplify(sum(d[i].diff(coord[i]) for i in range(3))) == 0
    # Moment normalization on a sample spherical cap. Angular integration
    # uses dOmega=dphi*dt, t=n.z. A nonsmooth test weight is used here only.
    t = sp.Symbol("t")
    omega = (t-sp.Rational(1, 2))**3
    def avg(a):
        return sp.integrate(a*omega, (t, sp.Rational(1, 2), 1))/sp.integrate(
            omega, (t, sp.Rational(1, 2), 1))
    m = sp.diag(avg((1-t**2)/2), avg((1-t**2)/2), avg(t*t))
    assert m.is_positive_definite and m*m.inv() == sp.eye(3)
    print("Exterior kernels: both divergence identities, normalized angular moment", list(m.diagonal()))


def shift():
    # Verify all linear terms by differentiating the 4D superpotential
    # at the flat metric, including the time and shift derivatives.
    g = sp.diag(-1, 1, 1, 1)
    d = [sp.Matrix(4, 4, lambda i, j: sp.Symbol(f"d{k}{min(i,j)}{max(i,j)}"))
         for k in range(4)]
    da = [-g@z@g for z in d]

    def entry(i, a, b):
        h = g[0, a]*g[i, b]-g[0, b]*g[i, a]
        u = da[b]
        return ((g@d[b]).trace()*h+u[0, a]*g[i, b]+g[0, a]*u[i, b]
                -u[0, b]*g[i, a]-g[0, b]*u[i, a])

    axes = range(1, 4)
    form = sp.Matrix(3, 3, lambda i, j: (d[0][1+i, 1+j]
             -d[i+1][0, j+1]-d[j+1][0, i+1])/2)
    for i in axes:
        raw = [sum(entry(i, a, b) for b in range(4)) for a in range(4)]
        assert sp.expand(raw[0]-sum(d[j][i, j]-d[i][j, j] for j in axes)) == 0
        for a in axes:
            adm = -2*(form[i-1, a-1]-int(i == a)*form.trace())
            curl = int(i == a)*sum(d[j][0, j] for j in axes)-d[a][0, i]
            assert sp.expand(raw[a]-adm-curl) == 0
    print("ADM vs LL: 12 symbolic spatial flux components, determinant and shift included.")


def cut():
    # Initial stereographic sphere bound and transverse area with a
    # longitudinal direction of size O(epsilon), not set to zero.
    r, m, a = sp.symbols("r m a", positive=True)
    assert sp.expand(r*(a+m/(2*r))**2-2*m*a-r*(a-m/(2*r))**2) == 0
    b, c, u, v, w, e = sp.symbols("b c u v w epsilon", real=True)
    q = sp.Matrix([[u, v], [v, w]])
    h = sp.Matrix([b, c])
    G = sp.Matrix([[a*e, b*e, c*e], [b*e, u, v], [c*e, v, w]])
    assert sp.simplify(G.inv()[1:, 1:].det()*(q-e*h*h.T/a).det()-1) == 0
    assert sp.expand(G.det()-a*e*(q-e*h*h.T/a).det()) == 0
    # Cross terms of order sqrt(epsilon) would NOT imply convergence.
    bad = sp.Matrix([[e**2, e/2, 0], [e/2, 1, 0], [0, 0, 1]])
    assert sp.simplify(bad.inv()[1:, 1:].det()) == sp.Rational(4, 3)
    print("Area: initial square and Schur complement. Squared projection with larger cross terms = 4/3.")


if __name__ == "__main__":
    cone_kernels()
    shift()
    cut()
