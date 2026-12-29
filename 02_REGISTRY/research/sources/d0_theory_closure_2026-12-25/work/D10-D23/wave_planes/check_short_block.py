"""Exact algebra and scale comparisons for SHORT_BLOCK_RU.md."""
from itertools import combinations
from sympy import Matrix, Rational as Q, diag, eye, symbols, zeros
from check_orbit_small import J, alt, e, project, vanishes, wedge


def variable_coefficient():
    A = Matrix(3, 3, lambda i, j: symbols(f"a{min(i,j)}{max(i,j)}"))
    beta, omega, b = (Matrix(symbols(t+"0:3")) for t in ("t", "o", "b"))
    p = Matrix(3, 3, symbols("p:9"))
    psi = Matrix(3, 3, symbols("q:9"))
    P = [alt(p[:, i]) for i in J]
    old = project(A, beta, omega, b, P, psi)
    D = A+beta*beta.T
    for j in J:
        v = psi[:, j]+alt(omega-omega[j]*e[j])*D[:, j]
        vanishes(beta[j]*(old[j]-P[j])-wedge(e[j], v))
        assert wedge(e[j], alt(e[j])*D[:, j]) != zeros(3)
    print("unprojected (6): exact; b cancels, coefficient on P is I")

    rho = symbols("rho", nonzero=True)
    S = Matrix([[2, 1, 0], [1, 3, 1], [0, 1, 2]])
    E = S.row_join(zeros(3, 1)).col_join((rho*beta.T).row_join(Matrix([rho])))
    eta = diag(-1, -1, -1, 1)
    K = alt(omega).row_join(b).col_join(b.T.row_join(zeros(1)))
    X = E.inv()*K*eta*E.inv().T
    g = E.T*eta*E
    vanishes(X[:3, :3]+S.inv()*alt(omega)*S.inv().T)
    vanishes((X*g)[:3, 3]/rho**2-S.inv()*b/rho)
    print("both physical spatial blocks: independent of the time shift")


def endpoints():
    A = Matrix([[8, 2, 3], [2, 8, 2], [3, 2, 9]])
    beta = Matrix([1, 2, 4])
    D = A+beta*beta.T
    n = [-alt(e[j])*D[:, j]/beta[j] for j in J]
    assert all(D[i,j] and D[i,k]/beta[i] != D[j,k]/beta[j]
               for i,j in combinations(J, 2) for k in J if k not in (i,j))
    u = Matrix(symbols("u:3"))
    r, t = symbols("r t")
    p, q = Matrix(symbols("p:3")), Matrix(symbols("q:3"))
    for x in [*e, -e[1], e[0]-e[2], Matrix([2,3,4])]:
        proj = eye(3)-x*x.T/x.dot(x)
        # Difference of two low-frequency columns, with independent rotations.
        def entries(u, r, p):
            def v(j):
                w = wedge(e[j], 2*u+r*x[j]*n[j])+x[j]*alt(p)
                return Matrix([w[0,1],w[0,2],w[1,2]])
            return Matrix.hstack(*(v(j) for j in J)).T
        z = proj*(entries(u,r,p)-entries(zeros(3,1),t,q))
        z = z.reshape(9,1).col_join(Matrix([x.dot(u)]))
        vanishes(z.jacobian([*p,*q]))
        cols = z.jacobian([*u,r,t])
        assert cols.rank() == 3+cols[:,3:].rank()
        if x == e[0]:
            assert cols.rank() == 3
    print("endpoint difference: u determined; rotation need not be recovered")


def flux_and_scale():
    X, Y, Z = [Matrix(3, 3, symbols(t+":9")) for t in ("x", "y", "z")]
    C = lambda x: x.cofactor_matrix()
    vanishes(C(Z-Y)-C(X-Y)-(C(Z-Y)-C(Y-X)))
    # Commuting a variable left factor pays precisely the backward increment.
    R, T = Matrix([[1,2,3],[0,2,1],[4,1,2]]), diag(2,3,1)
    vanishes(R*(C(Z-Y)-C(X-Y))-(R*C(Z-Y)-T*C(Y-X))-(T-R)*C(Y-X))
    assert C(eye(3))-C(-eye(3)) == zeros(3)
    assert C(eye(3))+C(-eye(3)) != zeros(3)
    print("cofactor: signed discrete divergence and coefficient error exact")
    a = Q(497,1000)
    p = Q(500,497)
    assert 2*a*p == 1 and 2*a*Q(1006,1000)<1
    for j in range(1000,1497):
        m = int(p*j)
        assert 0 <= j-2*a*m < 2*a
        assert 2**(m-j)-1 == sum(2**k for k in range(m-j))
        # Sum of 1/l has a uniform lower bound. In the example
        # amplitude^2 times interval length = l^(-2).
        assert Q(m-j+1,m)>=Q(3,500)
        assert 2*Q(1,4)+Q(3,2)==2
    print("critical ratio 500/497; 1.006 fails; lower bound 3/500 for harmonic block")



def metric_minors():
    U = Matrix([[2,1,1], [1,3,0], [1,1,2]])
    R = Matrix([[0,-1,0], [1,0,0], [0,0,1]])
    assert U.det() > 0 and (R.T*R == eye(3))
    C = lambda x: x.cofactor_matrix()
    K = lambda i,dq: Matrix(3,3, lambda k,j:
        (dq[i][j,k]+dq[j][i,k]-dq[k][i,j])/2)
    # Symmetric derivative in the last two slots, arbitrary first slot.
    B = [Matrix(3,3,lambda k,j: symbols(f"a{k}{min(i,j)}{max(i,j)}"))
         for i in J]
    dq = [U.T*z+z.T*U for z in B]
    for i in J:
        L = K(i,dq)
        vanishes(L-U.T*B[i])
        left = (C(R*U).inv()*C(2*R*B[i]))[:,i]/2
        right = 2*(C(U.T*U).inv()*C(L))[:,i]
        vanishes(left-right)
        assert any(w != 0 for w in left)
    assert Q(497,1000)+Q(596,1000)>1
    # A single direction and two independent directions on the same star.
    n, m = e[0]+e[1], e[0]+e[2]
    v, w = e[0], e[1]
    D = lambda l, a: [l[i]*(a*l.T+l*a.T) for i in J]
    x, y = D(n,v), D(m,w)
    for i in J:
        vanishes(K(i,x)-n[i]*v*n.T)
        vanishes(C(K(i,x)))
    assert C(K(0,[p+q for p,q in zip(x,y)]))[:,0] == e[2]
    print("midpoint Koszul identity: all minors, common rotation, one vs two profiles")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    variable_coefficient()
    endpoints()
    flux_and_scale()
    metric_minors()
