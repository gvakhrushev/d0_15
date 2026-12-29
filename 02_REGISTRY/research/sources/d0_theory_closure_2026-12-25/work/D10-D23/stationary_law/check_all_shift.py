"""Exact checks for ALL_SHIFT_RU.md. Run with python3 -B and SymPy."""
from itertools import product
from sympy import Matrix, Rational as Q, diag, expand, eye, ones, sqrt, symbols, zeros

J = range(3)
ALL = range(4)
M = eye(3)
e = [M[:,i] for i in J]
E = [eye(4)[:,i] for i in ALL]
basis = [(i,j) for i in J for j in range(i+1)]


def wedge(a, b):
    return a*b.T-b*a.T


def ext(a):
    return a.col_join(Matrix([0]))


def zero(p):
    if isinstance(p, Matrix):
        return all(expand(x) == 0 for x in p)
    return expand(p) == 0


def cyc(i):
    return (i+1)%3, (i+2)%3


def geometry(A, v):
    # At u=epsilon=1. The two derivative contributions carry the same
    # epsilon**2/u**2 as the two quadratic contributions.
    a = A*v
    assert all(a[i]*v[i] == 1 for i in J)
    C = lambda i,j,k: 2*(M[i,j]*a[k]+M[i,k]*a[j]-A[j,k]*v[i])
    def ric(i, j):
        linear = sum(-a[k]*C(k,i,j)+a[j]*C(k,i,k) for k in J)
        quad = sum(C(k,k,l)*C(l,i,j)-C(k,j,l)*C(l,i,k)
                   for k,l in product(J,repeat=2))
        return linear+quad
    R = Matrix(3,3,ric)
    T = v*v.T-A.inv()
    assert R == 6*(a*a.T-A)
    assert A.inv()*R*A.inv() == 6*T
    assert (A*T).diagonal() == zeros(1,3)
    assert (A*T).trace() == 0 and T != zeros(3)
    assert all(A[:i,:i].det()>0 for i in (1,2,3))
    return T


def fit(A, T):
    x = symbols("x:12")
    pp, nn = [], []
    balance = zeros(3)
    for m in J:
        j,k = cyc(m)
        p,q,t,b = x[4*m:4*m+4]
        w = e[j].row_join(e[k])
        P = w*Matrix([[p,q],[q,t]])*w.T
        N = w*Matrix([[b,Q(1,2)],[Q(1,2),b]])*w.T
        pp.append(P)
        nn.append(N)
        balance[m,:]=(A*(P-2*N))[m,:]
    delta = sum(pp,zeros(3))-sum(nn,zeros(3))-T
    balance -= Q(4,3)*A*T
    eq = Matrix([delta[i,j] for i,j in basis]
                +[balance[i,j] for i in J for j in J if i!=j])
    D = eq.jacobian(x)
    sol = dict(zip(x, -D.inv()*eq.subs(dict.fromkeys(x,0))))
    assert zero(eq.subs(sol))
    P = [p.subs(sol) for p in pp]
    N = [p.subs(sol) for p in nn]
    for m in J:
        j,k = cyc(m)
        for B in (P[m],N[m]):
            assert B[j,j]>0 and B[j,j]*B[k,k]>B[j,k]**2
    return P,N,D.det()


def moments(A,T,P,N):
    # Direct two internal contractions, including their signs and traces.
    G = -A
    combined = zeros(3)
    passive = zeros(3)
    y = zeros(3)
    for m in J:
        Em = e[m]*e[m].T
        for K,R,r in ((P[m],M-Q(3,2)*Em,1),(-N[m],-M/2+Q(3,2)*Em,-Q(1,2))):
            assert R*K==r*K
            combined += K
            passive += G*K
            y += R*G*K/r
    assert combined==T
    assert passive==G*T and passive+y==zeros(3)
    assert sum(v**2 for v in passive)>0
    assert passive.trace()==0 and y.trace()==0
    return sum(v**2 for v in passive)


def carriers():
    # Real characters with sine divided by sqrt(3) until the Gram check.
    def pair(k,n,j):
        i = sum(a*b for a,b in zip(k,n)) % 3
        return (1,-Q(1,2),-Q(1,2))[i], (-1)**j*(0,Q(1,2),-Q(1,2))[i]
    def row(n,j):
        out = []
        for m in J:
            i,l=cyc(m)
            out.extend(pair(e[m],n,j))
            for sign in (1,-1):
                out.append(pair(e[i]-sign*e[l],n,j)[0])
        return Matrix(out)
    for j in (0,1):
        gram = zeros(12)
        for n in product(range(3),repeat=3):
            w = row(n,j)
            assert w==row(tuple(2*a for a in n),j+1)
            gram += w*w.T
        assert gram*diag(*([1,3,1,1]*3))==Q(27,2)*eye(12)


def wave(A, n, c, ratio):
    # C2 blocks and (17). Time component and all spatial W_r vanish.
    g = diag(-A,7)
    r = [1-Q(3,2)*n[i]**2 for i in J]+[1]
    s = [sqrt(3)*a/2 for a in n]+[0]
    t = [sqrt(3)*a for a in n]+[0]
    C = [(a+1)/2 for a in r]
    z = ext(c)
    d = ratio*c
    X = wedge(ext(d),E[3])
    W = [zeros(4) for _ in J]+[X]
    L0 = sum(s[i]*W[j][i,j] for i,j in product(ALL,repeat=2))
    d0 = sum(s[i]*z[i] for i in ALL)
    assert zero(L0) and zero(d0)
    assert zero(sum((C[i]-sum(C))*s[i]*z[i] for i in ALL))
    for i,a in product(ALL,repeat=2):
        assert zero(2*sum(s[i]*W[l][a,l]+s[l]*W[i][l,a] for l in ALL)
                    +s[i]*C[a]*z[a])
    def boost(i,m):
        F = wedge(E[m],E[3])
        H = F*g
        return sum(2*(H*W[j]-W[j]*g*F)[i,j]
                   +r[j]*(H[i,j]*z[j]-H[j,j]*z[i])
                   -t[i]*s[j]*(H[i,i]*z[j]-H[j,i]*z[i])/2 for j in ALL)
    assert all(zero(boost(i,m)) for i,m in product(J,repeat=2))
    R = diag(*r[:3])
    assert zero(Matrix([boost(3,m) for m in J])-A*R*c)
    def form(D,w):
        return sum((W[i]*D*W[j]-W[j]*D*W[i])[i,j]
                   +r[j]*((W[i]*D)[i,j]*w[j]-(W[i]*D)[j,j]*w[i])
                   for i,j in product(ALL,repeat=2))
    for i in ALL:
        assert zero(form(g,E[i])-ext(R*A*d)[i])
    D = Matrix(4,4,lambda i,j:symbols(f"a{min(i,j)}{max(i,j)}"))
    assert zero(form(D,z)+(d.T*D[:3,:3]*R*c)[0])
    assert zero(form(D,z)- (Q(1,2) if ratio==-Q(1,2) else -Q(1,16))*(c.T*D[:3,:3]*c)[0])
    # Differentiate the fast part directly for a general frame matrix H.
    def mix(X,g,z):
        return sum(r[l]*((X*g)[3,l]*z[l]-(X*g)[l,l]*z[3]) for l in ALL)
    H = Matrix(4,4, symbols("h:16"))
    M0 = H[:3,:3]
    tr = H.trace()
    HX = H*X+X*H.T
    dg = H.T*g+g*H
    frame = tr*mix(X,g,z)+mix(X,dg,z)-mix(HX,g,z)-mix(X,g,H*z)
    angle = mix(HX-tr*X,g,z)
    start = mix(X,g,H*z-tr*z)
    assert zero(frame+angle+start-mix(X,dg-tr*g,z))
    assert zero(angle-(M0*d-M0.trace()*d).dot(A*R*c))
    assert zero(start-(M0*c-tr*c).dot(R*A*d))
    # Raw mixed term. Each ordered planar loop contributes the linear
    # displacement -L(midpoint) of each of its sides. Correlate with z
    # at the initial vertex, retaining the cosine at the displaced side.
    raw = 0
    for i in J:
        for j,k in ((i,3),(3,i)):
            for a,b in product((-1,1),repeat=2):
                pos = zeros(4,1)
                shift = zeros(4,1)
                for axis,sgn in ((j,a),(k,b),(j,-a),(k,-b)):
                    end = pos+sgn*E[axis]
                    if axis==3:
                        corr = 1 if pos[i]==0 else r[i]
                        shift -= sgn*corr*X*g*(pos+end)/2
                    pos = end
                assert pos==zeros(4,1)
                raw += a*b*(shift[j]*z[k]-shift[k]*z[j])/32
    assert zero(4*raw-form(g,z))


def main():
    A = 6*eye(3)-ones(3)
    v = ones(3,1)/sqrt(3)
    T = geometry(A,v)
    P,N,det = fit(A,T)
    assert det==-2
    assert P[0][1:,1:]==Matrix([[11,7],[7,11]])/9
    assert N[0][1:,1:]==Matrix([[7,3],[3,7]])/6
    mass = moments(A,T,P,N)
    print("center: determinant",det,"passive contraction",mass)
    # Check an off-center rational background, without permutation symmetry.
    B = Matrix([[0,-1,-Q(99,100)],[-1,0,-Q(101,100)],[-Q(99,100),-Q(101,100),0]])
    v = Matrix([Q(4,7),Q(7,12),Q(3,5)])
    for i in J:
        B[i,i]=(1/v[i]-(B*v)[i])/v[i]
    T = geometry(B,v)
    P,N,det = fit(B,T)
    assert det!=0 and moments(B,T,P,N)>0
    print("off-center: Ricci, positive blocks, internal cancellation")
    carriers()
    print("twelve real carriers: storage and Gram matrix on all 27 sites")
    a,b = symbols("a b")
    for m in J:
        i,j = cyc(m)
        wave(B,e[m],a*e[i]+b*e[j],-Q(1,2))
        for sign in (1,-1):
            wave(B,e[i]-sign*e[j],a*(e[i]+sign*e[j]),-Q(1,8))
    print("nine frequencies: shifted form, free rows, passive residual, raw mixed loops")


if __name__ == "__main__":
    main()
