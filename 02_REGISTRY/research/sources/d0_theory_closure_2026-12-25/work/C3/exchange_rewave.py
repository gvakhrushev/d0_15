"""Independent algebra checks for (4027), (4032), (4043), (4046), (4051)."""

from fractions import Fraction as Q
from itertools import product

import sympy as sp


def cone():
    t, bn, a = sp.symbols("k0 bn a")
    null = t*t-2*bn*t-a
    # The covector has spatial part equal to the unit normal here.
    assert sp.expand(t*(t-bn)-(a+bn*t)) == null
    for shift in [Q(-2, 3), Q(0), Q(1, 2)]:
        for sign in [-1, 1]:
            # Choose a so that sqrt(a+b_n^2) = 2.
            a0 = 4-shift**2
            k0 = shift+2*sign
            flux = -k0**5*(a0+shift*k0)
            speed = -(a0+shift*k0)/(k0-shift)
            assert flux == k0**4*k0*(k0-shift)*speed
            assert speed == -k0
            assert (flux > 0) == (sign < 0)
            if shift:
                assert flux != -k0**5*a0
    print("4027/4043: 6 signed ray tests with shift, omitted shift detected")


def transport():
    # An independent product rule test with nonconstant phase,
    # mixed derivatives and a nonzero lower-order matrix.
    x, y, z = sp.symbols("x y z")
    v = (x, y)
    phi = (x-y)**2
    coef = sp.Matrix([[-1, 1], [1, 3]])
    b = [sp.Matrix([[x, 3], [y, 1]]), sp.Matrix([[1, 1], [3, -x]])]
    c = sp.Matrix([[y, x], [x, -y]])
    A = sp.Matrix([x*x*y, y**2-x])
    def op(U):
        return c*U + sum((
            b[i]*U.diff(v[i]) + sum((
                coef[i, j]*U.diff(v[i], v[j]) for j in range(2)),
                sp.zeros(2, 1)) for i in range(2)), sp.zeros(2, 1))
    trans = sum((b[i]*phi.diff(v[i])*A + sum((
        coef[i, j]*(2*phi.diff(v[i])*A.diff(v[j])+phi.diff(v[i], v[j])*A)
        for j in range(2)), sp.zeros(2, 1)) for i in range(2)), sp.zeros(2, 1))
    lhs = sp.exp(-z*phi)*op(sp.exp(z*phi)*A)
    assert (lhs-op(A)-z*trans).applyfunc(sp.expand) == sp.zeros(2, 1)
    assert trans != sp.zeros(2, 1)
    for j in range(4, 49):
        gamma = Q(1, j)
        p = 4-gamma
        assert 7-2*p < 0 and 2*gamma-1 < 0 and -p-2 <= 2-2*p
        assert 1+gamma+4-2*p < 0
        for m in range(6):
            assert m+4-2*p < m+1-p
    print("4032/4034/4045: matrix transport and 45 sets of powers")


def kernel():
    ix = range(4)
    pairs = [(a, b) for a in ix for b in ix if a <= b]
    v = sp.Matrix(sp.symbols("q0:10"))
    B = sp.zeros(4)
    for (a, b), c in zip(pairs, v):
        B[a, b] = B[b, a] = c
    for k in (sp.Matrix([-1, 1, 0, 0]), sp.Matrix([-3, 1, 2, -2]),
              sp.Matrix([0, 4, -2, 1])):
        def R(a, b, c, d):
            return (k[a]*k[c]*B[b, d]+k[b]*k[d]*B[a, c]
                    -k[a]*k[d]*B[b, c]-k[b]*k[c]*B[a, d])
        # Build the full matrix independently from the symbol.
        mat = sp.Matrix([R(*p) for p in product(ix, repeat=4)]).jacobian(v)
        G = sp.Matrix([[k[a]*int(b == j)+k[b]*int(a == j)
                        for j in ix] for a, b in pairs])
        assert mat.rank() == 6 and G.rank() == 4
        assert mat*G == sp.zeros(256, 4)
        X = k/(k.dot(k))
        A = B*X-X.dot(B*X)*k/2
        proj = B-k*A.T-A*k.T
        symbol = sp.Matrix(4, 4, lambda b, d: sum(
            X[a]*X[c]*R(a, b, c, d) for a in ix for c in ix))
        assert (proj-symbol).applyfunc(sp.expand) == sp.zeros(4)
        assert (proj*X).applyfunc(sp.expand) == sp.zeros(4, 1)
        assert (B-k*(B*X).T-(B*X)*k.T-symbol).applyfunc(sp.expand) != sp.zeros(4)
    print("4046/4047: 3 curvature symbols of rank 6, exact kernel of dimension 4")


def shear():
    G = sp.diag(-1, 1, 1, 1)
    phase, e = sp.symbols("z e", real=True)
    ey = sp.eye(4)[:, 2]
    for sign in (-1, 1):
        k = sp.Matrix([sign, 1, 0, 0])
        J = sp.eye(4)+e*sp.cos(phase)*ey*k.T
        assert J.det() == 1 and k.dot(G*k) == 0
        inv = J.inv()
        g = inv.T*G*inv
        gi = J*G*J.T
        assert (gi*g-sp.eye(4)).applyfunc(sp.expand) == sp.zeros(4)
        assert (gi.diff(phase)*k).applyfunc(sp.expand) == sp.zeros(4, 1)
        a = -gi[1, 1]/gi[0, 0]
        b = -gi[0, 1]/gi[0, 0]
        u = g.diff(phase, 2)
        ut = sign*u.diff(phase)
        P2 = (a*g.diff(phase)).diff(phase, 2)
        incoming = P2+(b+1)*ut
        outgoing = P2+(b-1)*ut
        flux = sum(outgoing[i, j]**2-incoming[i, j]**2
                   for i in range(4) for j in range(i, 4))
        avg = sp.integrate(flux, (phase, 0, 2*sp.pi))/(2*sp.pi)
        assert sp.expand(avg+4*sign*(e**2+24*e**4)) == 0
        assert sp.expand(avg+4*sign*e**2) != 0
    print("4050/4051: flat harmonic shear, average / frequency^6 = +/-4(e^2 + 24e^4)")


if __name__ == "__main__":
    cone()
    transport()
    kernel()
    shear()
