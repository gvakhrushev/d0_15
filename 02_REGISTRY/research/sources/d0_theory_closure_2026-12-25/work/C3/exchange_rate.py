"""Algebra behind the motion estimate. Test identities on signed stresses."""

from itertools import product
import sympy as s


def transport():
    # No equation of state. A nonsingular Lorentz metric, nonzero shift,
    # arbitrary symmetric density. Only its four divergences are prescribed.
    t, x, y, z = coords = s.symbols("t x y z", real=True)
    inds = range(4)
    m = s.Matrix([[2, 0, 0, 0], [1, 1, 0, 0], [-1, 2, 3, 0], [0, 1, 2, 1]])
    # Jets in a frame with time-dependent velocity and a general connection.
    g = m.T*s.diag(-1, 1, 1, 1)*m
    v = s.Matrix([1, s.Rational(-1, 8), s.Rational(1, 4), s.Rational(-1, 7)])
    dv = s.Matrix(4, 4, lambda i, j: 0 if j == 0 else i*i-3*j+2*i*j+1)
    gamma = {(a, i, j): s.Rational((1+2*a+5*(i+j)+i*j)**2 % 29-14, 11)
             for a, i, j in product(inds, repeat=3)}
    dg = []
    for i in inds:
        connection = s.Matrix(4, 4, lambda a, j: gamma[a, i, j])
        dg.append(connection.T*g+g*connection)
    stresses = s.symbols("s0:10")
    S = s.zeros(4)
    for val, (i, j) in zip(stresses, [(i, j) for i in inds for j in range(i, 4)]):
        S[i, j] = S[j, i] = val
    P = S[0, 0]
    B = S-v*S.row(0)
    R = S-P*v*v.T
    assert R == B+v*B.col(0).T
    contract = lambda a, T: sum(gamma[a, i, j]*T[i, j]
                                 for i, j in product(inds, repeat=2))
    div = s.Matrix([-contract(a, S) for a in inds])
    L = s.sqrt(-v.dot(g*v))
    assert L.is_positive
    Z = g*v/L
    J = -S*Z
    assert s.simplify(J-v*J[0]+B*Z) == s.zeros(4, 1)
    assert s.simplify(J[0]-L*P+Z.dot(B.col(0))) == 0
    dZ = s.zeros(4)
    for i in inds:
        d = dv.row(i).T
        dL = -(v.dot(dg[i]*v)+2*d.dot(g*v))/(2*L)
        dZ[i, :] = ((dg[i]*v+g*d)/L-Z*dL/L).T
    nabla = s.Matrix(4, 4, lambda i, j:
                     dZ[i, j]-sum(gamma[k, i, j]*Z[k] for k in inds))
    assert s.simplify(nabla*v) == s.zeros(4, 1)
    divJ = -Z.dot(div)-sum(dZ.multiply_elementwise(S))
    assert s.simplify(divJ+sum(nabla.multiply_elementwise(R))) == 0
    for i in range(1, 4):
        A = v.dot(dv.col(i))+contract(i, v*v.T)-v[i]*contract(0, v*v.T)
        divQ = div[i]-v[i]*div[0]-dv.col(i).dot(S.col(0))
        rhs = -divQ-contract(i, R)+v[i]*contract(0, R)-dv.col(i).dot(B.col(0))
        assert s.expand(rhs-P*A) == 0
        assert s.expand(rhs-P*A+dv.col(i).dot(B.col(0))) != 0
    print("signed symmetric density: (411), (413), all three accelerations (416) exact")
    print("negative control: omitting the velocity-gradient term fails in all axes")


def mass():
    # Compute scalar curvature of the filled initial slice without using (414).
    x, y, z = p = s.symbols("x y z")
    w = s.Function("w")(*p)
    N = s.symbols("N", positive=True)
    inds = range(3)
    I = s.eye(3)
    G = {(i, j, k): 2*(I[i, j]*w.diff(p[k])+I[i, k]*w.diff(p[j])
                         -I[j, k]*w.diff(p[i]))/w for i, j, k in product(inds, repeat=3)}
    trace = sum(G[i, j, j].diff(p[i])-G[i, j, i].diff(p[j])
                +sum(G[i, k, i]*G[k, j, j]-G[i, k, j]*G[k, i, j] for k in inds)
                for i, j in product(inds, repeat=2))/w**4
    # J^0=-Z_0 D Ein^00/(8*pi), D=N*w^6 and K=0.
    J = N*(N*w**6)*(trace/(2*N**2))/(8*s.pi)
    assert s.cancel(J+w*sum(w.diff(u, 2) for u in p)/(2*s.pi)) == 0
    print("initial scalar constraint: J^0=-w*Delta(w)/(2*pi), arbitrary lapse cancels")


if __name__ == "__main__":
    transport()
    mass()
