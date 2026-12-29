"""D4. Integer trials on a stationary three-dimensional record, before
and after the reversible change r2 -> r1+r2. Also four flat reference sites.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import isqrt
import numpy as np
import sympy as sp
from mass_rows import UNIT, PAIRS, ETA, ORIGIN, all_tests, cayley, shift, det_adj


def tape(n,p,order):
    M=n**6
    E=UNIT*M
    E[1,2]=M*int(order>0)
    def node(x,a):
        return E,M,np.zeros(4,dtype=object)
    @lru_cache(None)
    def ang(x,a,i):
        phase=p+2*x[1]+(3 if order else 1)*x[2]+x[3]
        active=(i==1 or (order and i==2))
        if order==2 and i==2:
            phase+=1
        f=(1,0,-1,0)[phase%4]
        return [f*int(j==(0,2) and active)*(M//n**2) for j in PAIRS]
    return node,ang


def radial(n,site):
    M=n**6
    @lru_cache(None)
    def node(x,a):
        z=np.array([i+(n//64)*int(j==site) for j,i in enumerate(x)],dtype=object)
        E=(M//n**2)*((n*n+z@z)*UNIT+2*np.outer(z,z))
        return E,M,np.zeros(4,dtype=object)
    return node,lambda x,a,i:[0]*6


def edges(n,data):
    node,ang=data
    M=n**6
    @lru_cache(None)
    def matrix(x,i,s):
        y=shift(x,i,s)
        K=np.zeros((4,4),dtype=object)
        for (a,b),v in zip(PAIRS,ang(x if s==1 else y,0,i)):
            K[a,b],K[b,a]=s*v,-s*v*ETA[a]*ETA[b]
        R,d=cayley(K,M)
        e,l,_=node(x,0)
        j,m,_=node(y,0)
        c,B=det_adj(e)
        return y,(m*B@R@j)*F(1,c*d*l)
    def word(u,v):
        x,L=matrix(ORIGIN,abs(u)-1,1 if u>0 else -1)
        y,R=matrix(x,abs(v)-1,1 if v>0 else -1)
        return L@R
    out=F(0)
    for i,j in PAIRS:
        for a,b in product((-1,1),repeat=2):
            u,v=a*(i+1),b*(j+1)
            S=word(u,v)+word(-v,-u)-2*UNIT
            out=max(out,max(map(abs,S.flat)))
    return out


def leading():
    # Sheared coframe and a variation E_30. There are two meters.
    z=sp.symbols('z')
    R=sp.eye(4)
    R[1,2]=1
    R[3,0]=z
    X=sp.zeros(4)
    X[0,2]=X[2,0]=1
    W=R.det()*R.inv()*X*sp.diag(*ETA)*R.inv().T
    assert W[2,3].diff(z)==-1
    f=lambda n:(1,0,-1,0)[n%4]
    for order in (1,2):
        rc=[]
        for p in range(4):
            q=p+order-1
            L=0
            for s,t in product((1,-1),repeat=2):
                b=q-3*int(s<0)
                L+=t*(f(b)-f(b+t))
            assert L==2*(f(q)-f(q+1))
            rc.append(-F(L,4))
        print('e30 leading',order,*rc)


def run_wave(n,order):
    f=lambda n:(1,0,-1,0)[n%4]
    fails=[]
    values=[]
    scale=F(0)
    for p in range(4):
        data=tape(n,p,order)
        cut,worst,fail,out=all_tests(n,'wave',data)
        assert len(out)==148
        fails.append(len(fail))
        if order:
            q=p+order-1
            want=-F(f(q)-f(q+1),2)
            for sign in (-1,1):
                assert ('e',12,sign) in fail
                assert abs(out['e',12,sign]-want)<F(1,n**3)
            values.append('%.9g'%float(out['e',12,1]))
        else:
            assert not fail
            assert not any(out.values())
            scale=max(scale,edges(n,data)*n*n)
    print('stationary',n,'order',order,'failed per 148',*fails,
          'e30' if order else 'max n^2 S',*(values if order else ['%.8g'%float(scale)]))
    assert scale<5


def run_ref(n):
    high=F(0)
    for i in range(4):
        data=radial(n,i)
        cut,worst,fail,out=all_tests(n,'radial',data)
        assert len(out)==148 and not fail
        high=max(high,max(worst.values()))
        assert edges(n,data)*n*n<13
    print('flat cubic',n,'four sites all 592 pass, max / tolerance %.5g'%float(high/cut))


if __name__=='__main__':
    leading()
    for n in (64,256,1024):
        for order in (0,1,2):
            run_wave(n,order)
    for n in (256,1024):
        run_ref(n)
    print('D4 shear OK')
