"""Exact, local algebra checks. Work with 16*pi times S and the LL term."""

from itertools import product
from random import Random

import sympy as sp


ix = range(4)
pairs = list(product(ix, repeat=2))
Z = sp.zeros(4)
blank = [[Z]*4 for _ in ix]


def connection(a, dg):
    """Matrices C[k][i,j] = Gamma^i_kj, a=g^{-1}."""
    return [a*sp.Matrix(4, 4, lambda l, j: dg[k][l, j]+dg[j][l, k]-dg[l][k, j])/2
            for k in ix]


def tensors(g, dg, dd=blank):
    """Differentiate -det(g) times two inverse metrics, and compute Ricci separately."""
    a, det = g.inv(), -g.det()
    da = [-a@d@a for d in dg]
    tr = [(a@d).trace() for d in dg]
    sup = sp.zeros(4)
    ric = sp.zeros(4)
    c = connection(a, dg)
    for p in ix:
        dc = [u+v for u, v in zip(connection(da[p], dg), connection(a, dd[p]))]
        for q in ix:
            for j in ix:
                ric[j, q] += dc[q][p, j]
                ric[j, p] -= dc[q][q, j]
                ric[j, q] += (c[p]@c[q]-c[q]@c[p])[p, j]
            dd_a = -da[p]@dg[q]@a-a@dd[p][q]@a-a@dg[q]@da[p]
            ddt = tr[p]*tr[q]+(da[p]@dg[q]+a@dd[p][q]).trace()

            def wedge(x, y):
                return x*y[p, q]-x[:, q]*y[p, :]

            sup += (ddt*wedge(a, a)
                    + tr[p]*(wedge(da[q], a)+wedge(a, da[q]))
                    + tr[q]*(wedge(da[p], a)+wedge(a, da[p]))
                    + wedge(dd_a, a)+wedge(a, dd_a)
                    + wedge(da[p], da[q])+wedge(da[q], da[p]))
    assert ric == ric.T and sup == sup.T
    einstein = a@ric@a-a*(a@ric).trace()/2
    return det*sup, det*(sup-2*einstein)


def time_symmetric():
    p, b, c, d = sp.symbols("p b c d", positive=True)
    g = sp.diag(-p**-4, p**4, p**4, p**4)
    v = sp.Matrix([b, c, d])
    _, ll = tensors(g, [Z]+[g.diff(p)*x for x in v])
    assert sp.expand(ll[0, 0]+56*p**6*v.dot(v)) == 0
    assert ll[0, 1:] == sp.zeros(1, 3)
    target = 8/p**2*(2*v*v.T-sp.eye(3)*v.dot(v))
    assert (ll[1:, 1:]-target).applyfunc(sp.expand) == sp.zeros(3)
    print("Symbolic LL flux, arbitrary psi and grad(psi): all components agree.")


def moving_frame():
    """Test (12) with zero remainder for an actual second jet of coordinates."""
    rng = Random(498)

    def sym():
        x = sp.Matrix(4, 4, lambda i, j: rng.randrange(-2, 3))
        return x+x.T

    g = sp.Matrix([[-2, 1, 0, 0], [1, 2, 1, 0], [0, 1, 2, 1], [0, 0, 1, 2]])
    dg = [sym() for _ in ix]
    dd = [[None]*4 for _ in ix]
    for i, j in pairs:
        if i <= j:
            dd[i][j] = dd[j][i] = sym()
    sup, ll = tensors(g, dg, dd)
    assert ll == tensors(g, dg)[1] and sup != tensors(g, dg)[0]
    y = [sym() for _ in ix]
    c = [sp.Matrix(4, 4, lambda i, j: y[i][k, j]) for k in ix]
    d = [dg[k]-g@c[k]-c[k].T@g for k in ix]
    l_new = tensors(g, d)[1]
    covariant_sup = sup+l_new-ll

    def derivative(p, val, q, dq):
        # Freezing the metric by a linear change of basis, then polarizing
        # the quadratic LL form. No derivatives of an inverse are estimated.
        b = g.inv()@dg[p]/2
        v = [dq[k]-b.T@q[k]-q[k]@b-sum((b[l, k]*q[l] for l in ix), Z)
             for k in ix]
        plus = tensors(g, [x+u for x, u in zip(q, v)])[1]
        minus = tensors(g, [x-u for x, u in zip(q, v)])[1]
        return 2*b.trace()*val-b@val-val@b.T+(plus-minus)/2

    div = sp.zeros(1, 4)
    rhs = sp.zeros(1, 4)
    trace_term = sp.zeros(1, 4)
    for p in ix:
        dq = []
        for k in ix:
            # Lambda = (Dy)^{-1} d(Dy) for a quadratic coordinate map.
            dc = -c[p]@c[k]
            t = dg[p]@c[k]+g@dc
            dq.append(dd[p][k]-t-t.T)
        div += (derivative(p, l_new, d, dq)-derivative(p, ll, dg, dd[p]))[p, :]
        trace_term += c[p].trace()*covariant_sup[p, :]
        rhs -= covariant_sup[p, :]@c[p].T
    assert div == rhs+trace_term and div != rhs
    print("Exact rational check of (7), (12): equality. Dropping determinant term fails.")


def cross_flux():
    rng = Random(19)
    for _ in range(32):
        def column():
            return sp.Matrix([rng.randrange(-5, 6) for _ in ix])
        q, v, c, n = (column() for _ in range(4))
        b = sp.Matrix(4, 4, lambda i, j: rng.randrange(-4, 5))
        a = b+b.T

        def flux(x):
            return n.dot(a*x)*v.dot(x)-n.dot(v)*x.dot(a*x)/2
        linear = flux(q+c)-flux(c)-flux(q)
        ans = v.dot(c)*n.dot(a*q)+(a*c).dot((n*q.T-q*n.T)@v)
        assert linear == ans
    print("Moving-surface cross term (21): 32 exact rational tests.")


if __name__ == "__main__":
    time_symmetric()
    moving_frame()
    cross_flux()
