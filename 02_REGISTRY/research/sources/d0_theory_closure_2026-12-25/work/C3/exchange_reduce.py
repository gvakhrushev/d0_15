"""C3. Algebra, borderline data and a physical slice test for the two-field estimate."""

import sympy as s


def axes():
    for i in range(2):
        a = s.zeros(3)
        a[i, i], a[2, 2] = 1, -1
        yield a
    for i, j in ((0, 1), (0, 2), (1, 2)):
        a = s.zeros(3)
        a[i, j] = a[j, i] = 1
        yield a


def symbol(A, k):
    # C from (1165), all ordered components.
    I = s.eye(3)
    v = A*k
    return s.Matrix([k[i]*A[j, l]-k[j]*A[i, l]+(I[j, l]*v[i]-I[i, l]*v[j])/2
                     for i in range(3) for j in range(3) for l in range(3)])


def check_symbol():
    basis = list(axes())
    gram = s.Matrix([[(a*b).trace() for b in basis] for a in basis])
    for vec in [(1, 0, 0), (2, 3, -6), (9, -4, 8)]:
        k = s.Matrix(vec)
        C = s.Matrix.hstack(*(symbol(a, k) for a in basis))
        values = (gram.inv()*C.T*C/k.dot(k)).eigenvals()
        assert sum(values.values()) == 5 and C.rank() == 4
        n = k*k.T-s.eye(3)*k.dot(k)/3
        assert symbol(n, k).is_zero_matrix and n*k == k*2*k.dot(k)/3
        print(f"C at {vec}, eigenvalues C*C/|k|^2", sorted(values.items()))


def check_conformal():
    U = s.symbols("U", positive=True)
    p = s.Matrix(s.symbols("p:3"))
    A = sum((c*a for c, a in zip(s.symbols("a:5"), axes())), s.zeros(3))
    I = s.eye(3)
    v = A*p
    def Gamma(i, j, m):
        return I[i, m]*p[j]+I[j, m]*p[i]-I[i, j]*p[m]
    def cov(i, j, l):
        # Terms other than U^2 partial_i A_jl in covariant derivative.
        return (p[i]*U**2*A[j, l]-sum(Gamma(i, j, m)*U**2*A[m, l]
                                      +Gamma(i, l, m)*U**2*A[j, m] for m in range(3)))
    for i in range(3):
        for j in range(3):
            for l in range(3):
                err = cov(i, j, l)-cov(j, i, l)-U**2*(I[i, l]*v[j]-I[j, l]*v[i])
                assert s.expand(err) == 0
    print("Codazzi conformal correction   all 27 ordered components exact")


def cylinder():
    # Cylinder S^2_R x R: on the punctured conformal chart U=sqrt(R/r).
    r, R = s.symbols("r R", positive=True)
    U = s.sqrt(R/r)
    k = 1/(s.sqrt(3)*R)
    A2 = 6*U**4*k**2
    assert s.simplify(s.diff(U, r, 2)+2*s.diff(U, r)/r+U*A2/8) == 0
    D = s.integrate(4*s.pi*r**2*A2, (r, 0, R))
    assert D == 8*s.pi*R
    # At n=e1 the radial divergence of U^4 A is zero.
    a = U**6*k
    assert s.simplify(s.diff(-2*a, r)-6*a/r) == 0
    # C A vanishes as A is a trace-free Hessian, in this case of a multiple of r.
    assert s.simplify(U**2*k-1/(s.sqrt(3)*r)) == 0
    print("punctured cylinder   D(R) =", D, "ratio", D.subs(R, R/2)/D)


def missing_magnetic():
    # Polynomial TT multiplier |k|^4 Pi(k) in the counterexample.
    k = s.Matrix(s.symbols("kx ky kz"))
    q = k.dot(k)
    P = q*s.eye(3)-k*k.T
    S = s.diag(1, -1, 0)
    A = (P*S*P-P*(P*S).trace()/2).expand()
    assert A.trace().expand() == 0 and (A*k).expand().is_zero_matrix
    assert A.subs(dict(zip(k, [0, 0, 1]))) == S
    print("compactly supported example   TT symbol trace=0 div=0 value at e3=diag(1,-1,0)")


def physical_start():
    # A single mass m at rest. Test Ric of the rescaled 3-metric via (1181).
    r, m = s.symbols("r m", positive=True)
    f = 1+m/(2*r)
    d, dd = s.diff(f, r), s.diff(f, r, 2)
    w = -2*s.log(f)
    dw = s.diff(w, r)
    ric = s.diag(-2*dd/f+4*d**2/f**2, *([-2*d/(r*f)-2*d**2/f**2]*2))
    hess = s.diag(s.diff(dw, r)-2*d*dw/f, *([dw/r+2*d*dw/f]*2))
    P = ric-hess+s.diag(dw**2, 0, 0)-s.eye(3)*(hess.trace()+dw**2)
    assert P.applyfunc(s.simplify).is_zero_matrix
    W2 = s.factor(8*(ric**2).trace()/f**8)
    assert s.simplify(W2-48*m**2/(r*f**2)**6) == 0
    raw = s.integrate(4*s.pi*r**2*f**6*W2, (r, 0, s.oo))
    assert s.simplify(raw*m) > 0
    print("one bridge   P=0 B=0   physical full curvature squared integral", raw)


if __name__ == "__main__":
    check_symbol()
    check_conformal()
    cylinder()
    missing_magnetic()
    physical_start()
