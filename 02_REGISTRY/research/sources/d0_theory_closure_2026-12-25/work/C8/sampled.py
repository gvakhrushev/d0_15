"""C8. Nested point samples and tests of the mixed spatial variation."""

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows
from scales import mixed, moment

U = sp.eye(3)


def cofactor(S, B):
    return ((B.trace()*S.trace()-(B*S).trace())*U
            -B.trace()*S-S.trace()*B+B*S+S*B)


def flux(B, S, W, ell):
    return -2*(cofactor(S, B)+(B.trace()*U-B)*ell+W*B.trace()-B*W-W*B)


def identity():
    C = sp.Matrix(3, 3, sp.symbols("c:9"))
    B = sp.Matrix(3, 3, sp.symbols("r:9"))
    B = (B+B.T)/2
    S, W = (C+C.T)/2, (C-C.T)/2
    g = sp.diag(-1, -1, -1, 1)
    D = sp.zeros(4)
    D[:3, :3] = C
    D[3, :] = sp.Matrix(1, 4, sp.symbols("d:4"))
    s = sp.Matrix([*sp.symbols("s:3"), 0])
    p = sp.Matrix([*sp.symbols("p:3"), 0])
    X, z = moment(g, D, s, p)
    check = mixed(g, sp.diag(B, 0), X, z)-flux(B, S, W, D[3, 3])*s[:3, 0]
    assert check.applyfunc(sp.expand).is_zero_matrix
    m = sp.symbols("m")
    diff = ((S+m*B).adjugate().diff(m).subs(m, 0)-cofactor(S, B))
    assert diff.applyfunc(sp.expand).is_zero_matrix
    assert (flux(B, S, W, 0)+flux(B, S, W, 0).T+4*cofactor(S, B)).applyfunc(
        sp.expand).is_zero_matrix
    print("arbitrary spatial block, shift, lapse and scalar jets: mixed identity exact")

    a, b, c = sp.symbols("a b c")
    M = sp.Matrix([[0, c, b], [c, 0, a], [b, a, 0]])
    assert M.det() == 2*a*b*c
    assert cofactor(sp.diag(-3, 1, 1), sp.diag(4, 1, 1)) == sp.diag(2, 1, 1)
    assert cofactor(sp.diag(0, 1, 2), U) == sp.diag(3, 2, 1)
    q = sp.Matrix([1, 0, 1])
    assert sp.expand(q.dot(cofactor(sp.diag(-1, 0, 1), B)*q)) == 0
    print("mixed eigenvalue map det 2abc; positive tests (2,1,1), (3,2,1); middle zero detected")


def compare_loops():
    E = sp.Matrix(BASE.tolist()).applyfunc(lambda r: sp.Rational(str(r)))
    g = E.T*sp.diag(1, -1, -1, -1)*E
    F = E[1:, :3]
    R = F.inv()
    S = sp.diag(-3, 1, 1)
    W = sp.Matrix([[0, 1, 2], [-1, 0, 1], [-2, -1, 0]])
    B = sp.diag(4, 1, 1)
    dh = sp.zeros(4)
    dh[1:, :3] = (S+W)*F
    dh[0, :] = sp.Matrix([[2, 3, -1, 0]])
    D = E.inv()*dh
    v = sp.Matrix([1, 1, 0])
    s = (F.T*v).col_join(sp.zeros(1, 1))
    p = sp.Matrix([1, 3, -4, 0])
    X, z = moment(g, D, s, p)
    probes = [sp.diag(1, 0, 0, 0), sp.diag(0, B)]
    J = [mixed(g, E.inv()*A*E, X, z) for A in probes]
    assert J[1] == R*flux(B, S, W, 0)*v
    forms = [-s[:3, 0].dot(j) for j in J]
    assert forms == [0, 6]
    xx = np.array([np.array(E*x*g*E.inv(), float) for x in X])
    yy = np.array(E*z, float).ravel()
    phase = np.array(s, float).ravel()
    tests = np.array([np.array(A*E, float) for A in probes])
    expected = np.array(forms, float)*np.linalg.det(BASE)/2

    class Field:
        def e(self, x):
            return np.broadcast_to(BASE, x.shape[:-1]+(4, 4))

        def phi(self, x, sector):
            return np.zeros(x.shape[:-1])

        def K(self, x, i, sector):
            return h*np.sin(x@phase)[..., None, None]*xx[i]

        def y(self, x, sector):
            return np.sin(x@phase)[..., None]*yy

    err = []
    for m in (64, 128, 256, 512, 1024, 2048):
        h = 1/m
        e_row = site_rows(Field(), np.zeros((1, 4)), h, ETA, (0, 15))[0][0]
        actual = np.einsum("tij,ij->t", tests, e_row)
        err.append(np.max(abs(actual-expected)))
    print("shifted instance, old/new 0/6; original loop errors", " ".join("%.3e" % r for r in err))
    assert err[-1] < .0002 and all(3.8 < a/b < 4.2 for a, b in zip(err, err[1:]))


def area():
    q, k = sp.symbols("q k", positive=True)
    p2 = (1+k)/q**2-k*q**2
    assert sp.factor(q**4*k+p2*q**2-(1+k)) == 0
    assert (q*p2.diff(q)/(2*p2)).subs(q, 1) == -1-2*k
    print("constant weighted area, varying spatial metric: exact for all k>0")


def coefficient(L):
    # Return the common off-diagonal value and one central diagonal.
    # The omitted older class carries value zero.
    base = sp.Rational(1, 8)
    fwd = sum(7*base**(l+1)*(2**l-1)**2 for l in range(1, L+1))+base**(L+1)
    ctr = sum(7*base**(l+1)*(2**l-2)**2 for l in range(2, L+1))/sp.Integer(2)+2*base**(L+1)
    return fwd, ctr


def moments():
    # Integer cube for the unresolved part. Values are divided by h.
    for L in range(1, 6):
        n = 2**(L+1)
        a = np.ones((n,)*3, dtype=np.int64)
        for l in range(1, L+1):
            a[::2**l, ::2**l, ::2**l] = 2**l
        a[0, 0, 0] = 0
        forward = np.stack([np.roll(a, -1, i)-a for i in range(3)]).reshape(3, -1)
        central2 = np.stack([np.roll(a, -1, i)-np.roll(a, 1, i)
                            for i in range(3)]).reshape(3, -1)
        target, c = coefficient(L)
        assert sp.Matrix(forward@forward.T) == n**3*target*(sp.eye(3)+sp.ones(3))
        assert sp.Matrix(central2@central2.T) == n**3*4*c*sp.eye(3)
        assert np.sum(central2[1:]**2) == n**3*8*c
        # If vertices older than the cutoff are assigned 1 instead of 0,
        # the finite formula changes even though its limit is unchanged.
        a[0, 0, 0] = 1
        assert int(np.sum((np.roll(a, -1, 0)-a)**2)) != n**3*2*target
    u = sp.symbols("u", integer=True, positive=True)
    f = sp.summation(7*sp.Rational(1, 8)**(u+1)*(2**u-1)**2, (u, 1, sp.oo))
    c = sp.summation(7*sp.Rational(1, 8)**(u+1)*(2**u-2)**2, (u, 2, sp.oo))/2
    assert f == sp.Rational(5, 12) and c == sp.Rational(5, 48)
    print("integer cubes 4^3..64^3 and infinite sums: forward diagonal", 2*f,
          "off-diagonal", f, "central diagonal", c, "curl square", 2*c)
    for L in (5, 12, 25, 48):
        a, b = coefficient(L)
        print("maximum included age", L, "diagonals %.9f %.9f" % (2*a, b))


def samples():
    # Direct product tents at every vertex of the birth class including
    # all resolved ages. A 1-D tent summed over the grid of step d minus
    # the analogous coarser-class 3-D product gives the desired 3-D sum.
    def ages(j, m, p, ell):
        dm = 2**(j-m)
        radius = 2.**(j-p*m-ell)
        def tents(d):
            u = np.arange(2**j) % d
            b = np.maximum(0., 1-np.minimum(u, d-u)/radius)
            return b[:, None, None]*b[None, :, None]*b[None, None, :]
        return (tents(dm)-tents(2*dm))*(2.**(-m))

    for p, ell in ((2, 1), (3, 1), (4, 2)):
        old = np.zeros((1,)*3)
        for j in range(1, 8):
            n = 2**j
            layers = [ages(j, m, p, ell) for m in range(1, j+1)]
            data = sum(layers)
            assert np.array_equal(data[::2, ::2, ::2], old)
            old = data
            first = max(1, (j-ell+p-1)//p)
            unresolved = n*sum(layers[first-1:])
            assert np.array_equal(unresolved, np.rint(unresolved))
            unresolved = unresolved.astype(np.int64)
            if j-first >= 1:
                a, b = coefficient(j-first)
                assert np.sum((np.roll(unresolved, -1, 1)-unresolved)**2) == n**3*2*a
                w = np.roll(unresolved, -1, 2)-np.roll(unresolved, 1, 2)
                assert np.sum(w*w) == n**3*4*b
    print("full tent sums through 128^3: exact old vertices and unresolved squares for 3 radii")


if __name__ == "__main__":
    identity()
    compare_loops()
    area()
    moments()
    samples()
