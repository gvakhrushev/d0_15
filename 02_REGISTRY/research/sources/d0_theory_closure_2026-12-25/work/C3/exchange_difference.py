"""(4271)-(4293): exact identities, not a vacuum evolution."""

import sympy as sp


def integral(f, u, left=0, right=1):
    prim = sp.Poly(sp.expand(f), u).integrate().as_expr()
    return sp.expand(prim.subs(u, right)-prim.subs(u, left))


def differential():
    # Two times at the same x. Mixed derivatives, a nonconstant symbol
    # and no imposition of a homogeneous equation.
    t, v, x = sp.symbols("t v x")
    u = 1+x**2+x*t+t**2*(1+x)
    q = u.diff(t)
    U = sp.Matrix([q, u.diff(x)])
    C = sp.Matrix([[-2-u, u-1], [u-1, 3+u]])
    P = C*U
    F = P[0].diff(t)+P[1].diff(x)
    at_v = lambda f: f.subs(t, v)
    dU, dP, dC = U-at_v(U), P-at_v(P), C-at_v(C)
    D = dU.dot(C*dU)/2+dU.dot(dC*at_v(U))
    R = dU.dot(C.diff(t)*dU)/2+dU.dot(C.diff(t)*at_v(U))
    assert sp.expand(D.diff(t)-dP.dot(U.diff(t))-R) == 0
    e = D-dP[0]*q
    lhs = (dP[1]*q).diff(x)
    source = (F-at_v(F))*q-R
    rhs = e.diff(t)+source+at_v(P[0]).diff(v)*q
    assert sp.expand(lhs-rhs) == 0
    assert sp.expand(lhs-e.diff(t)-source) != 0 and sp.expand(R) != 0
    # Any symmetric H vanishing at the left edge tests (4281).
    H = t*v*(1+(t-v)**2)
    double = lambda f: integral(integral(f, t), v)
    edge = integral((H*(D-dP[0]*(q-at_v(q)))).subs(t, 1), v)
    bulk = double(-H.diff(t)*D+(H.diff(t)+H.diff(v))*dP[0]*q)
    value = double(H*(lhs-source))
    assert sp.expand(value-edge-bulk) == 0
    assert sp.expand(value-bulk-integral((H*e).subs(t, 1), v)) != 0
    assert sp.expand(value-bulk-integral((H*dP[0]*at_v(q)).subs(t, 1), v)) != 0
    assert sp.expand(value-edge-bulk-double(H*R)) != 0
    print("4272/4281: two independent times, variable symbol and shift, both edge terms needed")


def kernel():
    z = sp.Symbol("z")
    f = 15*(1-z**2)**2/16
    assert integral(f, z, -1, 1) == 1
    m = integral(z*f, z)
    assert m == sp.Rational(5, 32)
    ratio = sp.Rational(362, 75)
    a = (ratio-sp.sqrt(ratio**2-4))/2
    assert 0 < a < 1
    d = sp.Rational(1, 5)
    k0 = f.subs(z, 0)*(1/d+1/(a*d))/2
    moment = m*d*(1+a)/2
    assert sp.simplify(4*k0*moment) == 1
    assert sp.simplify(2*k0-1/(2*moment)) == 0
    assert 4*f.subs(z, 0)*m != 1
    print("4278-4279/4286: two kernel widths, endpoint jump 0, one width fails")


def polarization():
    t, v = sp.symbols("t v")
    # Integrate nonzero variances instead of building a formal Gram matrix.
    A, B = 2*t, 3*t**2
    assert integral(A, t) == integral(B, t) == 1
    U = sp.Matrix([t**2-3, 1+t-t**3, 1-3*t])
    end = sp.Matrix([1, -2, 3])
    avg = lambda p: U.applyfunc(lambda x: integral(p*x, t))
    a, b = avg(A), avg(B)
    checks = 0
    for signed in (False, True):
        C = sp.Matrix([[-2, 1, 2], [1, 3, -1], [2, -1, -4 if signed else 4]])
        E = lambda y: y.dot(C*y)/2-y[0]*(C*y)[0]
        if not signed:
            variables = sp.Matrix(sp.symbols("p:3"))
            assert sp.hessian(E(variables), list(variables)).is_positive_definite
        first = integral((A+B)*E(end-U)/2, t)
        spread = integral(integral(A*B.subs(t, v)*E(U-U.subs(t, v)), v), t)
        centered = E(end-(a+b)/2)
        correction = E((a-b)/2)
        assert first-spread/2 == centered-correction
        assert correction != 0 and first-spread != centered-correction
        checks += 1
    print("4280/4283: positive and indefinite forms", checks,
          "nonzero variance correction, wrong factor rejected")


def scale():
    s, k, a, L = sp.symbols("s k a L", positive=True)
    nodes = s**(-2)
    assert sp.simplify(nodes*s**2*(s*k)-s*k) == 0
    assert sp.simplify(nodes*s*(s*k)-k) == 0
    assert sp.simplify(nodes*s**2*s-s) == 0
    assert sp.simplify(nodes*(a*s)**3*(L*s)/(a*s)**2-a*L) == 0
    # Check which estimate is lost by dropping one power of a difference.
    assert sp.limit(s**(-1)*sp.sqrt(s), s, 0, dir="+") == sp.oo
    print("4269/4282/4290/4292: powers with s^-2 centers, initial windows and a L")


if __name__ == "__main__":
    differential()
    kernel()
    polarization()
    scale()
