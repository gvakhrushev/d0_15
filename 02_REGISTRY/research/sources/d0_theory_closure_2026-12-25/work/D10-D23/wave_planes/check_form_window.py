"""Exact local checks for FORM_WINDOW and FORM_PRICE, independent of D4 code."""

from itertools import permutations, product

from sympy import Matrix, Rational, diag, eye, symbols, zeros


def zero(x):
    if isinstance(x, Matrix):
        assert x.expand() == zeros(*x.shape), x
    else:
        assert x.expand() == 0, x


def wedge(x, y):
    return x*y.T - y*x.T


def skew(prefix, n=3):
    u = Matrix(n, n, symbols(f"{prefix}:{n*n}"))
    return u-u.T


def pairing(a, b):
    return (a.T*b).trace()


def comm(a, b):
    return a*b-b*a


def moment():
    # A=S^(-T) arbitrary. Multiplication by det(A) clears S denominators.
    A = Matrix(3, 3, symbols("a:9"))
    d = A.cofactor_matrix()
    zero(A.T*d-A.det()*eye(3))
    p = Matrix(symbols("p:3"))
    f = d.T*p
    u = [A[:, i] for i in range(3)]
    C = [-wedge(p, d[:, i]) for i in range(3)]

    # Coefficient of Y at the first moment on each ordered spatial pair.
    for i, j in permutations(range(3), 2):
        zero(f[i]*d[:, j]-f[j]*d[:, i]+C[i]*d[:, j]-C[j]*d[:, i])

    # Coefficient of any K_j eta, with the other index contracted.
    # Holds before pairing against u_j, including j=3, u_3=n/rho-A beta.
    P = diag(1, 1, 1, 0)
    X = skew("x", 4)
    transformed = P*X+X*P-3*X
    terms = [(f[i]*transformed+comm(diag(C[i], 0), X))*u[i].col_join(zeros(1, 1))
             for i in range(3)]
    zero(sum(terms, zeros(4, 1)))
    R = skew("r")
    T = [(-f[i]*R+comm(C[i], R))*u[i] for i in range(3)]
    for i in range(3):
        zero(u[i].dot(T[i]))
    zero(sum(T, zeros(3, 1)))

    # M_j^* D_i^c C_j in the first moment. J acts on both factors of B.
    Z = Matrix(3, 3, symbols("z:9"))
    H = Z+Z.T
    R = Matrix(3, 3, symbols("v:9"))
    total = 0
    for i, j in permutations(range(3), 2):
        B = wedge(u[i], u[j])
        dB = R.trace()*B-R.T*B-B*R
        total += pairing(dB, wedge(A*H[:, i], d[:, j]))
    N = A*H*A.T
    zero(total/4 - A.det()*(R.trace()*N.trace()-(R*N).trace())/2)
    J = R-R.T
    zero(J.trace()*N.trace()-(J*N).trace())
    assert ((R+R.T).trace()*N.trace()-((R+R.T)*N).trace()).expand() != 0


def stencil():
    # Kernel values at shifted arguments, independently for each axis.
    b, c = symbols("b:3"), symbols("c:3")
    bm, bp, cp = symbols("bm:3"), symbols("bp:3"), symbols("cp:3")
    h = symbols("h", positive=True)
    for i, j, k in permutations(range(3)):
        # Coefficient of the single column U_j at node zero.
        continuous = (bp[i]-bm[i])/(2*h)*b[j]*(c[k]+cp[k])/2
        grid = sum(sgn*bi*b[j]*ck/(4*h)
                   for sgn, bi in ((1, bp[i]), (-1, bm[i])) for ck in (c[k], cp[k]))
        zero(continuous-grid)
        assert (grid-(bp[i]-bm[i])*b[j]*c[k]/(2*h)).expand() != 0


def free_stencil(S, h):
    # Unit source in B at x=0. Test signed loops against M_j^* D_i^c.
    basis = [eye(3)[:, i] for i in range(3)]
    b = S.inv().T

    def probe(j, x):
        a, c, d = x
        p = Matrix((a+c*d, c+d*a, d+a*c))
        return wedge(S.inv().T*p, S[:, j])  # C_j eta in the spatial block

    direct = averaged = wrong = 0
    for i, j in permutations(range(3), 2):
        B = S.det()*wedge(b[:, i], b[:, j])
        for s, t in product((-1, 1), repeat=2):
            x, raw = zeros(3, 1), zeros(3)
            for k, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                y = x+sign*h*basis[k]
                raw += sign*h*probe(k, x if sign > 0 else y)
                x = y
            direct += s*t*pairing(B, raw)/(32*h*h)
            base = s*h*basis[i]
            averaged += s*pairing(B, probe(j, base-((t+1)*h/2)*basis[j]))/(16*h)
            wrong += s*pairing(B, probe(j, base))/(16*h)
    assert direct == averaged and direct != wrong


def loops():
    # Reconstruct the first two Cayley terms on the four oriented edges.
    # The test A(x)=f.x P vanishes at the base of each plaquette.
    S = Matrix([[2, 1, 3], [-1, 4, 0], [2, 1, 5]])/3
    rho = Rational(7, 5)
    beta = Matrix([1, -3, 2])/4
    E = diag(S, rho)
    E[3, :3] = rho*beta.T
    b, eta = E.inv().T, diag(-1, -1, -1, 1)
    P = diag(1, 1, 1, 0)
    f = Matrix([3, 5, -2, 0])
    p = S.inv().T*f[:3, :]
    C = [diag(-wedge(p, S[:, i]), 0) for i in range(3)]+[zeros(4)]
    V = Matrix([[2, -1, 4, 3], [1, 1, -2, 0], [3, -1, 0, 2], [1, 1, 3, 5]])
    W = [wedge(V[:, i], V[:, (i+1) % 4])*eta for i in range(4)]
    L = [P*w+w*P-3*w for w in W]
    Y = Matrix([1, -1, 3, 2])
    for h in (Rational(1, 3), Rational(1, 11)):
        free_stencil(S, h)
        price = price_c = 0
        for i, j in permutations(range(4), 2):
            B = E.det()*wedge(b[:, i], b[:, j])
            for s, t in product((-1, 1), repeat=2):
                value = 0
                pw, pc, dc, da = (zeros(4) for _ in range(4))
                ta, tc = zeros(4, 1), zeros(4, 1)
                for k, sign in ((i, s), (j, t), (i, -s), (j, -t)):
                    after = value+sign*h*f[k]
                    at_positive = value if sign == 1 else after
                    w, c = sign*h*W[k], sign*h*C[k]
                    da += sign*h*at_positive*L[k]
                    dc += pw*c+pc*w+(w*c+c*w)/2
                    ta += sign*h*(value+after)*P*E[:, k]/2
                    tc += sign*h*(2*pc+c)*E[:, k]/2
                    value = after
                    pw, pc = pw+w, pc+c
                zero(da-s*t*h*h*(f[i]*L[j]-f[j]*L[i]))
                zero(dc-s*t*h*h*(comm(C[i], W[j])-comm(C[j], W[i])))
                zero(ta+tc)
                norm = s*t*h**3/(32*h*h)
                price += norm*pairing(B, da*eta+ta*Y.T)
                price_c += norm*pairing(B, dc*eta+tc*Y.T)
        assert price != 0 and price+price_c == 0
        assert price-price_c != 0  # Wrong sign of (7).


if __name__ == "__main__":
    moment()
    stencil()
    loops()
    print("dual bases, J, convolution, 48 signed loops and negative controls OK")
