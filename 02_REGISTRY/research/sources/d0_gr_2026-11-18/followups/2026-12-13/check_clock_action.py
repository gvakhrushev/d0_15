"""Finite controls for IF1-235. No identification of physical tariffs."""
from fractions import Fraction
from math import sqrt, log, asin, sin

import numpy as np

p = (sqrt(5)-1)/2
a = sqrt(p)
I = np.eye
J = np.array([[0.,-1.],[1.,0.]])
Z = np.diag([1.,-1.])
CX = I(4)[[0,1,3,2]]
G = a*I(2)+p*J
rng = np.random.default_rng(334)
inv = np.linalg.inv
norm = np.linalg.norm


def need(test, label):
    if not test:
        raise ArithmeticError(label)


def close(x, y, label, tol=2e-10):
    need(np.allclose(x,y,atol=tol,rtol=tol),label)


def mm(x, *others):
    # Direct contraction for small matrices, independent of the BLAS backend.
    for y in others:
        x = np.einsum("ij,jk->ik", x, y, optimize=False)
        need(np.isfinite(x).all(), "finite matrix product")
    return x


def herm(x, f):
    v,u = np.linalg.eigh(x)
    return mm(u * f(v), u.conj().T)


def positive(n):
    x = rng.normal(size=(n,n))+1j*rng.normal(size=(n,n))
    return I(n) + mm(x.conj().T, x) / n


def clock(g):
    # Two births separated by a square stage. Last stage is a real CX.
    v = g[:,[0]]
    steps = [v,g,np.kron(I(2),v),CX,np.kron(I(2),g),CX]
    widths = [s.shape[1] for s in steps]
    d = sum(widths)
    ends = np.cumsum([0]+widths)
    e = [I(d)[:,x:y] for x,y in zip(ends,ends[1:])]
    T = np.zeros((d,d))
    for i,f in enumerate(steps[:-1]):
        T += mm(e[i + 1], f, e[i].T)
    b1,b2 = steps[0],steps[2]
    R = mm(e[0], mm(b2, b1).T) + mm(e[1], I(2) - mm(b1, b1.T), b2.T) + mm(e[3], I(4) - mm(b2, b2.T))
    T += mm(R, steps[-1], e[-1].T)
    close(mm(T.T, T), I(d), 'G5 unitary')
    # Independent IF22 decomposition. Distribute terminal addresses by last one.
    raw = np.zeros_like(T)
    bit = I(2)[:,[0]]
    for i,(x,y) in enumerate(zip(widths,widths[1:])):
        raw += mm(e[i + 1], np.kron(I(x), bit) if x != y else I(x), e[i].T)
    for col,(j,row) in enumerate([(0,0),(3,1),(1,1),(3,3)]):
        raw += np.outer(e[j][:,row],e[-1][:,col])
    close(mm(raw.T, raw), I(d), 'every closing column')
    def slot(j,m):
        return I(d) + mm(e[j], m - I(m.shape[0]), e[j].T)
    direct = mm(slot(1, g), slot(3, CX), slot(4, np.kron(I(2), g)), slot(5, CX))
    controlled = I(4)
    controlled[np.ix_([0,2],[0,2])] = g.T
    peel = slot(5, mm(controlled, np.kron(I(2), g.T)))
    put = mm(slot(1, g), slot(3, np.kron(I(2), g)))
    close(mm(put, raw, peel, direct), T, 'IF22 full closure, both birth details')
    return T,e


def power(x,n):
    if n<0:
        return power(inv(x),-n)
    return mm(I(len(x)), *([x]*n))


def test_forms(T,e):
    n = len(T)
    S = sum((mm(x, positive(x.shape[1]), x.T) for x in e))
    D = mm(S, S)
    A = mm(S, T, S)
    L = mm(inv(A.conj().T), A)
    close(L, mm(inv(S), T, T, S), 'IF7')
    W = 3*D
    for x in e:
        P = mm(x, x.T)
        r = 2*P-I(n)
        for m in [L, r, mm(inv(A), r, A)]:
            close(mm(m.conj().T, W, m), W, 'IF6')
        for k in [-7,-2,-1,0,1,2,5,6]:
            h = mm(inv(A), P, A) if k % 2 else P
            u = power(L,k//2)
            t = power(T,k)
            close(mm(inv(u), h, u), mm(inv(S), t.T, P, t, S), 'IF10')
    root = herm(W,np.sqrt)
    w2 = mm(A.conj().T, inv(W), A)
    mid = mm(root, herm(mm(inv(root), w2, inv(root)), np.sqrt), root)
    close(mid,D,'IF9')
    X = np.array([[0.,.8],[.8,0.]])
    S = np.diag([2.,1.])
    A = mm(S, Z, S)
    M = herm(mm(S, herm(-X, np.exp), S), lambda x: 1 / np.sqrt(x))
    T2 = mm(M, A, M)
    close(mm(T2.T, T2), I(2), 'IF2')
    need(T2[1,0]**2>.01,'IF3 moving cut required')
    W = positive(2)
    h = herm(W,np.sqrt)
    mid = mm(h, herm(mm(inv(h), A.T, inv(W), A, inv(h)), np.sqrt), h)
    close(mm(A.T, inv(mid), A), mid, 'IF9 noncommuting mean')
    bad = np.array([[1.,3.],[0.,1.]])
    need(max(abs(np.linalg.eigvals(mm(inv(bad.T), bad)))) > 1.1, 'IF6 impossible L')


def heat_trace(T,beta):
    parts = np.repeat([0,1,2],[9,11,13])
    adj = (parts[:,None]!=parts[None,:]).astype(float)
    w = (adj.sum(axis=0)+2)**(-.5)
    B,C = adj*np.outer(w,w),np.diag(w*w)
    def trace(t):
        eig = np.linalg.eigvalsh(I(33)-B-2*t.real*C)
        return np.exp(-beta*eig).sum()
    return 359*len(T)+2*sum(trace(t) for t in np.linalg.eigvals(T))


def test_heat():
    # Repeated eigenvalue of L with both roots and oblique eigenspaces.
    t = np.exp(1j*np.array([.35,.35,.35,1.4]))*np.array([1,1,-1,-1])
    T = np.diag(t)
    S = positive(4)
    A = mm(S, T, S)
    L = mm(inv(A.conj().T), A)
    roots = []
    for val in [t[0],-t[3]]:
        _,sing,right = np.linalg.svd(L-val**2*I(4))
        Y = right.conj().T[:,sing<1e-9]
        B = mm(val.conjugate() * Y.conj().T, A, Y)
        close(B,B.conj().T,'IF12 form')
        eig = np.linalg.eigvalsh(B)
        need(min(abs(eig))>.001,'IF12 no kernel')
        roots.extend(val*np.sign(eig))
    close(heat_trace(np.diag(roots),2*p*p),heat_trace(T,2*p*p),'IF12 heat')
    need(abs(sum(roots)-sum(t))<1e-9,'IF12 signed spectrum')
    need(abs(heat_trace(T,2*p*p)-heat_trace(-T,2*p*p))>.001,'sign matters for heat')


def test_ledger():
    # Rational endpoint bounds for the scalar inequalities on the whole collar.
    F = Fraction
    lo,hi = F(618033988749894848,10**18),F(618033988749894849,10**18)
    need(lo**2+lo<1<hi**2+hi,'Golden bracket')
    x,y = lo**2,hi**2
    for _ in range(9):
        x,y = 4*x*(1-y),4*y*(1-x)
    need(F(6,100)<2*x*lo**7<6*y*hi**7<F(21,100),'IF15 collar')
    need(x<sin(512*asin(p))**2<y,'visibility')
    need(F(786,1000)**2 < lo < hi < F(787,1000)**2,'a')
    need(F(1,2)+F(786,1000)*lo > F(100,106),'IF15 separation')
    qmax = hi**2+hi**3*F(21,100)
    need(qmax < F(1,2) and hi/(1-qmax)<F(112,100)**2,'A0')
    need(lo**3/qmax>F(68,100)**2,'A1')
    need(F(12,100)*F(70,100)*F(53,100)*F(168,100)>F(74,1000),'delta')
    need(2*F(112,100)/500 < (F(70,1000)-F(1,500))**2,'IF19')
    # Evaluate both real embeddings, real controlled reader and tail, all outputs.
    def output(cosine):
        g = cosine*I(2)+p*J
        born = g[:,0]
        # Three G calls on the event wire after birth and its paid inverse.
        A = np.linalg.matrix_power(g,3)
        pre = np.kron(A@born,np.kron(born,born))
        post = np.kron(A.T@Z,I(4))@np.kron(CX,I(2))@pre
        encoder = CX@np.kron(I(2),g)@CX
        y = np.kron(I(2),encoder)@post
        return y.reshape(2,2,2).transpose(1,2,0).reshape(4,2), A.T@Z@A
    y,W = output(a)
    ys,Ws = output(-a)
    v = G[:,0]
    Q = (1-v@W@v)/2
    q = p*p+p**3*Q
    close(norm(y[2])**2,q,'NPS10')
    close(y[3],0.,'forbidden 11')
    close(norm(ys[3]),0.,'conjugate forbidden 11')
    u,d = (a+p)/2,(a-p)/2
    Wsharp = Z@Ws@Z
    parity = np.kron(np.kron(Z,Z),Z)
    first = np.kron(G@v,u*v+d*Wsharp@v)
    second = u*v-d*Wsharp@v
    target = np.r_[first,second,0.,0.]
    actual = parity@ys.ravel()
    close(actual,target*np.sign(actual@target),'IF16 two sectors including tail')
    A0,A1 = a/sqrt(1-q),a*p/sqrt(q)
    aligned = A0*y.ravel()[:4]@first + A1*y[2]@second
    delta = 2*Q*(u*u*(A0+A1)-2*u*d*(A0-A1))
    f = a*sqrt(1-q)+a*p*sqrt(q)
    need(abs(aligned)<=f-delta+1e-12 and delta>0,'IF18')
    for b in [0,1,2]:
        H = I(8)
        i = 2*b
        H[i:i+2,i:i+2] = G@G
        Hs = I(8)
        Hs[i:i+2,i:i+2] = (-a*I(2)+p*J)@(-a*I(2)+p*J)
        close(parity@Hs@parity,H,'IF16 LC10 invariance')


def test_approx(T,e):
    N = len(e)
    beta,z = 2*p*p,2.**-20
    def action(t):
        c = mm(e[0].T,power(t,N),e[0]).item()
        return log(heat_trace(t,beta))/beta-log(1-z+z*c*c)
    B = action(T)
    for k in (3,5,8,12,18,24):
        b = 2**k
        h = 2*round((b*p/(1+a)-1)/2)+1
        l,m,d = b*b-h*h,2*b*h,b*b+h*h
        need(l*l+m*m==d*d,'IF21 integer triple')
        n,short,long = 0,1,0
        while n%3 or short<l+m:
            n,short,long = n+1,short+long,short
        need((short-l-m)%2==(short-d)%2==long%2==0,'IF22 paired remainder')
        close(short*p**n+long*p**(n+1),1.,'IF22 all leaves')
        g = (l*I(2)+m*J)/d
        need(norm(g-G,2)<=2/b,'IF21 gate')
        if k==3:
            leaves = [I(2)]*l + [J]*m + [I(2),-I(2)]*((short-l-m)//2)
            rest = [I(2),-I(2)]*(long//2)
            close(sum(leaves)*p**n+sum(rest)*p**(n+1),d*p**n*g,'IF22 short/long')
        t,_ = clock(g)
        need(norm(t-T,2)<=6*2/b,'IF23')
        bound = (2/22+2*z/(1-z))*6*2/b
        need(abs(action(t)-B)<bound,'IF24 full action')


def test_stage_prices(T,e):
    def scalar(values):
        return sum(v*mm(x,x.T) for x,v in zip(e,values))
    H=scalar([.3,.3,.7,.3,-.5,.8])
    logs=scalar([.3,.5,.5,-.1,.15,.55])
    close(H+mm(T.T,H,T),2*logs,'IF26 wrap and every stage')
    X=scalar([1.5,.9,.7,.5,.75,3.])
    Y=mm(X,herm(logs,np.exp))
    S=sum(mm(x,positive(x.shape[1]),x.T) for x in e)
    D=mm(X,S,herm(H,np.exp),S,X)
    R=herm(D,lambda v:v**(-.5))
    U=mm(R,X,S,T,S,Y,R)
    close(U,T,'IF27 input and output scales')
    close(mm(U.conj().T,U),I(len(T)),'IF27 unitary')
    c=mm(e[0].T,power(T,len(e)),e[0]).item()
    need(abs(c)>1.e-5 and len(e)%2==0,'IF26 even route')
    # Inconsistent surcharge on the final gate, all address blocks.
    cols=[]
    for x in e:
        for v in x.T:
            for w in x.T:
                b=np.outer(v,w)
                cols.append((b+mm(T.T,b,T)).ravel())
    design=np.column_stack(cols)
    target=mm(e[-1],e[-1].T).ravel()
    fit=np.linalg.lstsq(design,target,rcond=None)[0]
    need(norm(mm(design,fit[:,None])[:,0]-target)>.01,'IF26 obstructed')
    phases=scalar(np.exp(1j*np.array([.9,1.,1.2,.1,.4,.7])))
    V=mm(T,phases)
    L=len(e)-3
    for j in range(1,L):
        close(np.trace(power(V,j)),0.,'IF37 short winding')
    close(abs(mm(e[0].T,power(V,len(e)),e[0]).item()),abs(c),'IF34 phases')
    beta=2*p*p
    x=2/55
    budget=176/359*x**L/(6*(1-x*x)*(1-x/L))
    need(abs(log(heat_trace(V,beta)/heat_trace(T,beta)))/beta<=2*budget,'IF37 heat')


def test_predictions():
    # Different unitary frames on each width. Complex conjugation is invisible.
    def frame(n):
        x=rng.normal(size=(n,n))+1j*rng.normal(size=(n,n))
        return np.linalg.qr(x)[0]
    def adj(x):
        return x.conj().T
    def ray(y):
        return mm(y,adj(y))/norm(y)**2
    def back(U,y):
        return mm(adj(U),ray(y),U).conj()
    def reading(P,x):
        return np.trace(mm(P,ray(x)))
    v=G[:,[0]]
    A,B=frame(2),frame(4)
    g1=[G,np.diag([1,1j])]
    g2=[np.kron(G,I(2)),np.kron(I(2),G),CX,I(4)[[0,3,2,1]],np.diag([1,1,1j,1j])]
    def table(Q,gates):
        return [(0.4+0.1*i)*np.exp(1j*i)*mm(Q,u.conj(),adj(Q))
                for i,u in enumerate(gates)]
    w1,w2=table(A,g1),table(B,g2)
    P=np.diag([0.,0.,1.,1.])
    E=mm(B,P,adj(B))
    birth=np.kron(I(2),v)
    W=.7j*mm(B,birth,adj(A))
    close(mm(adj(W),W),.49*I(2),'IF33')
    ref=mm(birth,v)
    h=mm(W,A,v)
    close(back(B,h),ray(ref),'IF34 passive')
    for i in range(32):
        z,y=v,mm(A,v)
        for j in rng.integers(2,size=i%9):
            z,y=mm(g1[j],z),mm(w1[j],y)
        close(back(A,y),ray(z),'IF29')
        z,y=mm(birth,z),mm(W,y)
        close(back(B,y),ray(z),'IF32 cross-width')
        for j in rng.integers(5,size=i+1):
            z,y=mm(g2[j],z),mm(w2[j],y)
            close(reading(E,y),reading(P,z),'IF28')
            close(back(B,y),ray(z),'IF30')
        close(reading(ray(h),y),reading(ray(ref),z),'IF34 all histories')
    # Operator orbit of the same terminal bit, and the birth input square.
    def span(seed,letters,limit):
        mats=[seed]
        for _ in range(limit):
            start=len(mats)
            for v0 in mats[:start]:
                for u in letters:
                    z=mm(adj(u),v0,u)
                    if np.linalg.matrix_rank(np.array(mats+[z]).reshape(len(mats)+1,-1),
                                             tol=1.e-9)>len(mats):
                        mats.append(z)
            if len(mats)==start:
                break
        return len(mats)
    need(span(P,g2,15)==16,'IF31 fixed detector spans')
    need(span(ray(np.kron(v,v)),[np.kron(adj(u),adj(u)) for u in g1],8)==9,
         'IF31 symmetric square')
    u=mm(g2[3],g2[2],g2[0])
    w=mm(w2[3],w2[2],w2[0])
    close(np.trace(u),a-p,'IF35 three native calls')
    close(4*abs(np.trace(w))**2/np.trace(mm(adj(w),w)),1-2*a*p,'IF35')
    S=positive(4)
    w=mm(inv(S),w,S)
    close(np.trace(w)*np.trace(inv(w)),1-2*a*p,'IF36 similarity')
    alt=mm(g2[3],g2[2],np.kron(-a*I(2)+p*J,I(2)))
    close(np.trace(alt)**2,1+2*a*p,'IF36 conjugate')
    hidden=mm(np.kron(I(2),Z),ref)
    close(reading(ray(ref),hidden),p**6,'sealed phase')
    close(reading(P,ref),reading(P,hidden),'unchanged live bit')
    tilted=mm(I(4)+P,ref)
    need(abs(reading(P,tilted)-reading(P,ref))>.1,'relative price is visible')


def test_memory():
    from math import comb,log1p,expm1
    # Gram kernels on symmetric powers and the subset contrast.
    for d,k in [(2,1),(2,2),(3,2)]:
        q=comb(d+k-1,k)
        x=rng.normal(size=(q*q+8,d))+1j*rng.normal(size=(q*q+8,d))
        x/=norm(x,axis=1)[:,None]
        kernel=abs(mm(x,x.conj().T))**(2*k)
        need(np.linalg.matrix_rank(kernel,tol=1.e-10)==q*q,'IF41 rank')
    for m in range(1,6):
        h,u=Fraction(1,12),Fraction(1,3)
        def g(t):
            return (t*t+2*t**4)/3
        def bits(i):
            return bin(i).count('1')
        value=sum((-1)**(bits(i)+bits(j))*g(u+h*bits(i&j))
                  for i in range(2**m) for j in range(2**m))
        expect=sum((-1)**(m-j)*comb(m,j)*g(u+j*h) for j in range(m+1))
        need(value==expect and value>=0,'IF42-43 finite differences')
    zeta=(a+1j*p)**2
    close(zeta+1/zeta,4*p-2,'IF44')
    need(-4/p-2 < -2,'IF44 conjugate')
    for j in range(20):
        q=power(G,j+1)[1,0]**2
        close(q,.5-.5*(zeta**(j+1)).real,'IF44 port')
    z=2.**-20
    def price(t):
        return -4*log1p(z*t/(1-z))   # constant cancels on each chord
    for k in (1,2,7):
        for b in (0.,.2,1.):
            def F(t):
                return b*t+(1-b)*t**k
            def scale(t):
                return (1-z+z*t)/(1-z+z*F(t))*(b+(1-b)*k*t**(k-1))
            for s in (1.e-4,.2,.9):
                old=.47
                x=s*old
                need(0<scale(x) and x**k<=F(x)+1.e-15 and F(x)<=x+1.e-15,'IF45')
                need(scale(s)/scale(x)<=(1-z)**(-2)*old**(1-k),'IF48')
                y=x*1.01
                c=k-1+(1+k)*z/(1-z)
                defect=abs((price(F(y))-price(F(x)))/scale(x)/(price(y)-price(x))-1)
                need(defect<=expm1(c*log(1.01))+1.e-10,'IF47 relative gain')
    v=G[:,[0]]
    D=I(2)-mm(v,v.T)
    S=np.kron(D,I(2))+np.kron(I(2),D)
    close(np.linalg.eigvalsh(S),[0.,1.,1.,2.],'IF49 simple kernel')
    close(np.linalg.eigvalsh(np.kron(S,I(2)))[:3],[0.,0.,1.],'IF49 memory')
    for U,want in [(I(2),.5),(np.array([[1.,1.],[1.,-1.]])/sqrt(2),.25)]:
        close(mm(U,U.T)/2,I(2)/2,'IF50 equal mixtures')
        close(np.sum(U[0]**4)/2,want,'IF50 different memory')
        close(np.sum(U[0]**2)/2,.5,'IF51 ordinary overlap')


def test_single_branch():
    # IF52-55. The derivative is allowed inside a projector in this test only.
    P=I(4)[:,:2]
    P=mm(P,P.T)
    E=I(4)-np.diag([0.,0.,0.,1.])
    V=np.array([[.6,0.],[0.,1.],[.8,0.],[0.,0.]])
    Q=mm(V.T,P,V)
    T=mm(V,V.T)
    Z=mm(P,T)-mm(T,P)
    close(mm(E,Z,E),Z,'IF54 support')
    close(mm(V.T,mm(P,Z)-mm(Z,P),V),2*mm(Q,I(2)-Q),'IF54 derivative')
    # Rotating the perfect and failed columns together with a varying M.
    T=np.array([[0.,-1.],[1.,0.]])
    Q=np.diag([1.,0.])
    F=np.array([[.3,.4],[.4,-.2]])
    dM=2*F
    dH=mm(F,Q)+mm(Q,F)+mm(T,Q)-mm(Q,T)
    z=.2
    close(np.trace(mm(inv((1-z)*I(2)+z*Q),dH)),
          np.trace(mm(Q,dM)),'IF55 projector blocks')

    def adj(m):
        return m.conj().T

    def sym(m):
        return (m+adj(m))/2

    def rand(n,k):
        return rng.normal(size=(n,k))+1j*rng.normal(size=(n,k))

    s=3
    U=np.linalg.qr(rand(6,s))[0]
    # The other branch is a rank-two contraction. B has an extra input.
    V=mm(rand(6,2),rand(2,s))
    V=V/norm(V,2)
    B=np.diag([.8,.45,.12])
    B=np.column_stack([B,np.zeros(s)])
    L=rand(3,6)
    L=L/norm(L,2)
    for q in (p**2,.44,.5):
        alpha,beta=sqrt(p*(1-q)),sqrt(p**3*q)
        da,db=-alpha/(2*(1-q)),beta/(2*q)
        lo,hi=-2*(da+db)/(alpha+beta),-2*(da-db)/(alpha-beta)
        A=alpha*U+beta*V
        dA=da*U+db*V
        C=mm(L,A,B)
        M=mm(adj(U),A)
        D=sym(mm(adj(U),dA))
        for z in (.2,2**-20):
            R=inv((1-z)*I(4)+z*mm(adj(C),C))
            Q=z*mm(B,R,adj(B))
            w=z*np.trace(mm(R,adj(C),C)).real
            m=mm(M,Q)
            need(norm(m-mm(Q,M))>z*1.e-3,'IF59 noncommuting input')
            K=np.linalg.solve(np.kron(m,I(s))+np.kron(I(s),m.conj()),
                              (2*D).ravel()).reshape(s,s)
            close(K,adj(K),'IF59 Hermitian')
            X=mm(Q,K)
            close(sym(mm(M,X)),D,'IF59 equation')
            root=herm(Q,np.sqrt)
            Y=mm(root,K,root)
            y=np.linalg.eigvalsh(Y)
            need(-hi/2<=y.min() and y.max()<=-lo/2,'IF60 bounds')
            Z0=(mm(A,X)-dA)/alpha
            Z=mm(Z0,adj(U))-mm(U,adj(Z0))-mm(U,adj(U),Z0,adj(U))
            close(Z,-adj(Z),'IF61 skew')
            close(mm(Z,U),Z0,'IF61 tangent')
            ue=mm(L,A,root)
            close(norm(ue)**2,w,'IF62 weight')
            def slope(d):
                return -2*z*np.trace(mm(R,adj(C),L,d,B)).real
            dboth=slope(dA)+slope(alpha*mm(Z,U))
            close(dboth/w,-2*np.trace(mm(adj(ue),ue,Y))/w,'IF62 trace')
            need(0<lo<=dboth/w<=hi,'IF58 sign')
            size=sqrt(s)*(abs(da)+abs(db))
            need(norm(X)<=(size/(alpha/sqrt(2)-beta)),'IF63 X')
            need(norm(Z)<=sqrt(2)/alpha*((alpha+beta)*norm(X)+size),'IF63 Z')
            need(norm(Z)<=sqrt(2)*norm(Z0),'IF63 block bound')

    q=.44
    alpha,beta=sqrt(p*(1-q)),sqrt(p**3*q)
    z=.2
    for k,sign in [(0,1),(3,-1)]:
        def price(t):
            c=sqrt(p*(1-q-t))+sqrt(p**3*(q+t))*sin(k*t)
            return -log(1-z+z*c**2)
        slope=-2*z*alpha*(-alpha/(2*(1-q))+k*beta)/(1-z+z*alpha**2)
        close((price(1.e-5)-price(-1.e-5))/2.e-5,slope,'IF64 forced response')
        need(sign*slope>0,'IF64 sign reversal')


def test_sealed_prefix():
    # Work 1..5, live port 0. Use the same exact Z[a] arithmetic and
    # source-port routing as the HQ5 checker. No selected outcome.
    from collections import Counter
    import check_history_kernel as h
    S=('SourceI',0,6,7)
    b,d=('CX',5,0),('CX',0,1)
    w=tuple((op,*(j+1 for j in addr)) for op,*addr in h.W)
    last=max(i for i,g in enumerate(w) if g[0]=='G')
    need(w[last]==('G',5),'last axis')
    invs=h.literal((tuple(('T',i) for i in range(1,6)),))
    out=tuple(('G',i) for i in range(1,6))
    words=[]
    # Port and Spin columns are arbitrary. Test the inverse route and
    # both implementations of HY2 at every basis address.
    choices=[(S,S,b,d,d,b,S,S),(S,S,b,S,S,b,d,d)]
    for col in range(256):
        for i in range(1,6):
            wanted=h.P if (col>>i)&1 else h.neg(h.P)
            need(h.primitive(h.macro(('T',i)),col,h.A,h.P)
                 =={col:h.A,col^(1<<i):wanted},'actual inverse G')
        activity=[]
        for u,switch in enumerate(choices):
            x=col
            changed=[]
            for g in switch:
                y,=h.primitive((g,),x,h.A,h.P)
                changed.append(x!=y)
                x=y
            activity.append(changed)
            sign=h.neg(h.ONE) if u and (col>>5)&1 else h.ONE
            need(h.primitive(switch,col,h.A,h.P)=={col:sign},'HY2 all columns')
        need(activity[0]==activity[1],'matched path activity')
    a7=h.A
    for _ in range(3):
        a7=h.mul(a7,h.P)
    expected=(h.Z,h.mul(a7,h.plus(h.P,h.P)))
    for u,switch in enumerate(choices):
        core=w[:last]+switch+(w[last],)+switch+w[last+1:]
        word=invs+core+out
        words.append(word)
        need(Counter(g[0] for g in word)=={'G':17,'CX':50,'SourceI':28},'IF66 cost')
        for port in (0,1):
            for spin in range(4):
                col=port+64*spin
                vec=h.primitive(core,col,h.A,h.P)
                need(all((x & 193)==col for x in vec),'port and Spin unchanged')
                need(vec.get(col,h.Z)==expected[u],'IF66 exact passive amplitude')
                prob=h.Z
                for x in vec.values():
                    prob=h.plus(prob,h.mul(x,x))
                need(prob==h.ONE,'IF66 normalization')
    need(Counter(words[0])==Counter(words[1]),'same inventory by address')
    need(expected[1]!=h.Z,'IF66 nonzero alternative')
    print('PASS  exact sealed prefix, 95 calls, zero and 2 a^7 p')


def test_selection():
    from collections import Counter
    from itertools import product
    import check_history_kernel as h
    # Two controls 2,3, target 1, port 0, helper 4, Spin 6,7.
    S=('SourceI',0,6,7)
    b,d=('CX',1,0),('CX',0,4)
    switches=((S,S,b,d,d,b,S,S),(S,S,b,S,S,b,d,d))
    inventory=None
    for x,u in product(range(4),(-1,0,1)):
        word=()
        for l,nxt in ((0,1),(1,3),(3,2),(2,0)):
            k=u*(-1)**bin(l&x).count('1')
            for j in range(2):
                switch=switches[int(j>=1+k)]
                word+=switch+(('G',1),)+switch
            word+=(('CX',2 if l^nxt==1 else 3,1),)
        if inventory is None:
            inventory=Counter(word)
        need(inventory==Counter(word),'IF69 equal inventory')
        for bits in range(4):
            for target in (0,1):
                col=1+target*2+4*bits+16+128
                expected=h.primitive((('G',1),)*8 if bits==x and u else (),
                                     col,h.A,h.neg(h.P) if u<0 else h.P)
                need(h.primitive(word,col,h.A,h.P)==expected,'IF69 rotation on exact support')
    z=.2
    r=4
    errors=[]
    Wlo=[]
    for q in (.39,.47):
        f=sqrt(p*(1-q))+sqrt(p**3*q)
        s=f*f
        Jstar=-r*log(1-z+z*s)
        # Same effects. The perfect recovery pays more non-return work.
        W=np.array([.4,.39,.5 if q<.42 else .38])
        Jvals=-r*np.log(1-z+z*s*np.array([1.,0.,.97]))
        chosen=np.argmin(W+Jvals)
        D=Jvals[0]-Jstar+W[0]-W.min()
        errors.append((W[chosen]+Jvals[chosen]-Jstar,D))
        Wlo.append(W.min())
        need(-1.e-14<=errors[-1][0]-W.min()<=D+1.e-14,'IF70 sandwich')
        need(0<Jvals[1]-Jstar and D<Jvals[1]-Jstar and chosen!=1,'IF71 nonzero')
        need(r*s*(1-[1.,0.,.97][chosen])<=(1-z+z*s)*D/z+1.e-14,'IF71 trace')
        need(Jvals[2]-Jstar<=2*r*z*(1-sqrt(.97))/(1-z),'IF72 recovery')
    need(abs(errors[0][0]-errors[1][0])<=abs(Wlo[0]-Wlo[1])+
         max(e[1] for e in errors)+1.e-14,'IF73 different choices')
    print('PASS  equal inventories, exact supported rotations, price bounds')


def test_two_sector_clock(T,e):
    X=I(2)[::-1]
    H=np.diag([1.,p**3])
    R=X+p*J
    P,Q=(I(2)+X)/2,(I(2)-X)/2
    s=np.diag([1.,p**1.5])
    t=inv(s)
    other=-a*I(2)+p*J
    close(H,p*I(2)+p*p*Z,'IF74 normalizer')
    close(mm(R,R),p*I(2),'IB63')
    close(mm(H,R),p*p*X,'IF76 adjoint')
    close(mm(s,R,t),a*X,'IF76 metric')
    leaves=[np.kron(X,I(2)),np.kron(I(2),J),np.kron(Z,J)]
    weights=[p*p,p*p,p**3]
    raw=sum(w*r for w,r in zip(weights,leaves))
    h=np.kron(t,I(2))
    close(mm(h,raw,h),np.kron(P,G)+np.kron(Q,other),'IF74')
    need(norm(mm(P,H)-mm(H,P))>.4,'root on + fails IF1')
    need(norm(mm(X.T,H,X)-H)>.5,'X not an isometry in H')
    diff=sum(u*v*mm((r-w).T,r-w)/2 for u,r in zip(weights,leaves)
             for v,w in zip(weights,leaves))
    close(I(4)-mm(raw.T,raw),diff,'IF88')
    need(norm(diff)>.1,'raw differs from isometry')
    # All unordered splits in Z[p], p^2=1-p.
    powers=[(1,0)]
    for _ in range(10):
        x,y=powers[-1]
        powers.append((y,x-y))
    matches=[]
    for tree in ((2,2,3),(1,3,4)):
        for single in set(tree):
            pair=list(tree)
            pair.remove(single)
            x,y=pair
            prod=tuple(i-j for i,j in zip(powers[2*x],powers[2*y]))
            for target in (-1,1):
                if prod==powers[2*single+target]:
                    matches.append((tree,single,target))
    need(matches==[((2,2,3),2,1)],'IF75 unique cut')
    reflection=np.array([[a,-p],[-p,-a]])
    free=np.kron(G,P)+np.kron(reflection,Q)
    d=np.diag(p**np.array([.75,.75,-.75,2.25]))
    vals=np.sort(abs(mm(d,free,d)),axis=1)
    close(vals[:,:2],0.,'IF75 alternate support')
    close(np.sort(vals[:,2:].ravel()),[p**4]*2+[p*p]*4+[p]*2,'IF75 reflection')
    # Five signed maps per factor, with all inactive addresses present.
    n=len(T)
    factors=[]
    def weighted(active,rotate,perm):
        u=np.kron(I(2),perm)
        v=np.kron(I(2),active)
        maps=(u+np.kron(X,active),u+v,-u-v,u+np.kron(J,active),-u+np.kron(I(2),rotate))
        for w in maps:
            close(mm(w.T,w),I(2*n),'IF77 signed permutation')
            close(abs(w).sum(axis=1),1.,'IF77 one position')
        factors.append(p**3*sum(maps[:3])+p**4*sum(maps[3:]))
    def gate(k,idx,flip=False):
        v=e[k][:,idx]
        block=mm(v,v.T)
        weighted(block,mm(v,-J if flip else J,v.T),I(n)-block)
    def fixed(f):
        zero=np.zeros((n,n))
        weighted(zero,zero,f)
    gate(1,[0,1])
    fixed(I(n)+mm(e[3],CX-I(4),e[3].T))
    for pair in ([0,1],[2,3]):
        gate(4,pair)
    fixed(I(n)+mm(e[5],CX-I(4),e[5].T))
    for pair in ([0,1],[2,3]):
        gate(5,pair,True)
    gate(5,[0,2],True)
    join=np.zeros_like(T)
    for v,w in zip(e,e[1:]):
        ident=I(v.shape[1])
        injection=ident if v.shape==w.shape else np.kron(ident,I(2)[:,[0]])
        join+=mm(w,injection,v.T)
    for col,(j,row) in enumerate([(0,0),(3,1),(1,1),(3,3)]):
        join+=np.outer(e[j][:,row],e[-1][:,col])
    fixed(join)
    gate(1,[0,1])
    for pair in ([0,1],[2,3]):
        gate(3,pair)
    total=mm(np.kron(p*I(2)+p*p*Z,I(n)),*reversed(factors))
    scale=p**(3*len(factors))
    normstep=np.kron(t,I(n))/sqrt(scale)
    full=mm(normstep,total,normstep)
    alt,_=clock(other)
    close(full,np.kron(P,T)+np.kron(Q,alt),'IF77 actual G5')
    close(mm(full.T,full),I(2*n),'IF77 full norm')
    close((3*p**3+2*p**4)**len(factors)*(p+p*p),1.,'IF77 all leaves')
    beta,z=2*p*p,.12
    close(heat_trace(full,beta),heat_trace(T,beta)+heat_trace(alt,beta),'IF78 heat')
    def det(tick,base):
        c=mm(base.T,power(tick,len(e)),base)
        return np.linalg.det((1-z)*I(len(c))+z*mm(c.T,c))
    base=np.kron(I(2),e[0])
    close(det(full,base),det(T,e[0])*det(alt,e[0]),'IF78 both determinants')
    # Reconstruct the full root response from the raw sum, D eliminated.
    L=mm(inv(total.T),total)
    A0=mm(base,base.T)
    b=mm(base.T,power(L,-3),A0,power(L,3),base)
    c=mm(base.T,power(full.T,6),A0,power(full,6),base)
    close(np.trace(b),np.trace(c),'IF84 trace')
    close(np.linalg.det(b),np.linalg.det(c),'IF84 determinant')
    print('PASS  minimal three-leaf matrix, IF77 full signed clock, both actions')


def test_full_input():
    # Uniform constants for the LC10 collar, using test_ledger.
    F=Fraction
    boundary=F(899,1000)
    need(F(786,1000)**2*F(1618,1000)**2>2*boundary**2,'IF79 f_min')
    lo=F(12,100)*F(70,100)*(F(70,100)*F(168,100)-F(17,100)*F(44,100))
    need(lo>F(925,10000),'IF79 new delta')
    need(2*F(112,100)*F(1,10**7)<F(474,10**6)**2,'IF79 alignment')
    need(boundary*(1-boundary)+F(1,1000)+F(2,10**7)<F(92026,10**6),'IF79 square')
    need((boundary-F(1,10**7))**2>F(8,10),'IF82 floor')
    # Both paid inverse words from births precede the test.
    X=I(2)[::-1]
    P,Q=(I(2)+X)/2,(I(2)-X)/2
    def lift(g):
        prep=mm(Z,g,Z,g[:,[0]])
        close(prep,I(2)[:,[0]],'A90 paid preparation')
        return mm(np.kron(g,g),CX,np.kron(g,I(2)),np.kron(prep,prep))
    q0=p**3*(a+p)**2
    q1=p**3*(a-p)**2
    V=np.kron(P,lift(G))+np.kron(Q,lift(-a*I(2)+p*J))
    detector=np.kron(I(2),np.diag([0.,0.,0.,1.]))
    effect=mm(V.T,detector,V)
    close(effect,q0*P+q1*Q,'IF85 one projector')
    close(q0-q1,4*a*p**4,'IF85 gap')
    for eta in [P,Q,I(2)/2,positive(2)]:
        state=eta/np.trace(eta)
        observed=np.trace(mm(effect,state))
        close((q0-observed)/(4*a*p**4),np.trace(mm(Q,state)),'IF86')
    print('PASS  IF79 uniform bounds, IF85-86 readout and IF88')


def test_clock_archive(T,e):
    v,perp=G[:,0],G[:,1]
    out=mm(CX,e[5].T,power(T,5),e[0]).reshape(2,2)
    full=mm(power(T,6),e[0])
    masses=np.array([norm(mm(e[s].T,full))**2 for s in (0,1,3)])
    close(masses.cumsum(),[norm(mm(v[None,:],out,v[:,None]))**2,
                           norm(mm(out,v[:,None]))**2,1],'IF90 clock')
    sectors=[mm(e[s],e[s].T,full) for s in (0,1,3)]
    lost=mm(full,full.T)-sum(mm(w,w.T) for w in sectors)
    close(mm(full.T,lost,full),1-sum(masses**2),'IF109 pinching')
    diffs=[]
    for _ in range(len(T)**2):
        diffs.append(abs(mm(e[0].T,lost,e[0])[0,0]))
        lost=mm(T,lost,T.T)
    need(max(diffs)>1e-4,'IF109 future distinguishes pinching')
    def unitary(n):
        return np.linalg.qr(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))[0]
    def next_pair(q):
        y=np.zeros((2,2))
        y[0]=sqrt(1-q)*v
        y[1,0]=sqrt(q)
        return y
    def S(q):
        return (sqrt(p*(1-q))+sqrt(p**3*q))**2
    # a,d,r1,t1,d2,r2,t2,Spin-out,Spin-in. d carries the old port.
    q1,q2=.392,.483
    tau=positive(4)
    tau=tau/np.trace(tau)
    for old in [np.einsum('d,sk->dsk',w,I(4)) for w in
                (v,perp,mm(G,v[:,None]).ravel())]+[unitary(8)[:,:4].reshape(2,4,4)]:
        c=np.einsum('d,dsk->sk',v,old)
        O=mm(c.conj().T,c)
        for exact in (True,False):
            V=np.einsum('a,dsk,ij,u,lm->adijulmsk',v,old,next_pair(q1),
                        v,next_pair(q2)).astype(complex)
            if not exact:
                for h1,h2 in np.ndindex(2,2):
                    key=(slice(None),slice(None),h1,slice(None),slice(None),h2)
                    V[key]=np.einsum('os,...sk->...ok',unitary(4),V[key])
                    V[key]*=np.exp(1j*rng.normal(size=(2,1,2,2,2,1,1)))
            # Contract every suffix without materializing exponential projectors.
            row=V
            probs=[]
            for j in range(7,-1,-1):
                mat=row.reshape(-1,4)
                current=mm(mat.conj().T,mat)
                limit=O.copy() if j<2 else I(4)
                for r,q in [(3,q1),(6,q2)]:
                    limit*=S(q) if j<r else 1-p*p*q if j==r else 1
                need(np.linalg.eigvalsh(limit-current).min()>-1e-12,'IF91 PSD')
                if exact:
                    close(current,limit,'IF92 saturated all columns')
                probs.append(np.trace(mm(tau,current)).real)
                if j:
                    row=np.tensordot(v,row,axes=(0,j-1))
            probs=np.array(probs[::-1])
            close(sum(1-probs[:-1]),sum(np.arange(8)*np.diff(probs,prepend=0)),'IF93')
    depth=[]
    for n in [0,2,4]:
        rot=mm(Z,power(G,(4-n)//2),Z,power(G,(4+n)//2))
        close(rot,power(G,n),'IF105 actual SC5 factors')
        m=norm(mm(perp[None,:],rot,v[:,None]))**2
        depth.append(sum(1-probs[:-1])*(1-m)+8*m)
    close((depth[2]-depth[0])/(depth[1]-depth[0]),20-32*p,'IF105 ratio')


def test_optimal_archive():
    ell=log(1/p)
    def lg(x):
        return log(x)/ell
    def nent(v):
        return sum(x*lg(x) for x in v if x>0)
    def bisect(fun,lo,hi):
        for _ in range(58):
            mid=(lo+hi)/2
            if fun(mid)>0:
                hi=mid
            else:
                lo=mid
        return (lo+hi)/2
    lo=p*p/(1+p*p)
    k=p*p*lg(9*p*p*lo/(1-p*p*lo))
    need(k>0,'IF116 positive margin')
    def pair(q,W,d):
        a=p*p*q
        b0=p*p*(sqrt(1-q)-sqrt(q))**2
        b=max(b0,(1-a)/(1+W))
        c=1-a-b
        f=nent((a,b,c))+d*a-c*lg(W)
        grad=p*p*(d+lg(a/b))
        if b0==b:
            grad+=p*p*(1-(1-2*q)/sqrt(q*(1-q)))*lg(W*b/c)
        need(grad>=k-1e-11 and b<a,'IF116 gradient')
        need(f+(1-q)*grad<=lg(a)+p*p*d+1e-11,'IF120')
        # Produce the two real conditional branches and contract them.
        ang=(1-b/(p*p))/(2*sqrt(q*(1-q)))
        need(abs(ang)<=1+1e-12,'IF114 Gram')
        alpha=sqrt(1-q)*np.array([1.,0.])
        gamma=sqrt(q)*np.array([ang,sqrt(max(0,1-ang**2))])
        w=np.zeros((2,2,2))
        w[0]=np.outer(G[:,0],alpha)
        w[1,0]=gamma
        pas=np.einsum('j,ijk->ik',G[:,0],w)
        close([1-norm(pas)**2,norm(mm(G[:,1][None,:],pas))**2,
               norm(mm(G[:,0][None,:],pas))**2],[a,b,c],'IF114 vector')
        return f,grad,np.array([a,b,c])
    # Independent competitor search over actual conditional port, tail and angle.
    for q in [p*p,.433,.5]:
        for W,d,D in [(8,0,0),(17,.1,.45),(430,1,2),(2e6,1,1.6)]:
            def slope(x):
                Q=(q-x)/(1-x)
                f,g,_=pair(Q,W,d)
                return D+lg(x/(1-x))-f-(1-Q)*g
            xc=(q-lo)/(1-lo)
            need(slope(xc)>0,'IF119 right endpoint')
            x=bisect(slope,0,xc)
            close(slope(x),0,'IF119')
            Q=(q-x)/(1-x)
            need(Q>=p/2,'IF121')
            f,g,_=pair(Q,W,d)
            val=x*D+nent((x,1-x))+(1-x)*f
            for _ in range(80):
                x1=q*rng.random()
                x0=(1-q)*rng.random()
                z0=1-q-x0
                y=q-x1
                u=z0*rng.random()
                a=p*p*y+u
                b=p*p*(z0-u+y-2*sqrt((z0-u)*y)*rng.uniform(-1,1))
                c=1-x1-x0-a-b
                cand=nent([x0+x1,a,b,c])+D*(x0+x1)+d*a-c*lg(W)
                need(cand>=val-1e-10,'IF118 competitor')
    # Old port is first, h is an old sector at d=2 after renaming.
    # Keep the complete law to compare with the absolute objective.
    def solve(qs,h,z,rate):
        costs=rate*np.arange(3+11*len(qs)-1)
        def linear(lam):
            L=costs.copy()
            L[0]+=lam
            t=p**(L[1]-L[0])
            law=np.array([(1-h)/(1+t),(1-h)*t/(1+t),h])
            price=sum(law*L[:3])+nent(law)
            deriv=np.zeros(len(qs)+1)
            deriv[-1]=L[2]-L[0]+lg(1+t)+lg(h/(1-h)) if h<1 else 0.
            for i,q in enumerate(qs):
                r=len(law)+8
                w=np.array([p**(price-L[r])]+list(p**(L[r-8:r]-L[r])))
                W=sum(w)
                d=L[r+1]-L[r]
                last=(i==len(qs)-1)
                D=0 if last else L[r+2]-L[r]
                def grad(x):
                    Q=(q-x)/(1-x)
                    f,g,_=pair(Q,W,d)
                    return D+lg(x/(1-x))-f-(1-Q)*g
                x=0. if last else bisect(grad,0,(q-lo)/(1-lo))
                Q=(q-x)/(1-x)
                f,g,m=pair(Q,W,d)
                a,b,c=m*(1-x)
                price=L[r]+x*D+nent([x,1-x])+(1-x)*f
                deriv*=c*w[0]/W
                deriv[i]=g
                law=np.r_[law*w[0]*c/W,w[1:]*c/W,b,a,[] if last else [x]]
                close(law.sum(),1.,'IF125 probability')
                close(sum(law*L[:len(law)])+nent(law),price,'IF112-118 reconstruction')
            return law,deriv,price
        def diff(lam):
            v=linear(lam)[0][0]
            return lam+4*z/(1-z+z*v)
        lam=bisect(diff,-4*z/(1-z),-4*z)
        law,deriv,price=linear(lam)
        v=law[0]
        close(lam,-4*z/(1-z+z*v),'IF122')
        val=price-lam*v-4*log(1-z+z*v)
        close(val,sum(law*costs)+nent(law)-4*log(1-z+z*v),'IF111 absolute')
        return val,deriv
    for h,z,rate in [(.31,0.,0.),(.6,.3,.05),(1.,.4,1.)]:
        xs=np.array([.399,.442,.404,h])
        val,deriv=solve(xs[:-1],h,z,rate)
        need(min(deriv[:-1])>0 and deriv[-2]>=k,'IF125 positive late gain')
        for i in range(3+int(h<1)):
            def step(t):
                ys=xs+t*I(len(xs))[i]
                return solve(ys[:-1],ys[-1],z,rate)[0]
            dt=1e-5
            close((step(dt)-step(-dt))/(2*dt),deriv[i],'IF125 envelope',2e-8)
    print('PASS  IF89-127 actual clock, PSD, port, entropy, optimum and derivatives')


def test_physical_heat():
    # One helper, the actual head and tail, and every unused column.
    v,w=G[:,0],G[:,1]
    b=np.kron(np.kron(v,v),v)
    Pt=np.kron(I(4),w[:,None])
    Qr=np.kron(I(2),np.kron(w,v)[:,None])
    P,Q=mm(Pt,Pt.T),mm(Qr,Qr.T)
    pe=np.hstack((Pt,Qr))
    basis=np.column_stack((b,pe,np.kron(np.kron(w,v),v)))
    close(mm(basis.T,basis),I(8),'IF128')
    def completion(y,eta):
        F=mm(I(8)-np.outer(y,y),pe)*np.array([1.]*4+[eta]*2)
        left,sv,right=np.linalg.svd(F,full_matrices=False)
        W=-mm(left,right)
        last=np.linalg.svd(np.column_stack((y,W)),full_matrices=True)[0][:,-1]
        U=mm(np.column_stack((y,W,last)),basis.T)
        close(mm(U.T,U),I(8),'IF131 isometry')
        close(mm(U,b[:,None]).ravel(),y,'IF131 prepared column')
        close(np.trace(mm(P+eta*Q,U)),-sv.sum(),'IF131 polar')
        return U
    def law(q,eta):
        A=p*p*q
        B=p*p*(sqrt(1-q)-sqrt(q))**2
        C=1-A-B
        T=sqrt(1-A+eta*eta*(1-B)+2*eta*sqrt(C))
        slope=-p*p*(1-2*q)/sqrt(q*(1-q))
        grad=(p*p+eta*eta*slope+eta*(p*p+slope)/sqrt(C))/(2*T)
        return -3-eta-T,grad
    def y(q):
        return np.kron(v,np.r_[sqrt(1-q)*v,sqrt(q),0.])
    def full(U,L):
        # Physical growing shift with all birth complements.
        sizes=[1,2,4]+[8]*L
        idx=np.cumsum([0]+sizes)
        e=[I(sum(sizes))[:,i:j] for i,j in zip(idx,idx[1:])]
        E=[np.kron(I(n),v[:,None]) for n in [1,2,4]]+[I(8)]*(L-1)
        T=sum(mm(e[i+1],g,e[i].T) for i,g in enumerate(E))
        R=mm(e[0],b[None,:])
        for i in range(1,4):
            l=mm(I(sizes[i])-mm(E[i-1],E[i-1].T),*[g.T for g in E[i:]])
            R+=mm(e[i],l)
        T+=mm(R,U,e[-1].T)
        close(mm(T,T.T),I(len(T)),'IF129 physical shift')
        for h in range(1,L):
            close(np.trace(power(T,h)),0,'IF129 no early wrap')
        close(np.trace(power(T,L)),L*np.trace(mm(P,U)),'IF129 youngest age')
        close(np.trace(power(T,L+1)),(L+1)*np.trace(mm(Q,U)),'IF129 next age')
        return T
    for q in [p*p,.4,.46,.5]:
        for eta in [.0005,.01,.1]:
            U=completion(y(q),eta)
            minimum,grad=law(q,eta)
            close(np.trace(mm(P+eta*Q,U)),minimum,'IF131-132')
            dt=1e-5
            close((law(q+dt,eta)[0]-law(q-dt,eta)[0])/(2*dt),grad,'IF133',1e-8)
            need(grad>=p*p*(1-eta)/2,'IF133 sign')
            for _ in range(6):
                p0,p1=rng.normal(size=(2,2)),rng.normal(size=2)
                alt=np.zeros((2,2,2))
                alt[:,0,:]=sqrt(1-q)*p0/norm(p0)
                alt[:,1,0]=sqrt(q)*p1/norm(p1)
                V=completion(alt.ravel(),eta)
                need(np.trace(mm(P+eta*Q,V))>=minimum-1e-10,'IF131 competitor')
    # Fourier coefficients from the complete scene, independent of the clock.
    parts=np.repeat([0,1,2],[9,11,13])
    adj=(parts[:,None]!=parts[None,:]).astype(float)
    h=(adj.sum(axis=0)+2)**(-.5)
    beta=2*p*p
    hs=[]
    for t in 2*np.pi*np.arange(64)/64:
        D=I(33)-adj*np.outer(h,h)-2*np.cos(t)*np.diag(h*h)
        hs.append(sum(np.exp(-beta*np.linalg.eigvalsh(D))))
    coeff=np.fft.rfft(hs).real/64
    L=3
    eta=(L+1)*coeff[L+1]/(L*coeff[L])
    need(0<eta<=beta/22/L,'IF129 scene ratio')
    U=completion(y(.45),eta)
    T=full(U,L)
    Z=heat_trace(T,beta)
    lead=len(T)*(359+2*coeff[0])+4*L*coeff[L]*law(.45,eta)[0]
    bound=8*(L+3)/(L+2)*np.exp(beta/22)*(beta/22/L)**2
    need(abs(Z-lead)/(4*L*coeff[L])<bound,'IF138 absolute two grades')
    # Both signatures including saddles and head-0 non-passive tails.
    for sigma in [-1,1]:
        for u in [v,w]:
            q=.451
            Y=np.kron(v,np.r_[sqrt(1-q)*u,sqrt(q),0.])
            Yq=np.kron(v,np.r_[-u/(2*sqrt(1-q)),1/(2*sqrt(q)),0.])
            A=norm(mm(P,Y[:,None]))**2
            F=mm(I(8)-np.outer(Y,Y),Pt)
            W=sigma*mm(F,herm(mm(F.T,F),lambda x:1/np.sqrt(x)))
            X=np.outer(Yq,Y)-np.outer(Y,Yq)
            slope=np.trace(mm(Pt.T,X,W))
            close(slope,-sigma*(p*p-abs(sum(w*u))**2)/(2*sqrt(1-A)),'IF148-149')
            need(abs(slope)>=p*p/2,'IF149 nonzero')
    t=.9
    q=t*t/(1+t*t)
    ds=-p*p*t/((1+t*t)**2*sqrt(1-p*p*q))
    dlog=2*p*(1+p*t)*(p-t)/(1+t*t)**2
    ratio=p*t/((1+p*t)*(t-p))/(2*sqrt(1-p*p*q))
    close(ds-ratio*dlog,0,'IF151 competing slopes')
    print('PASS  IF128-151 two physical ages, full Hodge heat, polar completion, both signs')


def test_first_returns(T,e):
    # Last physical command is CX. Work in coordinates immediately after it.
    i=mm(e[-1],CX.T)
    N=len(e)
    def verify(U,port,root,extra):
        d=len(U)
        adj=lambda x: x.conj().T
        E=mm(port,adj(port))
        A=mm(I(d)-E,U)
        X=port
        Jm,Bm,Ks,chains={},{},{},[]
        gram=np.zeros((4,4),complex)
        for t in range(1,N+1):
            k=mm(adj(port),U,X)
            X=mm(A,X)
            j,b=mm(adj(k),k),mm(k,adj(k))
            close(mm(j,j),j,'IF152 initial projection')
            close(mm(b,b),b,'IF152 final projection')
            gram+=j
            close(gram+mm(adj(X),X),I(4),'IF155 remainder retained')
            if norm(j)<1.e-9:
                continue
            val,vec=np.linalg.eigh(j)
            frame=vec[:,val>.5]
            Jm[t],Bm[t],Ks[t]=j,b,k
            close(mm(k,frame,adj(frame),adj(k)),b,'IF153 no other arrival')
            chains.extend(mm(power(U,h),port,frame) for h in range(t))
        close(X,0,'IF153 no missing mass')
        need(set(Jm)=={3,5,6},'IF152 actual delays')
        V=np.hstack(chains)
        close(mm(adj(V),V),I(d-extra),'IF154 exact minimum')
        close(sum(Jm.values()),I(4),'IF154 initial resolution')
        close(sum(Bm.values()),I(4),'IF154 final resolution')
        W=sum(Ks.values())
        close(mm(adj(W),W),I(4),'IF154 W')
        for t in Jm:
            close(mm(W,Jm[t]),Ks[t],'IF154 delay decomposition')
        # Reconstruct the original moving cut independently from H_0.
        P=sum(mm(power(U,t),root,adj(root),adj(power(U,t))) for t in range(N))
        P0=mm(port,Jm[N],adj(port))
        Pc=sum(mm(power(U,t),P0,adj(power(U,t))) for t in range(1,N+1))
        close(P,Pc,'IF156 every prefix')
        F=mm(P,adj(U),I(d)-P,U,P)
        close(F,mm(port,Bm[N],I(4)-Jm[N],Bm[N],adj(port)),'IF156 whole F')
        for z in (.23,.56j):
            K=sum(z**t*k for t,k in Ks.items())
            close(np.linalg.det(I(d)-z*U),np.linalg.det(I(4)-K)*(1-z)**extra,
                  'IF154 includes hidden sector')
        return Jm,Ks,F
    initial,keys,feedback=verify(T,i,e[0],0)
    v,w=G[:,0],G[:,1]
    frame=np.column_stack((np.kron(v,v),np.kron(w,v),np.kron(I(2),w[:,None])))
    for t,col in [(6,[0]),(5,[1]),(3,[2,3])]:
        close(initial[t],mm(frame[:,col],frame[:,col].T),'IF164 exact birth label')
    larger=np.zeros((len(T)+1,len(T)+1))
    larger[:-1,:-1]=T
    larger[-1,-1]=1
    verify(larger,np.pad(i,((0,1),(0,0))),np.pad(e[0],((0,1),(0,0))),1)
    beta=2*p*p
    close(heat_trace(larger,beta),heat_trace(T,beta)+heat_trace(I(1),beta),
          'IF157 hidden heat')
    phase=np.exp(.8j)
    twist=I(4)+(phase-1)*initial[3]
    alt=mm(T,I(len(T))+mm(i,twist-I(4),i.T))
    j2,ks2,f2=verify(alt,i,e[0],0)
    close(f2,feedback,'IF160 invariant feedback')
    for t in j2:
        close(j2[t],initial[t],'IF171 all durations')
        close(ks2[t],keys[t]*(phase if t==3 else 1),'IF171 change one amplitude')
    x=mm(frame,np.ones((4,1))/2)
    cross=sum(mm(x.T,k.T,ks2[t],x)[0,0] for t,k in keys.items())
    close(2*(1-cross.real),.5*abs(1-phase)**2,'IF173 reference')
    # A different action on the longest column leaves durations unchanged.
    rot=mm(frame,np.kron(I(2),G),frame.T)
    altered=mm(T,I(len(T))+mm(i,rot-I(4),i.T))
    # The prepared root changes too. A direct comparison uses the new i J_N.
    port2=mm(i,rot.T)
    _,_,f3=verify(altered,port2,e[0],0)
    need(abs(np.trace(f3-feedback))>1.e-5,'IF153 alone does not determine J')


def test_lists():
    # Enumerate ordered outgoing lists independently of the determinant.
    from itertools import product
    B=np.array([[2.,1j],[1.,-1.],[.5j,1.]])/4
    F=mm(B.conj().T,B)
    c=[1.]
    for n in range(1,5):
        def lists(mat):
            rows,cols=mat.shape
            weights={}
            for seq in product(range(rows*cols),repeat=n):
                edges=[divmod(x,cols) for x in seq]
                src=[j for i,j in edges]
                if src!=sorted(src):
                    continue
                dest=[i for i,j in edges]
                # Ascending start vertex concatenates its own ordered list.
                key=(tuple(src),tuple(sorted(dest)))
                weights[key]=weights.get(key,0)+np.prod([mat[i,j] for i,j in edges])
            return weights
        up,down=lists(B),lists(B.conj().T)
        c.append(sum(value*down[(y,x)] for (x,y),value in up.items()))
        close(c[n]-np.trace(F)*c[n-1]+(np.linalg.det(F)*c[n-2] if n>=2 else 0),
              0,'IF162 all list coefficients through degree four')
        need(c[n].real>0,'IF162 after grouping')


def test_rotated_memory():
    v,w=G[:,0],G[:,1]
    beta=2*p*p
    L=3
    b=np.kron(v,v)
    born=np.kron(v,b)
    P=np.kron(I(4),np.outer(w,w))
    Q=np.kron(I(2),np.outer(np.kron(w,v),np.kron(w,v)))
    old=I(8)+np.kron(J-I(2),np.outer(b,b))
    sizes=[1,2,4,8,8,8]
    d=sum(sizes)
    edges=np.cumsum([0]+sizes)
    e=[I(d)[:,i:j] for i,j in zip(edges,edges[1:])]
    steps=[np.kron(I(n),v[:,None]) for n in (1,2,4)]+[I(8),I(8)]
    shift=sum(mm(e[j+1],g,e[j].T) for j,g in enumerate(steps))
    R=mm(e[0],born[None,:])
    for j in range(1,4):
        D=I(sizes[j])-mm(steps[j-1],steps[j-1].T)
        R+=mm(e[j],D,*[g.T for g in steps[j:]])
    def body(q):
        y=np.r_[sqrt(1-q)*v,sqrt(q),0.]
        S=np.outer(y,b)-np.outer(b,y)
        u=I(4)+S+mm(S,S)/(1+np.dot(b,y))
        close(mm(u,b[:,None]).ravel(),y,'IF167 all labels')
        return mm(np.kron(I(2),u),old)
    def clock_of(W):
        return shift+mm(R,W,e[-1].T)
    def W_of(q,t):
        return mm(body(q),I(8)+(np.exp(1j*t)-1)*P)
    def response(q,t):
        W=W_of(q,t)
        close(mm(born[None,:],W,born[:,None]),0,'IF172 zero prefix')
        return heat_trace(clock_of(W),beta)
    base=body(.43)
    close(mm(old,P),P,'IF166 no old action in newest layer')
    close(mm(old,Q),Q,'IF166 no old action in second layer')
    U0=mm(base,old.T)
    dp,dq=I(8)+(1j-1)*P,I(8)-2*Q
    D=mm(dp,dq)
    actual=mm(U0,D.conj().T)
    close(mm(actual,born[:,None]),mm(U0,born[:,None]),'IF167 inverse lift')
    close(mm(actual,old,D),base,'IF167 exact inverse')
    X=1j*P
    dD=mm(X,D)
    dU=-mm(actual,dD,D.conj().T)
    close(mm(dU,D)+mm(actual,dD),0,'IF169 phase reaction')
    q,t=.43,np.pi/2
    W=W_of(q,t)
    T=clock_of(W)
    close(mm(T.conj().T,T),I(d),'IF168 minimal clock')
    close(np.trace(power(T,L)),L*1j*np.trace(mm(P,U0)),'IF168 first term')
    close(np.trace(power(T,L+1)),(L+1)*np.trace(mm(Q,U0)),'IF168 second term')
    obs=np.trace(mm(P,U0)).real
    need(obs>1,'IF172 nondegenerate')
    ex=np.repeat([0,1,2],[9,11,13])
    scene=(ex[:,None]!=ex[None,:]).astype(float)
    h=(scene.sum(axis=0)+2)**(-.5)
    coeff=np.fft.rfft([np.exp(-beta*np.linalg.eigvalsh(
        I(33)-scene*np.outer(h,h)-2*np.cos(tau)*np.diag(h*h))).sum()
        for tau in np.arange(64)*np.pi/32]).real/64
    scale=4*L*coeff[L]
    z0=response(q,t)
    dt=.01
    slope=(response(q,t+dt)-response(q,t-dt))/(2*dt*scale)
    close(slope,-obs,'IF172 full heat derivative',.0006)
    for q1 in (.416,.449):
        lo,hi=t-.03,t+.03
        need(response(q1,lo)>z0>response(q1,hi),'IF172 crossing')
        for _ in range(20):
            mid=(lo+hi)/2
            if response(q1,mid)>z0:
                lo=mid
            else:
                hi=mid
        need(abs(response(q1,mid)-z0)/scale<1e-5,'IF172 cancellation on full clock')
    print('PASS  IF152-173 minimum dimension, ordered returns, twists and full heat')

def test_global_bounds(T,e):
    # IF181. Use a mixed positive metric in actual addresses; the raw
    # column has a component outside the eventual normalized image.
    R=mm(T,e[-1],CX.T)
    D=sum(mm(b,positive(b.shape[1]),b.T) for b in e)
    S=mm(R.T,D,R)
    Cf=mm(S,S)
    V=mm(inv(S),Cf,inv(S))
    close(V,I(4),'IF181 undo two positive factors')
    df=mm(CX.T,S,CX)
    raw=mm(D,R,CX,df)
    close(mm(R.T,raw,CX.T),Cf,'IF181 compressed last column')
    close(mm(inv(D),raw,inv(df),CX.T),R,'IF181 actual normalized closing')
    need(norm(mm(I(len(T))-mm(R,R.T),raw))>.01,'IF181 off-image')
    # Add a genuine gap. The only populated ages below 2L are L and L+1.
    L=5
    v=G[:,[0]]
    sizes=[1,2]+[4]*(L+2)+[8]+[16]*L
    cuts=np.cumsum([0]+sizes)
    e=[I(sum(sizes))[:,i:j] for i,j in zip(cuts,cuts[1:])]
    ops=[np.kron(I(i),v) if i!=j else I(i)
         for i,j in zip(sizes,sizes[1:])]
    ops=[CX if i==4 and j==4 else u for i,j,u in zip(sizes,sizes[1:],ops)]
    close(mm(CX,CX),I(4),'CX gap pair')
    U=sum(mm(e[j+1],u,e[j].T) for j,u in enumerate(ops))
    R=mm(e[0],*[op.T for op in ops])
    for j in range(1,len(sizes)):
        R+=mm(e[j],I(sizes[j])-mm(ops[j-1],ops[j-1].T),
              *[op.T for op in ops[j:]])
    y=rng.normal(size=(16,16))+1j*rng.normal(size=(16,16))
    W=np.linalg.qr(y)[0]
    H=U+mm(R,W,e[-1].T)
    close(mm(H.conj().T,H),I(len(H)),'IF190 unitary clock')
    for j in range(1,2*L):
        z=np.trace(power(H,j))
        if j in (L,L+1):
            need(abs(z)>1.e-4,'IF190 retained')
        else:
            close(z,0,'IF190 forbidden')
    # Two-sided contact is stronger than a central secant alone.
    t=.02
    seq=[0.,0.,1.,1.]
    for k in range(4):
        close(abs(seq[(k+1)%4]-seq[k-1])/(2*t),1/(2*t),'IF186 finite control')
    for K in (0.,.007,.15):
        z=.51
        B=-4*log(1-z)
        J0=-4*log(1-z+z*K)
        need(0<=B-J0<=4*z*K/(1-z),'IF191 loss on lower side')
    # Odd-index powers used in the mod-two argument, for a range of group sizes.
    for m in range(4,65,2):
        for k in (m,m//2):
            for i in range(1,k,2):
                while i<k:
                    i*=2
                need(k<=i<2*m-1,'IF175 first missing real power')
            for j in range(2,k+1):
                while j<=k:
                    j=2*j-1
                need(k<j<=2*m-1,'IF176 first missing complex index')


def test_path_bounds():
    from itertools import product
    # Follow two routes through NPS2. Tags are attached to complete
    # coordinates, with no requirement of equal weights on distinct words.
    for width in (2,3,6):
        n=width+2
        r,t=n-2,n-1
        # Chronological CX/G skeleton of a reversible bank and paid inverse.
        bank=[(0,1),(1,0),(0,), (1,0)]+[(i,0) for i in range(2,width)]
        gates=bank+[(0,r),(),()]+bank[::-1]+[(r,t),(t,),(r,t)]
        gates+=[(1,), (0,1),(1,), (0,1)]  # a closed two-mask rotation
        for pairs in (0,7):
            route=gates+[(r,t)]*(2*pairs)
            values={}
            potentials={}
            def edge(x):
                return potentials.setdefault(x,float(rng.normal()))
            for bits in product((0,1),repeat=n):
                state=[]
                exponents=[]
                ids=[()]
                for bit in bits:
                    state.append(bit)
                    exponents.append(1+bit)
                    ids.append(tuple(state))
                for op in route:
                    if len(op)==2:
                        state[op[1]]^=state[op[0]]
                    exponents.append(int(len(op)==1))
                    ids.append(tuple(state))
                # Last CX is composed with the root bra on this very tick.
                exponents[-1]+=sum(1+bit for bit in state)
                ids[-1]=()
                N=len(exponents)
                raw=[]
                scaled=[]
                for j,w in enumerate(exponents):
                    u=edge((j,ids[j]))
                    v=edge(((j+1)%N,ids[j+1]))
                    raw.append(w/2+u+v)
                    scaled.append(round(raw[-1])-u-v)
                values[bits]=(tuple(state),np.array(exponents)/2,
                              np.array(raw),np.array(scaled))
            need(len(set(row[0] for row in values.values()))==2**n,'IF197 bijection')
            single=[0]*n
            for j in range(width):
                single[j]=1
                if values[tuple(single)][0][r]:
                    break
                single[j]=0
            need(any(single),'IF197 nonzero row')
            ix=single.index(1)
            # A pair differs at the chosen input AND r. Only one output flips.
            sign=(-1.)**np.arange(N)
            mass=0
            for bits,(out,x,y,z) in values.items():
                if bits[ix]:
                    continue
                other=list(bits)
                other[ix]=1
                other[r]^=1
                out2,x2,y2,z2=values[tuple(other)]
                need(sum(v!=s for v,s in zip(out,out2))==1,'IF202 single bit')
                h=np.dot(x-x2,sign)
                close(h,np.dot(y-y2,sign),'IF196 all unknown normalizers')
                close(h%1,.5,'IF198 half integer')
                need((abs(z-x).sum()+abs(z2-x2).sum())>=.5-1.e-10,'IF199')
                mass+=min(p**sum(1+i for i in b) for b in (out,out2))
            close(mass,p*p,'IF202 total mass on smaller side')
    bound=p*(1-p**.25)
    need(.07005<bound<.07006,'IF201 width independent')
    for h in np.linspace(0,bound,25):
        need(h+p*(1-p**.25/(1-h/p))>=bound-1.e-13,'IF204')
    print('PASS  IF174-204 age gap, raw closing, alternating paths and uniform bound')


def test_clock_extensions():
    # IF205-206: signed regular action before taking a character.
    r = 3
    A0,A1,B0,B1 = [positive(r) for _ in range(4)]
    u = np.ones((r,1))
    rot = np.roll(I(r),1,axis=0)
    left = np.vstack([mm(B0,p*I(r)+rot,A0,inv(A0),u),
                      mm(B1,p**2*rot,A0,inv(A0),u)])
    right = np.vstack([mm(B0,p**3*rot,A1,inv(A1),u),
                       mm(B1,I(r),A1,inv(A1),u)])
    cross = mm(left.conj().T,right).item()
    close(cross,(1+p)*p**3*norm(mm(B0,u))**2+p**2*norm(mm(B1,u))**2,'IF206')
    need(cross.real>0,'IF206 positive overlap')
    for d in (1,2,3):
        h=1/(1+p**d)
        c,s=sqrt(h),sqrt(1-h)
        C,D=np.linalg.qr(positive(r))[0],np.linalg.qr(positive(r))[0]
        U,V=np.linalg.qr(positive(r))[0],np.linalg.qr(positive(r))[0]
        t00,t01,t10,t11=c*mm(C,U),-s*mm(C,V),s*mm(D,U),c*mm(D,V)
        blocks=np.block([[t00,t01],[t10,t11]])
        close(mm(blocks.conj().T,blocks),I(2*r),'IF207')
        raw=[mm(inv(b),x,inv(y)) for b,x,y in
             [(B0,t00,A0),(B0,t01,A1),(B1,t10,A0),(B1,t11,A1)]]
        close(mm(inv(raw[0]),raw[1],inv(raw[3]),raw[2]),-p**d*I(r),'IF208')
        loss=p**2*norm(p*mm(t00,U.conj().T,u)+a*mm(t01,V.conj().T,u))**2/r
        close(loss,p**2*(p*c-a*s)**2,'IF210 saturated')
        need(loss>.00482 if d>=2 else loss<1.e-20,'IF211')
    # Remove the first CX, leaving one parity-changing CX at the last step.
    def asymmetric(g):
        w,e=clock(g)
        w=w-mm(e[4],CX-I(4),e[3].T)
        close(mm(w.T,w),I(len(w)),'IF212 full clock')
        def route(bit):
            path=[0,bit,bit,2*bit,2*bit,2*bit,0]
            legs=e+[e[0]]
            return np.prod([mm(y[:,[j]].T,w,x[:,[i]]).item()
                            for x,y,i,j in zip(legs,legs[1:],path,path[1:])])
        return w,route(1)/route(0)
    t,ratio=asymmetric(G)
    other,alt=asymmetric(-a*I(2)+p*J)
    close(ratio,-alt,'IF212 opposite parity')
    need(abs(ratio)>.1,'IF212 nonzero paths')
    n=len(t)
    def constraint_rank(source,target):
        k=len(source)//n
        columns=[]
        for side in range(2):
            for i in range(k*n):
                M=np.zeros((k*n,n))
                M[i,i%n]=1.
                terms=[mm(M,r) for r in (target,target.T)] if side else [
                    mm(r,M) for r in (source,source.conj().T)]
                columns.append(np.hstack(terms).ravel())
        return len(columns)-np.linalg.matrix_rank(columns,tol=1.e-9)
    need(constraint_rank(t,other)==0,'IF216 no intertwining pair')
    need(constraint_rank(t,t)>0,'IF216 same sector')
    X=I(2)[::-1]
    P,Q=(I(2)+X)/2,(I(2)-X)/2
    T=np.kron(P,t)+np.kron(Q,other)
    S=np.kron(np.diag([1.,p*a]),I(n))
    A=mm(S,T,S)
    E=np.kron(np.array([[1.],[1.]])/sqrt(2),I(n))
    F=np.kron(np.array([[1.],[-1.]])/sqrt(2),I(n))
    close(mm(E.T,F),0.,'IF217')
    for target,Y in [(t,E),(other,F)]:
        need(constraint_rank(A,target)>0,'IF214 doubled clock')
        plus,minus=mm(inv(S),Y),mm(S,Y)
        for a0,t0 in [(A,target),(A.T,target.T)]:
            close(mm(a0,plus),mm(minus,t0),'IF215')
    flip=mm(A,np.kron(p*X+p*p*J,I(n)))
    T2=mm(inv(S),flip,inv(S))/(p*a)
    close(T2,np.kron(P,t)-np.kron(Q,other),'IF219 sign ambiguity')
    close(power(T,2),power(T2,2),'IF218')
    # Both physical clocks against raw propagation with alternating metrics.
    state=np.zeros_like(T)
    state[0,0]=state[n,n]=.5
    root=2*state
    rho=state.copy()
    B=state.copy()
    for i in range(6):
        rho=mm(T,rho,T.T)
        op=A if i%2==0 else inv(A.T)
        B=mm(op,B,inv(op))
        metric=S if i%2 else inv(S)
        close(B,mm(inv(metric),rho,metric),'IF222',2.e-8)
    m1=power(t,6)[0,0]**2
    m2=power(other,6)[0,0]**2
    close(np.trace(mm(root,B)),(m1+m2)/2,'IF225',2.e-8)
    # A finite controller with an unreachable nonhalting loop.
    continuation=np.diag([p,1.])
    initial=I(2)[:,[0]]
    exitrow=np.array([[p**2,0.]])
    for x in (.1,.9,.9999):
        close(mm(exitrow,inv(I(2)-x*continuation),initial),p**2/(1-x*p),'IF223')
    close(p**2/(1-p),1.,'IF223 removable singularity')
    print('PASS  IF205-225 shared labels, two paths, forced extension, signs, readout')


def test_direction():
    # IF226: cancellation at the zero exponent cannot use a positive mode.
    Z1,Z2=[(0,3),(2,1)],[(0,2),(1,3),(2,1)]
    def coefficients(first,second):
        out={}
        for l,m in Z1:
            for k,n in Z2:
                x=m*np.array(first)-np.array([l,2*l])
                y=n*np.array(second)-np.array([k,-k])
                out[l+k]=out.get(l+k,0)+x[0]*y[1]-x[1]*y[0]
        return out
    need(coefficients([1,2],[2,4])[0]==0 and coefficients([1,2],[2,4])[1]!=0,
         'IF226 necessary condition is not sufficient')
    need(coefficients([1,2],[3,4])[0]==-12,'IF226 independent forms')
    X=I(2)[::-1]
    v=G[:,[0]]
    P0,P1=np.diag([1.,0.]),np.diag([0.,1.])
    after=mm(G.T,P0,G)
    close(after,p*P0+p**2*P1-a*p*X,'IF227')
    u,d=(a+p)/2,(a-p)/2
    for k in (9,10):
        bank=power(G,k-1)
        W=mm(bank.T,Z,bank)
        q0=mm(v.T,bank.T,P1,bank,v).item()
        need(.06<q0<.21,'IF228 calibration range')
        w=1-2*q0
        s=sqrt(1-w*w)
        ell=(mm(W,v)-w*v)/s
        H=mm(ell,v.T)-mm(v,ell.T)
        old=np.kron(v,v)
        psi=mm(np.kron(W,I(2)),old)
        y=[u*psi+d*old,u*psi-d*old]
        q=norm(y[1])**2
        close(q,p*p+p**3*q0,'NPS10')
        mu=[p,p**3]
        f=sum(sqrt(m)*norm(c) for m,c in zip(mu,y))
        # Include a nonzero discrepancy from ideal sector recovery.
        b=[mm(np.kron(I(2)+1.e-4*J,I(2)),c) for c in y]
        b=[c/norm(c) for c in b]
        cov=sum(sqrt(m)*c for m,c in zip(mu,b))
        c=sum(sqrt(m)*mm(z.T,t).item() for m,z,t in zip(mu,b,y))
        need(0<f-c<1.e-7,'IF229 imperfect recovery')
        def response(op):
            dy=u*mm(np.kron(mm(W,H)-mm(H,W),op),old)
            return mm(cov.T,dy).item(),2*mm(y[1].T,dy).item()
        j0,j1,jx,jg=[response(t)[0] for t in (P0,P1,X,after)]
        dq=response(X)[1]
        close(dq,-2*a*p**4*s,'IF228 actual pointer')
        df=a/2*(-1/sqrt(1-q)+p/sqrt(q))*dq
        bound=sqrt(8*u*u*(a/sqrt(1-q)+a*p/sqrt(q))*(f-c))
        need(abs(jx-df)<=bound<.001 and abs(df)>.012,'IF229')
        close((p*j0+p*p*j1-jg)/(p*jx),a,'IF230 arbitrary scale')
    print('PASS  IF226-230 thermal determinant and paired preparation directions')


def test_internal_rows():
    # Work alone on three live bits. All controlled flips are permutations.
    n=8
    def local(t,M):
        return np.kron(I(n//(2<<t)),np.kron(M,I(1<<t)))
    def cx(c,t):
        return I(n)[[x^(1<<t) if x&(1<<c) else x for x in range(n)]]
    basis=[]
    for i in range(n):
        for j in range(i):
            H=np.zeros((n,n))
            H[i,j],H[j,i]=1.,-1.
            basis.append(H)
    for t in range(3):
        F=local(t,G)
        K=local(t,J)
        for H in basis:
            close(mm(H,F)-mm(F,F.T,H,F),0.,'IF231')
            close(mm(F,H,F.T),p*H-p*p*mm(K,H,K)+a*p*(mm(K,H)-mm(H,K)),
                  'IF232')
    def tour(t):
        c,d=[k for k in range(3) if k!=t]
        return [(t,j) for j in (c,d,c,d)]
    R=I(n)
    matrices=[]
    for i,(t,c) in enumerate(tour(0)+tour(1)):
        matrices.append(mm(R.T,local(t,J),R))
        R=mm(cx(c,t),R)
        if i in (3,7):
            close(R,I(n),'IF233 complete cycle')
            constraints=np.array([np.hstack([mm(H,M)-mm(M,H) for M in matrices]).ravel()
                                  for H in basis])
            need(len(basis)-np.linalg.matrix_rank(constraints)==(4 if i==3 else 0),
                 'IF234 one target versus two')
    print('PASS  IF231-235 stationary internal transport and independent work blocks')


if __name__ == '__main__':
    T,e = clock(G)
    test_forms(T,e)
    test_heat()
    test_ledger()
    test_approx(T,e)
    test_stage_prices(T,e)
    test_predictions()
    test_memory()
    test_single_branch()
    test_sealed_prefix()
    test_selection()
    test_two_sector_clock(T,e)
    test_full_input()
    test_clock_archive(T,e)
    test_optimal_archive()
    test_physical_heat()
    test_first_returns(T,e)
    test_lists()
    test_rotated_memory()
    test_global_bounds(T,e)
    test_path_bounds()
    test_clock_extensions()
    test_direction()
    test_internal_rows()
    print('PASS  nested effects, one fixed-record tangent and forced response')
    print('PASS  enlarged memory, finite differences, gain, archive and mixtures')
    print('PASS  consistent and obstructed prices, one bit, births, phases, three calls')
    print('PASS  two births, address transport, inertia, noncommuting forms,')
    print('      NPS2 and conjugate, rational bounds, signed cuts, heat and return')
