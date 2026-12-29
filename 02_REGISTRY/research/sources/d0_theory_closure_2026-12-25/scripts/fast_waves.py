#!/usr/bin/env python3
"""Контрпример к выводу гладкости из показаний: точная вакуумная волна
g = dt^2-dx^2-L^2(e^{2b}dy^2+e^{-2b}dz^2), u=t-x, b=lam*a*sin(u/lam), L''=-b'^2 L, lam=n^(-1/8).
При n->oo поля сходятся равномерно, предел имеет Ric_uu=a^2 (не вакуум), а все 148 откликов
принятой цены и каждой диагонали малы против допуска. Целочисленный счёт репозитория, T=n^12 sqrt n.
Запуск: python3 fast_waves.py ПУТЬ_К_d0_closure_checks.py k...   (n=2^k, k чётное)"""
import sys
import numpy as np
from mpmath import mp, mpf
import staggered as stg, skew
skew.W.update(plus=lambda r,t,s,u:s*u, minus=lambda r,t,s,u:-s*u)
def wave(lam,a,phi,N=24):
    # ряд для L по U=(u-u0)/lam: L_UU=-lam^2 a^2 cos^2(U+phi) L, L(0)=1, L'(0)=0
    q=[]                                        # cos^2(U+phi)=(1+cos(2U+2phi))/2
    for j in range(N): q.append((mpf(j==0)+mp.cos(2*phi+j*mp.pi/2)*mpf(2)**j/mp.factorial(j))/2)
    L=[mpf(1),mpf(0)]
    for j in range(N-2): L.append(-lam**2*a**2*sum(q[i]*L[j-i] for i in range(j+1))/((j+1)*(j+2)))
    def AC(U):
        l=sum(c*U**j for j,c in enumerate(L)); dl=sum(j*c*U**(j-1) for j,c in enumerate(L) if j)/lam
        b=lam*a*mp.sin(U+phi); db=a*mp.cos(U+phi); p,m=mp.exp(b),mp.exp(-b)
        return l*p,l*m,(dl+l*db)*p,(dl-l*db)*m
    def f(kind,p,n):
        A,C,dA,dC=AC((mpf(p[0])-mpf(p[1]))/n/lam); e=np.eye(4,dtype=object)*mpf(1); e[2,2]=A; e[3,3]=C
        aux,om=stg.zero()
        for i,d in ((2,dA),(3,dC)):
            om[i][i,0]=om[i][0,i]=d; om[i][i,1]=-d; om[i][1,i]=d
        return e,[mpf(1)]*2,aux,om
    return f,AC
if __name__=='__main__':
    a=mpf(1)
    for k in map(int,sys.argv[2:]):
        n=2**k; mp.dps=int(12.5*k*.302)+60; lam=mpf(n)**(-mpf(1)/8); tol=9/8/2**(k/2)
        out=[]
        for phi in ('0.3','1.1','2.0'):
            fn,AC=wave(lam,a,mpf(phi)); r=[]
            for m in ('eq','plus','minus'):
                M=skew.load(m,1); M['data']=fn; v=np.array(M['stencil']('wave',n)[0],dtype=float); r.append((abs(v[:26]).max(),abs(v[26:]).max()))
            out.append(r)
        z=np.array(out,float).max(0)
        h=mpf(1)/n; F=lambda p:fn('',p,n); e0,_,_,_=F((0,0,0,0)); half=0
        for r in range(4):
            y=[0]*4; y[r]=1; mid=[mpf(0)]*4; mid[r]=mpf(1)/2; K=F(mid)[3][r]/n; I=np.eye(4)
            B=np.linalg.solve(np.array(I-K/2,float),np.array(I+K/2,float)); half=max(half,abs(np.array(e0[:,r],float)-B@np.array(F(y)[0][:,r],float)).max()*n)
        print(f'n=2^{k} lam={float(lam):.4f} допуск {tol:.2e} | узлы/рёбра: принятая {z[0][0]:.1e}/{z[0][1]:.1e}  S+ {z[1][0]:.1e}/{z[1][1]:.1e}  S- {z[2][0]:.1e}/{z[2][1]:.1e} | отношение к допуску {z.max()/tol:.2g} | половины шага/h {float(half):.2f}',flush=True)
