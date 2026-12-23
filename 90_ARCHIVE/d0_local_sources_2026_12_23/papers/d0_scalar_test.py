#!/usr/bin/env python3
"""Independent local check of D0 (Ск19,21–23,35,40), revision df26443.

Python 3.10+ and numpy, mpmath, sympy. Run: python3 d0_scalar_test.py
One interior vertex and four outgoing links per sector, both signs of all
74 independent raw coordinates. This is the reduced, thresholded action W,
not a simulation of the full physical clock, apparatus, gain or archive.
Smooth data and the radial steps are prepared in mpmath. On the resulting
integer inputs the threshold and all differences of sums are exact. Printed
ratios use floats. Optional --digits changes the initial precision.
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
        f = mp.root(t,3)
        scale = np.array([1,f,f,f], dtype=object)
        c = mp.sqrt(2)/3
        v = mp.log(t)
        if kind == 'circle':
            field = [c*mp.cos(v),c*mp.sin(v)]
            aux[0,0],aux[1,0] = -4*c*mp.sin(v)/t,4*c*mp.cos(v)/t
        elif kind == 'line':
            field = [c,c*v]
            aux[1,0] = 4*c/t
        else:
            raise ValueError(kind)
        # Fixed orthogonal rotation so both fields contribute at t=1.
        field=list(directions()*mp.matrix(field))
        aux[:,0]=list(directions()*mp.matrix(list(aux[:,0])))
        for i in (1,2,3):
            connection[i,0,i] = connection[i,i,0] = f/(3*t)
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


def stencil(kind,n):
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

    def local_term(index,j=-1,bump=0):
        a,r,t,orient,x,steps=loops[index]
        def vertex(v):
            values=node(v)
            if v==O and j==74:  # single physical displacement of both counters
                return values[:16]+tuple(values[16+i]+bump[i] for i in (0,1))+values[18:]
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
            rounded=(2*T*raw+den)//(2*den)
            need(all(abs(v)<8*T for v in rounded),'threshold window')
            return adj[i,:] @ rounded
        return orient*(term(r,t)-term(t,r))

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
    # Radial probe: one pair of settings at one vertex, scaled by h^3.
    # Exact sums are evaluated separately for both signs.
    ell=[mp.mpf(q)/M for q in node(O)[16:18]]
    jumps=tuple(int(mp.floor(a*mp.log(a)*n**3+mp.mpf('0.5'))) for a in ell)
    need(all(abs(x)+abs(d)<8*M for x,d in zip(node(O)[16:18],jumps)), 'radial window')
    need(all(jumps), 'both test components must move')
    radial=[]
    support=sorted(set(by_input[16]+by_input[17]))
    for sign in (-1,1):
        v=tuple(sign*d for d in jumps)
        change=sum(local_term(k,74,v)-center[k] for k in support)
        radial.append(int(change)*sign*n**5/(32*M**3*T))
    return np.array(vals),radial,diff


def symbolic():
    import sympy as sp
    t=sp.Symbol('t',positive=True)
    c=sp.sqrt(2)/3
    u=sp.log(t)
    for circle,phi in [(False,sp.Matrix([c,c*u])),(True,sp.Matrix([c*sp.cos(u),c*sp.sin(u)]))]:
        phi=sp.Matrix([[3,-4],[4,3]])*phi/5
        a=t**sp.Rational(1,3)
        H=sp.diff(a,t)/a
        velocity=phi.diff(t)
        speed=velocity.dot(velocity)
        residual=phi.diff(t,2)+3*H*velocity
        checks=[3*H**2-3*speed/2,-2*sp.diff(H,t)-3*H**2-3*speed/2,
                velocity.dot(residual),phi.dot(residual)+(c**2/t**2 if circle else 0)]
        need(all(sp.simplify(x)==0 for x in checks),'FLRW equations')
        need((residual+(phi/t**2 if circle else sp.zeros(2,1))).applyfunc(sp.simplify)==sp.zeros(2,1),
             'scalar equations')
    x,y=sp.symbols('x y',real=True)
    b=sp.Rational(1,4)
    sigma=-3*b**2*(x*x+y*y)/4
    need(sp.simplify(-sp.diff(sigma,x,2)-sp.diff(sigma,y,2)-3*b**2)==0, 'transverse Ricci')
    print('Symbolic FLRW equations, wave residuals, radial tests and transverse curvature verified.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--n',nargs='+',type=int,default=[8,16,32,64,128])
    parser.add_argument('--case',nargs='+',choices=['circle','line','transverse'],
                        default=['circle','line','transverse'])
    parser.add_argument('--digits',type=int,default=65)
    args=parser.parse_args()
    symbolic()
    mp.dps=args.digits
    need(mp.dps>=40,'set at least 40 decimal places')
    print('case n | max errors: 16 frame, 2 ell, 8 y, 48 K | radial (-) (+) | max +/- disagreement')
    for kind in args.case:
        for n in args.n:
            need(n>=4 and not n&(n-1),'n must be a power of two >= 4')
            vals,radial,_=stencil(kind,n)
            expected=np.zeros((74,1))
            C=mp.sqrt(2)/3
            if kind=='circle':
                for i,u in enumerate([mp.mpf(3)/5,mp.mpf(4)/5]):
                    expected[16+i,0]=float(-3*C*u/mp.exp(C*u))
            err=np.max(abs(vals-expected),axis=1)
            parts=[float(max(x)) for x in (err[:16],err[16:18],err[18:26],err[26:])]
            if n in (8,16,32,64,128):
                # Regression checks on the five reported sizes only.
                # They are not analytical error bounds on untested meshes.
                target=-2/3 if kind=='circle' else 0
                need(max(abs(z-target) for z in radial)<1/n**2, 'radial regression')
                need(max(parts[:3])<1/n**2 and parts[3]<0.5/n, 'coordinate regression')
            print(kind,n,*[f'{p:.6g}' for p in parts],*[f'{d:+.10g}' for d in radial],
                  f'{abs(vals[:,0]-vals[:,1]).max():.4g}',flush=True)


if __name__=='__main__':
    main()
