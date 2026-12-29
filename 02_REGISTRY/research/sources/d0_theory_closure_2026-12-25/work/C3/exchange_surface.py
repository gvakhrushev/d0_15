"""Algebra for a boundary estimate using just the field values."""

from fractions import Fraction as Q

import sympy as sp


def rellich():
    x, y, t = sp.symbols("x y t")
    coords = (t, x, y)
    q = 2*x**3+t*x*y+y**2*t-t**3
    a = sp.Matrix([[3+x, 1+y*t], [1+y*t, 4+t]])
    b = sp.Matrix([x-t, 2*y+x])
    P = sp.Matrix([[1, -b[0], -b[1]],
                   [-b[0], -a[0, 0], -a[0, 1]],
                   [-b[1], -a[1, 0], -a[1, 1]]])
    X = sp.Matrix([0, x**2-y, x*y+t])
    V = sp.Matrix([q.diff(z) for z in coords])
    Pq = sum(P[i, j]*q.diff(coords[i], coords[j]) for i in range(3) for j in range(3))
    current = P*V*X.dot(V)-X*V.dot(P*V)/2
    div = lambda v: sum(v[i].diff(z) for i, z in enumerate(coords))
    dP = sp.Matrix([sum(P[i, j].diff(z) for i, z in enumerate(coords)) for j in range(3)])
    rem = (dP.dot(V)*X.dot(V)-div(X)*V.dot(P*V)/2
           +sum((P*V)[i]*X.diff(z).dot(V)-X[i]*V.dot(P.diff(z)*V)/2
                for i, z in enumerate(coords)))
    assert sp.expand(div(current)-Pq*X.dot(V)-rem) == 0

    n = sp.Matrix([Q(3, 5), Q(4, 5)])
    N = sp.Matrix([0, *n])
    p = N.dot(V)
    T = sp.Matrix([V[1], V[2]])-p*n
    flux = -N.dot(P*V*p-N*V.dot(P*V)/2)
    expected = n.dot(a*n)*p**2/2+V[0]**2/2-V[0]*b.dot(T)-T.dot(a*T)/2
    assert sp.expand(flux-expected) == 0
    assert sp.expand(-flux-expected) != 0
    assert sp.expand(flux-expected-V[0]*b.dot(T)) != 0
    print("4112/4113: variable symbol identity, outward normal and shift controls")


def test_work():
    x, t = sp.symbols("x t")
    psi = x*t+x**3+2
    v = t**2+x+t*x
    flow = t*x**2+x**3+1
    source = v.diff(t)-flow.diff(x)
    bulk = psi.diff(x)*flow-psi.diff(t)*v-psi*source
    assert sp.expand((psi*flow).diff(x)-(psi*v).diff(t)-bulk) == 0
    assert sp.expand((psi*flow).diff(x)-(psi*v).diff(t)-bulk-2*psi*source) != 0
    print("4118: bulk extension, time endpoints and sign of source")


def lags():
    f, x, r = sp.symbols("f x r")
    g = f+x**4-2*x**2+3*x
    d = lambda y, a: y-y.subs(x, x-a)
    assert sp.expand(2*d(g, r)-d(g, 2*r)-d(d(g, r), r)) == 0
    assert Q(2, 3)+Q(1, 3)*Q(5, 2) == Q(3, 2)
    assert -Q(3, 2)+Q(2, 3) == -Q(5, 6) > -1
    assert 2*Q(3, 2)-3 == 0
    for j in range(1, 41):
        alpha = Q(1, 2)+Q(j, 240)
        k = (alpha-Q(1, 4)+Q(1, 2))/2
        assert Q(1, 2) < alpha <= Q(2, 3)
        assert alpha-Q(1, 4) < k < Q(1, 2)
        assert Q(1, 2)-k > 0
        assert (1-2*Q(1, 100))*(1+k-alpha) > Q(3, 4)
    margin = lambda e: (1-2*e)*(1+Q(2, 5)-Q(3, 5))-Q(3, 4)
    assert margin(Q(1, 32)) == 0 and margin(Q(1, 33)) > 0
    assert margin(Q(1, 31)) < 0
    print("4100/4106/4124: halving, 40 exponents, early cutoff 1/32 for (3/5,2/5)")


if __name__ == "__main__":
    rellich()
    test_work()
    lags()
