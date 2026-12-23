#!/usr/bin/env python3
"""D0 closure strategy. Local and symbolic checks, Python 3.10+.
Dependencies: numpy, sympy, mpmath. Run without options for the full check.
The local integer stencil is adapted from the earlier scalar test by ChatGPT.
This uses the formulas Sc21-23,35,39-40 of the D0 contract, not the full clock.
The centre lattice data are rounded in mpmath. Integer differences are exact.
Numbers printed for comparison with the continuum are floating point.
"""
from functools import lru_cache
from itertools import product, permutations, combinations
import argparse
import numpy as np
from mpmath import mp

D = range(4)
ID = np.eye(4, dtype=object)
ETA = np.diag(np.array([1,-1,-1,-1],dtype=object))
O = (0,0,0,0)
BASIS = list(combinations(D,2))


def directions():
    return mp.matrix([[3,-4],[4,3]])/5


def need(ok, what):
    if not ok:
        raise ArithmeticError(what)


def adjdet(a):
    # Faddeev–LeVerrier, integer matrices of size 4 only.
    b = ID
    for k in (1,2,3):
        q = a @ b
        b = q - (q.trace()//k)*ID
    adj = -b
    det = (a[0,:] @ adj[:,0])
    need(det > 0 and np.array_equal(a @ adj, det*ID), 'adjugate or domain')
    return adj, det


def offset(point, r, sign):
    v = list(point)
    v[r] += sign
    return tuple(v)


def data(kind, point, n):
    t = 1 + mp.mpf(point[0])/n
    x = mp.mpf('0.2')+mp.mpf(point[1])/n
    y = -mp.mpf(1)/7+mp.mpf(point[2])/n
    connection = np.zeros((4,4,4),dtype=object)
    aux = np.zeros((2,4),dtype=object)
    if kind == 'transverse':
        a = mp.mpf(1)/4
        f = mp.exp(-3*a*a*(x*x+y*y)/4)
        scale = np.array([1,f,f,1], dtype=object)
        field = [a*x,a*y]
        connection[1,1,2] = -3*a*a*y/2
        connection[2,1,2] = 3*a*a*x/2
        connection[:,2,1] = -connection[:,1,2]
        aux[0,1] = aux[1,2] = -4*a/f
    else:
        p = {'extra':mp.mpf(3)/4,'radiation':mp.mpf(1)/2}.get(kind,mp.mpf(1)/3)
        f = t**p
        scale = np.array([1,f,f,f], dtype=object)
        c = mp.sqrt(2)/3
        v = mp.log(t)
        if kind == 'extra':
            field = [-v/2,-v/2]
            aux[:,0] = [-2/t,-2/t]
        elif kind == 'radiation':
            field = [mp.mpf(0)]*2
        elif kind == 'circle':
            field = [c*mp.cos(v),c*mp.sin(v)]
            aux[0,0],aux[1,0] = -4*c*mp.sin(v)/t,4*c*mp.cos(v)/t
        elif kind == 'line':
            field = [c,c*v]
            aux[1,0] = 4*c/t
        else:
            raise ValueError(kind)
        # Fixed orthogonal rotation so both fields contribute at t=1.
        if kind in ('line','circle'):
            field=list(directions()*mp.matrix(field))
            aux[:,0]=list(directions()*mp.matrix(list(aux[:,0])))
        for i in (1,2,3):
            connection[i,0,i] = connection[i,i,0] = p*f/t
    return np.diag(scale), [mp.exp(z) for z in field], aux, connection


def prepared(kind,n):
    M=n**6
    def quant(v):
        q=int(mp.floor(v*M+mp.mpf('0.5')))
        need(abs(q) < 8*M-1,'raw window')
        return q

    @lru_cache(None)
    def node(x):
        e,ell,y,_ = data(kind,x,n)
        return tuple(quant(v) for v in [*e.flat,*ell,*y.flat])

    @lru_cache(None)
    def edge(x,r,a):
        mid = list(x)
        mid[r] += mp.mpf('0.5')
        e,_,y,omega = data(kind,mid,n)
        er = e[:,r]
        corr = (np.outer(er,y[a])-np.outer(y[a],er)) @ ETA / 4
        K=(omega[r]+corr)/n
        need(np.array_equal(K.T @ ETA,-ETA @ K),'Lorentz algebra')
        return tuple(quant(K[i,j]) for i,j in BASIS)

    return node,edge


def stencil(kind,n,prepared_cut=False):
    from fractions import Fraction as F
    M,T=n**6,n**12
    node,edge=prepared(kind,n)

    @lru_cache(None)
    def info(values,a):
        E=np.array(values[:16],dtype=object).reshape(4,4)
        Y=np.array(values[18+4*a:22+4*a],dtype=object)
        adj,det=adjdet(E)
        Z=np.vstack((M*ETA,Y)) @ adj.T
        return E,values[16+a],adj,det,Z

    @lru_cache(None)
    def transfer(start,end,k,r,s,a):
        E,ell,*_=info(start,a)
        F,f,*_=info(end,a)
        K=np.zeros((4,4),dtype=object)
        for (i,j),v in zip(BASIS,k):
            K[i,j]=v
            K[j,i]=-ETA[i,i]*ETA[j,j]*v
        adj,det=adjdet((2*M)*ID-s*K)
        B=f*(adj @ ((2*M)*ID+s*K))
        den=ell*det
        G=np.zeros((5,5),dtype=object)
        G[:4,:4]=(2*M*n)*B
        G[:4,4]=s*(den*E[:,r]+B @ F[:,r])
        G[4,4]=2*M*n*den
        return G

    # Each loop is visited once for each ordered pair and sign choice.
    # Enumerate exactly those with origin at one of their four corners.
    by_input=[[] for _ in range(74)]
    loops=[]
    for a,(r,t),(s,u) in product(range(2),permutations(D,2),product((-1,1),repeat=2)):
        for p,q in product(range(2),repeat=2):
            x=offset(offset(O,r,-p*s),t,-q*u)
            here=x
            steps=[]
            touched=set(range(16))
            touched.add(16+a)
            if here==O:
                touched.update(range(18+4*a,22+4*a))
            for axis,sign in ((r,s),(t,u),(r,-s),(t,-u)):
                there=offset(here,axis,sign)
                low=here if sign>0 else there
                first=26+24*a+6*axis
                if low==O:
                    touched.update(range(first,first+6))
                steps.append((here,there,low,axis,sign,first))
                here=there
            need(here==x,'open square')
            for j in touched:
                by_input[j].append(len(loops))
            loops.append((a,r,t,s*u,x,steps))

    def local_term(index,j=-1,bump=0,smooth=False):
        a,r,t,orient,x,steps=loops[index]
        def vertex(v):
            values=node(v)
            if v==O and j==74:
                return bump
            if v==O and 0<=j<26:
                return values[:j]+(values[j]+bump,)+values[j+1:]
            return values
        H=None
        for start,end,low,axis,sign,first in steps:
            k=edge(low,axis,a)
            if low==O and first<=j<first+6:
                m=j-first
                k=k[:m]+(k[m]+bump,)+k[m+1:]
            G=transfer(vertex(start),vertex(end),k,axis,sign,a)
            H=G if H is None else H @ G
        _,_,adj,det,Z=info(vertex(x),a)
        den=H[4,4]*det
        def term(i,k):
            raw=H[:4,:] @ Z[:,k]
            if smooth:
                return F(int(T*(adj[i,:] @ raw)),int(den))
            rounded=(2*T*raw+den)//(2*den)
            need(all(abs(v)<8*T for v in rounded),'threshold window')
            return adj[i,:] @ rounded
        return orient*(term(r,t)-term(t,r))

    if prepared_cut:
        unit=n*(n+1)
        centre=tuple(((2*v+unit)//(2*unit))*unit for v in node(O))
        m=F(n+1,n)
        scale=F(n*n,32*M**3*T)
        def shifted(factor,mode):
            if mode=='scale':
                powers=[1]*16+[-1]*10
            else:
                powers=[0]*16+[1,-1]+[0]*8
            shifted_values=[v*factor**p for v,p in zip(centre,powers)]
            need(all(a.denominator==1 for a in shifted_values),'integer support')
            return tuple(map(int,shifted_values))
        def total(data,smooth=False,origins=False):
            if not smooth:
                need(all(abs(v)<8*M for v in data),'range')
            return scale*sum(local_term(i,74,data,smooth) for i in range(len(loops))
                             if not origins or loops[i][4]==O)
        def pair(mode,factor,smooth):
            p=2 if mode=='scale' else 1
            return (total(shifted(factor,mode),smooth)-total(shifted(1/factor,mode),smooth))/(factor**p-factor**(-p))
        dens=total(centre,True,True)
        need(pair('scale',m,True)==dens,'scale identity on the prepared centre')
        current=pair('relative',m,True)
        # Second, purely algebraic control without thresholding.
        need(pair('relative',F(2),True)==current,'relative response for two different factors')
        errors=[abs(pair('scale',m,False)-dens),abs(pair('relative',m,False)-current)]
        need(max(errors)*n**9 < 1000,'rounded probe regression')
        print('aligned',kind,n,'w, relative, threshold errors:',
              *[f'{float(u):.9g}' for u in (dens,current,*errors)],flush=True)
        return

    center=[local_term(i) for i in range(len(loops))]
    need(len(loops)==384 and all(by_input),'incomplete support')
    diff=[]
    for j in range(74):
        row=[]
        for sign in (-1,1):
            delta=sum(local_term(i,j,sign)-center[i] for i in by_input[j])
            row.append(int(delta)*sign)
        diff.append(row)
    # W = h^2/32 times the sum over integer terms divided by M^3 T.
    # Divide a signed difference by h^4 / M to get a density.
    denom=32*M*M*T
    vals=[[v*n*n/denom for v in row] for row in diff]
    price = sum(v for v,loop in zip(center,loops) if loop[4]==O)
    norm = 32*M**3*T
    dens = int(price)*n*n / norm
    scale = [*node(O)[:16], *[-q for q in node(O)[16:26]]]
    ward = max(abs(n*n * (sum(scale[j]*diff[j][i] for j in range(26))-2*int(price))/norm)
               for i in range(2))
    ell = np.array([a/M for a in node(O)[16:18]])[:,None]
    relative = (np.array(vals)[16:18]*ell).T @ np.array([1.,-1.])
    if kind=='extra' and n in (64,128):
        # Conditional comparison with the one-pending-receipt bound only.
        limit=F(147456*256,n**4)
        checks=[abs(F(v*n*n,denom)) <= limit for v in diff[0]]
        need(checks==[n==64]*2,'two-sided time-column test')
    return np.array(vals),dens,ward,max(abs(relative))


def analytic():
    import sympy as sp
    # Residual E with both indices down in an orthonormal (+---) frame.
    unit=sp.eye(4)
    eta=sp.diag(1,-1,-1,-1)
    coeff=sp.symbols('c0:10')
    S=sp.zeros(4)
    for (a,b),c in zip([(i,j) for i in D for j in range(i,4)],coeff):
        S[a,b]=S[b,a]=c
    eq=[S[0,i] for i in range(1,4)]+[S[i,j] for i,j in combinations(range(1,4),2)]
    v=sp.ones(4,1)
    for i in range(1,4):
        w=unit[:,0]+unit[:,i]
        need((v.T*eta*w)[0]==0,'tangency')
        eq.append((v.T*S*w)[0])
    A=sp.Matrix(eq).jacobian(coeff)
    tr=(eta*S).trace()
    need(A.rank()==9 and A[:6,:].rank()==6,'screen rank')
    vec=sp.Matrix([eta[i,j] for i in D for j in range(i,4)])
    need(A*vec==sp.zeros(9,1),'trace freedom')
    C=sp.Matrix(eq+[tr]).jacobian(coeff)
    need(C.rank()==10, 'trace closure')
    print("screen ranks 6/9/10; absolute determinant with trace =",abs(C.det()))
    t=sp.symbols('t',positive=True)
    for p,r in [(sp.Rational(3,4),-sp.Rational(1,2)), (sp.Rational(1,2),0)]:
        H=p/t
        b=r*(3*p-1)/t**2
        e=3*H**2-3*r**2/t**2
        f=-2*H.diff(t)-3*H**2-3*r**2/t**2
        need(sp.simplify(e-3*f+6*b)==0,'trace + two scalars')
        if r:
            need(sp.simplify(e+f)==0 and sp.simplify(e*t**(-4*r))==sp.Rational(15,16),'extra family')
            need(b*t**2==-sp.Rational(5,8),'scalar value')
        else:
            need(f*t**2==sp.Rational(1,4) and e==3*f,'radiation')
    # General homogeneous FLRW example for a free relative-field potential.
    x,y,a,b,H,k=sp.symbols('x y a b H k',real=True)
    V=sp.exp(2*x)*k*y
    rhs=[a,b,-3*H*a-4*V/3,-3*H*b-2*sp.exp(2*x)*k/3,-3*(a*a+b*b)/4]
    constraint=3*H**2-3*(a*a+b*b)/4-V
    need(sp.simplify(sum(f*constraint.diff(u) for u,f in zip((x,y,a,b,H),rhs)))==0,'Friedmann propagation')
    need(constraint.subs({x:0,y:0,a:2,b:0,H:1})==0,'initial data')
    print("FLRW, scalar signs and variable potential constraints verified")


def exact_loop():
    """Unthresholded loop, arbitrary rational data. No continuum approximation."""
    import sympy as sp
    import random
    rnd=random.Random(7103)
    rat=sp.Rational
    h=rat(1,16)
    eta=sp.diag(1,-1,-1,-1)
    one=sp.eye(4)
    def sm():
        return rat(rnd.randint(-3,3),64)
    def gate():
        A=sp.Matrix(4,4,lambda i,j:sm())
        K=eta*(A-A.T)
        return (one-K/2).inv()*(one+K/2)
    for it in range(12):
        E=[one+sp.Matrix(4,4,lambda i,j:sm()) for _ in D]
        Q=[gate() for _ in D]
        ell=[1+sm() for _ in D]
        c=[1+sm() for _ in D]
        y=sp.Matrix([sm() for _ in D])
        r,t=rnd.sample(range(4),2)
        s,u=rnd.choice([-1,1]),rnd.choice([-1,1])
        dirs=[(r,s),(t,u),(r,-s),(t,-u)]
        def direct(E,ell,y):
            H=sp.eye(5)
            for i,(axis,sign) in enumerate(dirs):
                j=(i+1)%4
                B=ell[j]*Q[i]/ell[i]
                G=sp.eye(5)
                G[:4,:4]=B
                G[:4,4]=sign*h*(E[i][:,axis]+B*E[j][:,axis])/2
                H=H*G
            Z=eta.col_join(y.T)*E[0].inv().T
            X=E[0].adjugate()*(H*Z)[:4,:]
            return s*u*h**2*(X[r,t]-X[t,r])/32
        def decompose():
            T=one
            U=[sp.zeros(4,1) for i in D]
            for i,(axis,sign) in enumerate(dirs):
                j=(i+1)%4
                U[i]+=sign*h*T*E[i][:,axis]/2
                T=T*Q[i]
                U[j]+=sign*h*T*E[j][:,axis]/2
            def entry(A):
                X=E[0].adjugate()*A*E[0].inv().T
                return s*u*h**2*(X[r,t]-X[t,r])/32
            return entry(T*eta),[entry(z*y.T) for z in U]
        L,J=decompose()
        Z=direct(E,ell,y)
        need(Z==L+sum(j*e/ell[0] for j,e in zip(J,ell)),'ratio linearity')
        Z2=direct([e*d for e,d in zip(E,c)],[e/d for e,d in zip(ell,c)],y/c[0])
        need(Z2==c[0]**2*Z,'pointwise scale identity')
        cut=[rnd.randrange(2) for _ in D]
        a=rat(9,8)
        f=lambda d:direct(E,[e*d**b for e,b in zip(ell,cut)],y)
        need((f(a)-f(1/a))/(a-1/a)==sum(J[i]*ell[i]/ell[0]*(cut[i]-cut[0]) for i in D),'exact cut')
    # On a flat centre the scale c=2 at one site rescales V_00 by 1/2.
    for n in (16,64,256):
        T=n**12
        z=8*T+3*T//4
        need(T//2 < z-8*T+rat(1,2) <= T, 'old named threshold distinguishes scale')
    print('12 rational noncommuting loop tests: scaling, scalar flow and two-sided cut exact')


def discrete_pressure():
    # Periodic flat example for the algebraic estimate in the report.
    rng=np.random.default_rng(413)
    for n in (4,8,16):
        shape=(n,)*4
        a=rng.normal(size=shape)
        grad=lambda x,k:n*(np.roll(x,-1,axis=k)-x)
        central=lambda x,k:n*(np.roll(x,-1,axis=k)-np.roll(x,1,axis=k))/2
        freqs=4*n*n*np.sin(np.pi*np.fft.fftfreq(n))**2
        sym=sum(x for x in np.ix_(freqs,freqs,freqs,freqs))
        def neg(v):
            return sum(np.sum(abs(np.fft.fftn(x,norm="ortho"))**2/np.where(sym==0,1,sym)) for x in v)**.5
        norm=lambda x:np.linalg.norm(x.ravel())
        err=abs(neg([grad(a,i) for i in D])/norm(a-a.mean())-1)
        need(err<1e-12,'discrete pressure estimate')
        checker=(-1.)**np.indices(shape).sum(axis=0)
        need(neg([central(checker,i) for i in D])==0 and checker.mean()==0,'checkerboard')
        need(abs(neg([grad(checker,i) for i in D])/norm(checker)-1)<1e-12,'forward differences')
        print('periodic n =',n,'Fourier relative error =',f'{err:.3g}','centred derivative misses checkerboard')


def series(args):
    print("case n | W(origin)/h^4, scale identity error, relative response, e00, ell0, max node/edge errors")
    for kind in args.case:
        for n in args.n:
            need(n>=8 and not n&(n-1),'n must be a power of two >= 8')
            vals,dens,ward,rel=stencil(kind,n)
            exp=np.zeros((74,1))
            C=mp.sqrt(2)/3
            if kind=='circle':
                for i,u in enumerate([mp.mpf(3)/5,mp.mpf(4)/5]):
                    exp[16+i,0]=float(-3*C*u/mp.exp(C*u))
            if kind=='extra':
                exp[[0,5,10,15],0]=-15/16
                exp[16:18,0]=-15/8
            if kind=='radiation':
                exp[0,0]=-3/4
                exp[[5,10,15],0]=1/4
            err=np.max(abs(vals-exp),axis=1)
            parts=[float(max(x)) for x in (err[:26],err[26:])]
            print(kind,n,*[f'{p:.10g}' for p in (dens,ward,rel,vals[0].mean(),vals[16].mean(),*parts)],flush=True)
            if n in (8,16,32,64,128,256):
                need(parts[0]<10/n**2 and parts[1]<4/n,'node/edge regression')
                need(ward<100/n**4,'scale identity truncation')
                expected=3*float(C)*7/10 if kind=='circle' else 0
                need(abs(dens-expected)<10/n**2, 'density regression')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n',nargs='+',type=int,default=[8,16,32,64,128,256])
    names=['extra','line','circle','transverse','radiation']
    parser.add_argument('--case',nargs='+',choices=names,default=names)
    parser.add_argument('--digits',type=int,default=70)
    args=parser.parse_args()
    mp.dps=args.digits
    need(mp.dps>=40,'set at least 40 decimal places')
    analytic()
    exact_loop()
    discrete_pressure()
    series(args)
    for n in args.n:
        for kind in args.case:
            if kind in ('circle','extra') and n in (16,64,256):
                stencil(kind,n,prepared_cut=True)


if __name__=='__main__':
    main()
