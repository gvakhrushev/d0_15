"""Signs and finite identities for the spacelike inner tube, not an evolution."""

from itertools import product

import numpy as np
import sympy as s

from exchange_cartan import EPS, ETA, W, boost_components, table


def bel():
    # Use p=2*l to keep all 100 polarizations integral, g(l,n)=-1.
    p = np.array([1, 1, 0, 0])
    n = np.array([1, -1, 0, 0])
    other = np.einsum("abij,i,j,nijcd->nabcd", EPS, ETA, ETA, W)//2

    def q(a, b, c, d):
        def term(data):
            left = np.einsum("a,c,nabcd->nbd", a, c, data)
            right = np.einsum("a,c,nabcd->nbd", b, d, data)
            return np.einsum("nbd,mbd,b,d->nm", left, right, ETA, ETA)
        return term(W)+term(other)

    x = np.einsum("a,c,nabcd->nbd", p, p, W)
    alpha = x[:, 2:, 2:]
    beta = np.einsum("a,nad->nd", n, x)[:, 2:]
    sec, mag = W[:, 2, 3, 2, 3], W[:, 2, 3, 0, 1]
    assert np.array_equal(q(p, p, p, p), 2*np.einsum("nab,mab->nm", alpha, alpha))
    assert np.array_equal(q(p, p, p, n), beta@beta.T)
    assert np.array_equal(q(p, p, n, n), 4*(np.outer(sec, sec)+np.outer(mag, mag)))
    print("Q on llll, llln, llnn: 2|alpha|^2, 2|beta|^2, sec^2+mag^2")


def pullback():
    t = s.Symbol("t")
    out = boost_components(t, table(t, (1-t*t)/(2*t), 3+t**-2))
    rows = s.eye(3)
    u, e2, e3 = [rows.row(i) for i in range(3)]
    co = [u/2, u/2, e2, e3]
    # d is the difference of radial slopes, a,b its two angular derivatives.
    d, a, b, x, y, z, k, v, w = s.symbols("d a b x y z k v w")
    q = [s.Matrix(1, 3, s.symbols(f"q{i}_0:3")) for i in range(10)]
    q[0] = -s.Matrix([[k, v, w]])
    q[6], q[7] = -d*u, d*u
    q[3] = -q[1]+2*a*u-2*x*e2-2*y*e3
    q[4] = -q[2]+2*b*u-2*y*e2-2*z*e3
    flux = sum(value.subs(t, 0)*s.Matrix.vstack(co[p], q[i], q[j]).det()
               for (i, j, p), value in out.items())
    tr_h = q[8][1]+q[9][2]
    tr_minus = (q[1]-q[3])[1]+(q[2]-q[4])[2]
    incoming_trace = tr_h-tr_minus
    expected = (k*(x+z)+2*(x*z-y*y)+v*a+w*b+q[5][1]*b-q[5][2]*a
                +d*(incoming_trace/2-tr_h))
    assert s.expand(flux-expected) == 0
    assert s.expand(flux-expected+d*tr_h) != 0
    print("tilted tube pullback exact; leaving out the area term fails")


def harmonics():
    # ν=l(l+1). Scalar, gradient, trace-free Hessian and odd sectors.
    nu, w, d, k, Z, S, K, y, alpha = s.symbols("nu w d k Z S K y alpha")
    z = (1+nu)*w
    norm = nu*(nu-2)/2
    wp = d+w/2
    sp = S/2-d-alpha
    zp = k+d+z/2+(nu-2)*S/2
    yp = 2*k-y/2-nu*Z+2*z+2*d-K
    kp = norm*S+(nu/2-1)*z+(nu-2)*d
    C = k*z+z**2/2-norm*S*S+nu*Z*d+d*(K+y/2)
    edge = nu*Z*w+w*(K+y/2)-nu*w**2+w**2/2
    dt = sum(edge.diff(v)*vp for v, vp in [(Z, zp), (w, wp), (K, kp), (y, yp)])
    assert s.expand(C+norm*(S+w)**2-dt) == 0
    assert s.expand(sp+wp-(S+w)/2+alpha) == 0
    assert s.expand(C+norm*S**2-dt) != 0
    for low in (0, 2):
        assert s.expand((C-dt).subs(nu, low)) == 0
    # An odd tensor does not pair with any scalar Hessian.
    assert s.expand(2*(S/2-alpha)**2+2*alpha*S-S**2/2-2*alpha**2) == 0
    print("all nu: boundary difference is a time derivative, including l=0,1")
    print("the uncorrected shear leaves a nonzero remainder")


def displaced_sphere():
    # Independent check from an angular graph in unperturbed Schwarzschild.
    # Unit horizon radius. Work modulo epsilon^2 using first jets of the embedding.
    V, r, x, phi, e = s.symbols("V r x phi eps", real=True)
    # x=cos(theta), choose a nonspherical displacement with angular and time changes.
    f = 1-1/r
    g = s.Matrix([[-f, 1, 0, 0], [1, 0, 0, 0], [0, 0, r*r/(1-x*x), 0],
                  [0, 0, 0, r*r*(1-x*x)]])
    gi = g.inv()
    coords = (V, r, x, phi)
    G = [[[s.cancel(sum(gi[i, h]*(g[h, a].diff(coords[b])+g[h, b].diff(coords[a])
                                      -g[a, b].diff(coords[h]))/2 for h in range(4)))
           for b in range(4)] for a in range(4)] for i in range(4)]
    U = (1+V+V**2)*(3*x*x-1)/2
    # R=1+eps U, v=V, n=-d_r. l is null and orthogonal to the two tangents.
    R = 1+e*U
    gx = g.subs(r, R)

    def jet(value):
        return value.diff(e).subs(e, 0).cancel()

    l = s.Matrix([1, f.subs(r, R)/2, -e*(1-x*x)*U.diff(x), 0])
    n = s.Matrix([0, -1, 0, 0])
    tangents = [s.eye(4).col(i)+e*U.diff(coords[i])*s.eye(4).col(1) for i in (2, 3)]
    X = tangents[0]*l[2]+s.Matrix([1, e*U.diff(V), 0, 0])
    d = jet((X.T*gx*X)[0]/2)
    assert s.simplify(d-U.diff(V)+U/2) == 0
    assert jet((l.T*gx*l)[0]) == 0
    assert all(jet((l.T*gx*Y)[0]) == 0 for Y in tangents)

    def nabla(Y, Z):
        # Differentiate components restricted to the graph.
        return s.Matrix([sum(Y[a]*Z[i].diff(coords[a]) for a in (0, 2, 3))
                         +sum(G[i][a][b].subs(r, R)*Y[a]*Z[b]
                              for a, b in product(range(4), repeat=2))
                         for i in range(4)])

    zeta = jet(-(n.T*gx*nabla(tangents[0], l))[0])
    k = jet(-(n.T*gx*nabla(X, l))[0])
    assert s.simplify(zeta-U.diff(x)) == 0
    assert s.simplify(k+U) == 0
    traces = []
    for normal in (l, n):
        traces.append(sum(jet((Y.T*gx*nabla(Y, normal))[0]/(Y.T*gx*Y)[0])
                          for Y in tangents))
    z, y = traces
    assert s.simplify(z-7*U) == 0 and s.simplify(y-2*U) == 0
    # Intrinsic curvature from the conformal two-metric.
    K = jet((1-((1-x*x)*s.log(R).diff(x)).diff(x))/R**2)
    assert s.simplify(K-4*U) == 0
    assert s.simplify(y.diff(V)-2*k+y/2+6*U-2*z-2*d+K) == 0
    print("moving quadrupole in exact Schwarzschild: z=7U, y=2U, k=-U, K=4U, zeta=DU")


if __name__ == "__main__":
    bel()
    pullback()
    harmonics()
    displaced_sphere()
