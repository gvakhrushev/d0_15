"""D4. Verify all sign choices, both meters and the skew projected rows."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sympy as sp

here = Path(__file__).resolve().parent
ref = 'e9cc504e104f3378d4c4b54fc6c1c9fc94476bc1'
name = '02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/C2/c2_symbol.py'
digest = '85751b00662d3c6ad564d8adae5ceba098b8e18470c257f8773c368aaeebab56'
path = here.parent/'C2'/'c2_symbol.py'
if path.is_file() and sha256(path.read_bytes()).hexdigest() == digest:
    src = path.read_bytes()
else:
    src = subprocess.check_output(['git', 'show', ref+':'+name], cwd=here)
if sha256(src).hexdigest() != digest:
    raise ValueError("C2 source differs")
ns = {'__name__': 'c2_frozen'}
exec(compile(src, name, 'exec'), ns)

from fractions import Fraction as F
from functools import lru_cache
from math import gcd, isqrt
from sympy.polys.matrices import DomainMatrix
import numpy as np
from mass_trap import coordinates, ORIGIN, PAIRS, ETA, shift, cayley, det_adj

R = range(4)
e = sp.eye(4)
splits = [(0,1,2,3),(0,2,3,1),(0,3,1,2)]


def wedge(x,y):
    return x*y.T-y*x.T


def verify_rows():
    # Check the full angular rows before use of y or the trace, at
    # arbitrary phases and with independent entries in the two matrices.
    s=sp.Matrix(sp.symbols('s0:4'))
    d=list(sp.symbols('d0:4'))
    a=list(sp.symbols('a0:4'))
    C=sp.diag(*[2*i-1 for i in d])
    G=sp.Matrix(4,4,lambda i,j:sp.Symbol('G%d%d'%(min(i,j),max(i,j))))
    D=sp.Matrix(4,4,sp.symbols('U0:16'))
    p=sp.Symbol('p')
    z=sp.Matrix(sp.symbols('z0:4'))
    H=ns['compact'](G,s,d,[2*t for t in a])
    inp=sp.Matrix([*list((D-p*e)*sp.I),p*sp.I]+[0]*24+list(z))
    q=H*inp
    w=D.T*s
    X=G*C*z
    r=s.dot(z)
    h=C*G-G*C
    for j in R:
        u=e[:,j]
        m=(2*sp.I*(wedge(s,(2*p-D.trace())*u+D.T*u)+wedge(w,u))+
           wedge(u,X)-z[j]*h+a[j]*wedge(z[j]*s-r*u,G*u))
        for k,(l,v) in enumerate(ns['pairs']):
            assert sp.expand(m[l,v]-q[17+6*j+k])==0
        assert sp.expand(q[41+j]-sp.I*(d[j]*w[j]-s[j]*(sp.diag(*d)*D).trace()))==0
    assert sp.expand(q[16]-s.dot(sp.diag(*d)*z)+sum(d)*r)==0
    print("C2, unrestricted D, G, phi, z: 24 angular, 4 y and 1 phi rows exact")


def projection():
    s=sp.Matrix(sp.symbols('s0:4'))
    u=sp.Matrix(sp.symbols('u0:4'))
    L=wedge(s,u)
    r=sp.Matrix([L[a,b]+L[c,d] for a,b,c,d in splits])
    B=r.jacobian(u)
    assert (B.T*B-e*s.dot(s)+s*s.T).applyfunc(sp.expand).is_zero_matrix
    # Start from signed square products, do not posit the centered form.
    p=sp.symbols('p0:4',nonzero=True)
    v=sp.Matrix([(p[i]-1/p[i])/(2*sp.I) for i in R])
    w=sp.Matrix([(1+1/p[i])*u[i]/2 for i in R])
    for i,j in ns['pairs']:
        raw=0
        for b,c in product((1,-1),repeat=2):
            ui=u[i] if b==1 else -u[i]/p[i]
            uj=u[j] if c==1 else -u[j]/p[j]
            raw+=b*c*((p[i]**b-1)*uj-(p[j]**c-1)*ui)/4
        assert sp.expand(raw-sp.I*wedge(v,w)[i,j])==0
    # The negative control at a parity point.
    atpi={p[0]:-1,**{p[i]:1 for i in range(1,4)}}
    assert wedge(v,w).subs(atpi).is_zero_matrix
    assert ((p[0]-1)*u[1]-(p[1]-1)*u[0]).subs(atpi)==-2*u[1]
    print("24 signed returns, projected Gram, parity loss: exact")


def rank(M):
    return DomainMatrix.from_Matrix(M).rank()


def check_rank(tan,G):
    t=list(map(sp.Rational,tan))
    d=[1/(1+x*x) for x in t]
    s=sp.Matrix([2*a*b for a,b in zip(t,d)])
    H=ns['compact'](G,s,d,t)
    M=sp.diag(H,H[16:,16:])
    x=sp.Matrix(sp.symbols('a0:74'))
    A=sp.Matrix(4,4,x[:16])
    # Coordinates 0..44: half sum. 45..73: half difference.
    def skew(j):
        return sum((c*B for c,B in zip(x[j:j+6],ns['skew'])),sp.zeros(4))
    def added(k):
        W=[skew(17+6*i)+k*skew(46+6*i) for i in R]
        U=[s[i]*(A+e*(x[16]+k*x[45]))+W[i]*G for i in R]
        loops=[]
        for a,b,c,l in splits:
            m=s[a]*W[b]-s[b]*W[a]+s[c]*W[l]-s[l]*W[c]
            loops.extend(m[i,j] for i,j in ns['pairs'])
        star=sum((1024**i*t[i]*U[i][:,i] for i in R),sp.zeros(4,1))
        centered=sum((s[i]*t[i]*U[i][:,i] for i in R),sp.zeros(4,1))
        return sp.Matrix(loops).jacobian(x),star.jacobian(x),centered.jacobian(x)
    B,L,V=added(1)
    C,_,_=added(-1)
    P=M.col_join(B).col_join(C)
    result=tuple(rank(U) for U in (M,P,P.col_join(L),P.col_join(V)))
    assert result[-2:]==(68,68), (tan,G,result)
    print('tan',tan,'ranks old, + angular, + direct (two versions)',result)


def ranks():
    G=sp.diag(1,-1,-1,-1)
    for t in [(2,0,0,0),(2,2,0,0),(2,-2,2,2),(1,2,2,0),(2,3,-4,2),(1,2,3,4)]:
        check_rank(t,G)
    H=sp.Matrix([[1,1,2,-3],[0,1,-1,0],[0,0,1,2],[0,0,0,1]])
    check_rank((2,3,3,0),H.T*G*H)
    check_rank((0,3,-2,5),sp.Matrix([[0,1,0,0],[1,0,0,0],[0,0,-1,0],[0,0,0,-1]]))



def trace_identity():
    # At R=1, z^t s=1. Work with three free s_i and four free z_i.
    z=sp.Matrix(sp.symbols('z0:4',nonzero=True))
    v=sp.Matrix(sp.symbols('s0:3'))
    s=sp.Matrix([*v,(1-v.dot(z[:3,:]))/z[3]])
    h=sp.diag(*sp.symbols('h0:4'))
    A=h.trace()
    b=s.dot(h*z)
    lam,ph=sp.symbols('lambda phi')
    N=(e-z*s.T)*h
    J=e-z*s.T
    assert (s.T*N).applyfunc(sp.cancel).is_zero_matrix
    assert sp.cancel(N.trace()-A+b)==0
    # Trace on the three-dimensional kernel of s^t.
    rhs=(2*sp.I*ph+lam*(3-b))*e-lam*N
    assert sp.cancel((J*rhs).trace()-2*sp.I*ph-(4*sp.I*ph+lam*(9-2*b-A)))==0
    assert sp.cancel((2*sp.I*ph+lam*(3-b)).subs(ph,lam*(A+2*b-9)/(4*sp.I))
                     -lam*(A-3)/2)==0
    print("projection onto ker(s^t), trace and coefficient on the repeated block: exact")

    # Distinct active cosines. Check signs independently by subtracting rows.
    p,q,r,k,L,B=sp.symbols('p q r k L B',nonzero=True)
    def relation(p,q):
        return 3*k/(p*q)-L/((1-p)*(1-q))
    a=-2*(p-q)*(k/(p*q)-B)
    l=k/q-k/p+L/(1-q)-L/(1-p)
    assert sp.cancel((a-l)/(p-q)-2*B+relation(p,q))==0
    assert sp.cancel((relation(p,q)-relation(p,r))/(r-q)
                     -3*k/(p*q*r)-L/((1-p)*(1-q)*(1-r)))==0
    for n in range(3,129,2):
        for i in range(1,n):
            d=gcd(i,n)
            # A unit modulo n sending i to d*(n/d-1)/2.
            assert any(gcd(u,n)==1 and u*i%n==d*((n//d-1)//2) for u in range(1,n))
    assert 2**10>1+8*4**3
    print("all-distinct obstruction and odd-order conjugates through 127: OK")


def depth():
    # t=tan^2(k/2).  Fourfold step, two successive exceptional sums.
    x=sp.symbols('x')
    u=16*x*(1-x)**2/(1-6*x+x*x)**2
    P=sp.Poly(sp.together(u+u.subs(x,1-x)-1).as_numer_denom()[0],x)
    Q=sp.Poly(sp.together(P.as_expr().subs(x,u)).as_numer_denom()[0],x)
    assert P.degree()==8 and Q.degree()==32 and P.gcd(Q).is_one
    print('bad pair polynomial coefficients',P.all_coeffs(),'gcd with next = 1')
    for ratio,exceptional,chain in ((2,8,1),(4,4,2)):
        merges=3
        assert exceptional+chain*(merges+1+exceptional)==20
        print('ratio',ratio,'at most 20 consecutive bad frequencies')


def measure(edge,G):
    I4=np.eye(4,dtype=object)
    @lru_cache(None)
    def line(x,i):
        return (edge(x,i,1)+edge(x,i,-1)-2*I4)[:,i]
    def loop(i,j,s,t):
        x=ORIGIN
        val=I4
        for a,b in ((i,s),(j,t),(i,-s),(j,-t)):
            val=val@edge(x,a,b)
            x=shift(x,a,b)
        assert x==ORIGIN
        return val-I4
    def top(x):
        return max(map(abs,x.flat))
    raw=F(0)
    projected=[]
    angles={}
    for i,j in PAIRS:
        value=0
        for s,t in product((-1,1),repeat=2):
            Q=loop(i,j,s,t)
            value=value+s*t*Q
            raw=max(raw,top(Q))
            assert not (G@Q+Q.T@G+Q.T@G@Q).any()
        Y=G@value
        angles[i,j]=(Y-Y.T)*F(1,8)
        angles[j,i]=-angles[i,j]
    for i,j,l,m in splits:
        projected.append(top(angles[i,j]+angles[l,m]))
    agg=top(sum(F(1024**i,1024**3)*line(ORIGIN,i) for i in R))
    deriv=top(sum((line(shift(ORIGIN,i,1),i)-line(shift(ORIGIN,i,-1),i))*F(1,2)
                  for i in R))
    return max(projected),agg,deriv,raw


def trapped(n):
    node,ang=coordinates(n)
    M=n**6
    for a in range(2):
        @lru_cache(None)
        def L(x):
            u,ell,_=node(x,a)
            return u*ell
        @lru_cache(None)
        def edge(x,i,s):
            y=shift(x,i,s)
            K=np.zeros((4,4),dtype=object)
            for (l,r),b in zip(PAIRS,ang(x if s>0 else y,a,i)):
                K[l,r],K[r,l]=s*b,-s*b*ETA[l]*ETA[r]
            A,d=cayley(K,M)
            b,adj=det_adj(L(x))
            return (adj@A@L(y))*F(1,b*d)
        E=node(ORIGIN,a)[0]*F(1,M)
        G=E.T@np.diag(np.array(ETA,dtype=object))@E
        vals=measure(edge,G)
        assert all(x*n*isqrt(n)<1 for x in vals)
        if a==0:
            first=vals
        else:
            assert vals==first
    print("trapped",n,"projected, direct, centered, whole loops / h^(3/2)",
          *["%.6g"%float(x*n*isqrt(n)) for x in vals])


def control(n):
    # Bypass the small jump test on the two diagonal branches of D8.
    for flag in (False,True):
        def L(x):
            f=1+F(sum(x[1:]) if flag else x[1],n)
            return (f**-2,f,f,f) if flag else (f**-2,F(1),f,f)
        def edge(x,i,s):
            y=shift(x,i,s)
            q=(sum(x)-(s<0))%3
            signs=[1 if i or j in (0,q+1) else -1 for j in range(4)]
            return np.diag(np.array([p*b/a for p,b,a in zip(signs,L(y),L(x))],dtype=object))
        a,b,c,r=measure(edge,np.diag(np.array(ETA,dtype=object)))
        assert a==b==c==0 and r==2
        print('D8 branch, varying H',flag,'projected, direct, centered, raw: 0 0 0 2')


if __name__=='__main__':
    verify_rows()
    projection()
    trace_identity()
    depth()
    ranks()
    for n in (64,1024):
        trapped(n)
    control(1024)
    print('D4 projected loops OK')
