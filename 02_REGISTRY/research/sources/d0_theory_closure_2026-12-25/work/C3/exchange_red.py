"""Redshift sign, differential identities and moving Coulomb comparison."""

from itertools import product

import numpy as np
import sympy as s


def redshift():
    r = s.symbols("r", positive=True)
    f, A, B = 1-2/r, r-1, 2*r-3
    g = s.Matrix([[-f, 1], [1, 0]])
    Y = s.Matrix([A, -B])
    dY = s.Matrix.hstack(s.zeros(2, 1), Y.diff(r))
    pi = (-B*g.diff(r)+dY.T*g+g*dY)/2
    assert pi.subs(r, 2) == s.Matrix([[s.Rational(1, 4), -1], [-1, 1]])
    v, x, u = s.symbols("S_VV S_VR S_RR")
    S = s.Matrix([[v, x], [x, u]])
    Sinv = g.inv()*S*g.inv()
    angular = -(g.inv()*S).trace()  # trace free
    hit = (Sinv*pi).trace()-B*angular/r
    assert s.simplify(hit.subs(r, 2)-u/4-v+x) == 0
    # A time-independent correction with no radial derivative fails
    # on a radial null stress tensor.
    flat = (hit.subs(r, 2)-v).subs({v: 1, u: 0, x: 0})
    assert flat == 0
    print("redshift at R=2m: S_RR/4 + S_VV - S_VR; missing A' loses coercivity")
    m, K, D = s.symbols("m K D", positive=True)
    N = s.Matrix([1, 0])+K*m*Y
    norm = (N.T*g*N)[0].subs(r, 2-D*m)
    assert s.limit(norm/m, m, 0) == D/2-2*K
    assert s.limit(f.subs(r, 2-D*m)/m, m, 0) == -D/2
    print("inner cut: g(N,N)/m -> D/2-2K and g^RR/m -> -D/2")


def alternating(n):
    return np.array([int(s.LeviCivita(*idx)) for idx in product(range(n), repeat=n)],
                    dtype=np.int64).reshape((n,)*n)


eta = np.array([-1, 1, 1, 1], dtype=np.int64)
star = np.einsum("abcd,c,d->abcd", alternating(4), eta, eta)


def dual(f):
    ans = np.einsum("abcd,...cd->...ab", star, f)
    assert not np.any(ans % 2)
    return ans//2


def maxwell():
    # Differential identity quadratic in the value and first jet.
    # Bilinearity makes the 6 x 24 basis check exhaustive.
    basis = np.zeros((6, 4, 4), dtype=np.int64)
    for k, (a, b) in enumerate((i, j) for i in range(4) for j in range(i+1, 4)):
        basis[k, a, b], basis[k, b, a] = 1, -1
    count = 0
    for f, q, v in product(basis, basis, np.eye(4, dtype=np.int64)):
        value = np.zeros(4, dtype=np.int64)
        expected = np.zeros(4, dtype=np.int64)
        for a, b in [(f, q), (dual(f), dual(q))]:
            value += np.einsum("i,j,i,ij,kj->k", eta, eta, v, b, a)
            value += np.einsum("i,j,i,ij,kj->k", eta, eta, v, a, b)
            expected += 2*np.einsum("i,j,i,ij,kj->k", eta, eta, v, b, a)
        assert np.array_equal(value, expected)
        count += 1
    print("divergence of two-form stress: all", count, "value/derivative basis pairs")


def moving():
    # Integer tensors, suppress common positive denominators. Rest point |x|=3.
    x = np.array([1, 2, 2], dtype=np.int64)
    eps = alternating(3)
    eye = np.eye(3, dtype=np.int64)
    F = np.zeros((4, 4, 4, 4, 4), dtype=np.int64)
    for j in range(3):
        u = eye[j]
        E = -27*(x[j]*eye+np.outer(u, x)+np.outer(x, u))+15*x[j]*np.outer(x, x)
        assert E.trace() == 0
        W = F[j+1]
        W[1:, 0, 1:, 0] = W[0, 1:, 0, 1:] = E
        W[1:, 0, 0, 1:] = W[0, 1:, 1:, 0] = -E
        W[1:, 1:, 1:, 1:] = -np.einsum("abp,cdq,pq->abcd", eps, eps, E)
    # Derivative index and all four Weyl indices transform together.
    L = np.array([[5, -3, 0, 0], [-3, 5, 0, 0], [0, 0, 4, 0], [0, 0, 0, 4]])
    assert np.array_equal(L.T@np.diag(eta)@L, 16*np.diag(eta))
    def transform(a, axis):
        return np.moveaxis(np.tensordot(a, L, axes=([axis], [0])), -1, axis)
    def currents(a):
        return (np.einsum("i,iibcd->bcd", eta, a),
                np.einsum("i,ibpq,ipqcd->bcd", eta, star, a))
    for j in range(5):
        F = transform(F, j)
    assert not any(np.any(t) for t in currents(F))
    assert not np.any(5*F[0]+3*F[1])
    F[0] = 0
    assert all(np.any(t) for t in currents(F))
    print("moving pole at speed 3/5: both divergences zero; ignoring motion breaks both")


def coulomb():
    # Orthonormal frame with normal plane (0,1) and tangent plane (2,3).
    p = np.diag([-1, 1, 0, 0])
    q = np.diag([0, 0, 1, 1])

    def wedge(x, y):
        return np.einsum("ac,bd->abcd", x, y)-np.einsum("ad,bc->abcd", x, y)

    W = 3*(wedge(p, p)+wedge(q, q))-wedge(p+q, p+q)
    assert (W[0, 1, 0, 1], W[0, 2, 0, 2], W[2, 3, 2, 3]) == (-2, 1, 2)
    assert not np.any(np.einsum("i,ibid->bd", eta, W))

    def divergence(T, dR):
        derivative = []
        for i in range(4):
            dp = T[i].copy()
            dp[:2, 2:] += np.outer(dR[:2], q[i, 2:])
            dp[2:, :2] = dp[:2, 2:].T
            derivative.append(3*(wedge(dp, p-q)+wedge(p-q, dp))-3*dR[i]*W)
        return np.einsum("i,iibcd->bcd", eta, np.array(derivative))

    zero = np.zeros((4, 4, 4), dtype=np.int64)
    for k in range(2):
        assert not np.any(divergence(zero, np.eye(4, dtype=np.int64)[k]))
    basis = []
    for i, a, b in product(range(4), range(2), (2, 3)):
        T = zero.copy()
        T[i, a, b] = 1
        basis.append(divergence(T, np.zeros(4, dtype=np.int64)).ravel())
    A = s.Matrix(np.stack(basis, axis=1).tolist())
    assert A.rank() == 16
    gram = A.T*A
    assert (gram-18*s.eye(16))*(gram-54*s.eye(16)) == s.zeros(16)
    assert gram.trace() == 576
    spectrum = gram.eigenvals()
    assert spectrum == {18: 8, 54: 8}
    print("sphere geometry: both normal derivatives of radius cancel")
    print("rank of the remaining map = 16, squared singular values:", sorted(spectrum.items()))


if __name__ == "__main__":
    redshift()
    maxwell()
    moving()
    coulomb()
