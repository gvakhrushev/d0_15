"""Finite controls for IF1-25. No identification of physical tariffs."""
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


if __name__ == '__main__':
    T,e = clock(G)
    test_forms(T,e)
    test_heat()
    test_ledger()
    test_approx(T,e)
    print('PASS  two births, address transport, inertia, noncommuting forms,')
    print('      NPS2 and conjugate, rational bounds, signed cuts, heat and return')
