#!/usr/bin/env python3
"""Запись с неограниченными первыми разностями, которая проходит все строки (docs/03, теорема 5).

Плоская волна на сетке: поля зависят от n = x0 - x1, e = diag(1, 1, L exp(beta), L exp(-beta)), мерки постоянны, y = 0,
связь на рёбрах 2 и 3 есть центральная разность, умноженная на нулевой поворот. L'' = -beta'^2 L.
beta(u) = a u log log(1/|u|): отношение beta(h)/h растёт без границы.
1) волна с L = 1 решает линейные строки точно: проверка на случайных наклонах, остаток квадратичен по их скачкам;
2) строки у места u = 0 при h = 2^-m; наклоны берутся по точной формуле, предел h -> 0 берётся при вспомогательном шаге 1e-5;
3) повороты на старом ребре и на двух новых: расхождение, делённое на h."""
import itertools
import numpy as np
from scipy.integrate import quad
from finite_loops import g, GEN, cay
SH=(1,-1,0,0)
def dens(e,P,y,om,h):
    b=np.linalg.inv(e); D=np.linalg.det(e); T=0; rl=lambda A,k: np.roll(A,-k,axis=0); mv=lambda R,v: np.einsum('nab,nb->na',R,v)
    ed=lambda r,s,base: cay(s*h*rl(om[:,r],base if s>0 else base-SH[r]))
    for s,u in itertools.product((1,-1),repeat=2):
        for r,t in itertools.permutations(range(4),2):
            i=s*SH[r]; j=u*SH[t]; th=lambda k,c: np.exp(rl(P,k)-P)[:,None]*rl(e,k)[:,:,c]
            A=ed(r,s,0); B=A@ed(t,u,i); Ap=ed(t,u,0); Bp=Ap@ed(r,s,j)
            D1=.5*s*h*(th(0,r)+mv(A,th(i,r)))+.5*u*h*(mv(A,th(i,t))+mv(B,th(i+j,t)))
            D2=.5*u*h*(th(0,t)+mv(Ap,th(j,t)))+.5*s*h*(mv(Ap,th(j,r))+mv(Bp,th(i+j,r)))
            Q=B@np.linalg.inv(Bp); X=b@((Q-np.eye(4))@g+np.einsum('na,nb->nab',D1-mv(Q,D2),y))@b.swapaxes(1,2)
            T=T+s*u*D*(X[:,r,t]-X[:,t,r])/32/h**2
    return T
def rows(rec,h,c,w=4):
    """наибольшие строки у места c: репер, мерка, начала, связь по сырой букве K = h omega"""
    F=[A[c-w:c+w+1].astype(complex) for A in rec]; ep=1e-30; R=[[],[],[],[]]
    def d(q,ix,val): G=[A.copy() for A in F]; G[q][(w,)+ix]+=1j*ep*val; return dens(*G,h)[1:-1].imag.sum()/ep
    for a in range(4):
        R[0]+=[d(0,(a,r),1) for r in range(4)]; R[2].append(d(2,(a,),1)); R[3]+=[d(3,(a,),X)/h for X in GEN]
    R[1].append(d(1,(),1)); return np.array([np.abs(x).max() for x in R])
def null(c):
    m=np.zeros((4,4)); m[0,c]=m[c,0]=m[1,c]=1; m[c,1]=-1; return m
def record(beta,L,h):
    p,q=L*np.exp(beta),L*np.exp(-beta); n=len(p); e=np.zeros((n,4,4)); e[:,0,0]=e[:,1,1]=1; e[:,2,2]=p; e[:,3,3]=q; om=np.zeros((n,4,4,4))
    for c,f in ((2,p),(3,q)): om[:,c]=((np.roll(f,-1)-np.roll(f,1))/2/h)[:,None,None]*null(c)
    return e,np.zeros(n),np.zeros((n,4)),om
def scale(sec,d):
    L=np.ones(len(sec))
    for i in range(1,len(L)-1): L[i+1]=2*L[i]-L[i-1]+d*d*sec[i]
    return L
a0=.5
def rough(m,N=12,d=1e-5):
    lh=m*np.log(2); lg=lambda v: lh-np.log(max(abs(v),1e-300)); slope=lambda v: a0*(np.log(lg(v))-1/lg(v)); n=np.arange(-N,N+1)
    f=np.array([0 if i==0 else a0*i*np.log(lg(i)) for i in n]); sec=[-quad(lambda v:(1+v)*slope(i+v)**2,-1,0,limit=200)[0]-quad(lambda v:(1-v)*slope(i+v)**2,0,1,limit=200)[0] for i in n]
    return f,record(d*f,scale(sec,d),d),d
if __name__=='__main__':
    rng=np.random.default_rng(0); x=rng.normal(size=24)
    print('1) наклоны 1 + t*x со случайными x: t | репер | мерка | y | связь')
    for t in (1,.1,.01):
        s=1+t*x; d=1e-5; b=np.r_[0,np.cumsum(s)]; sec=np.r_[0,-(s[1:]**2+s[:-1]**2)/2,0]; print('  ',t,*['%.1e'%v for v in rows(record(d*b,scale(sec,d),d),d,12)])
    print('2) h | первая разность beta / h | репер | мерка | y | связь (сырая K)')
    for m in (10,20,50,100,1000,10**4,10**6):
        f,rec,d=rough(m); M=np.max([rows(rec,d,c) for c in range(5,len(f)-5)],axis=0); print('   2^-%d'%m,'%.2f'%np.abs(np.diff(f)).max(),*['%.1e'%v for v in M])
    print('3) h | расхождение поворотов старого и двух новых рёбер, делённое на h')
    for m in (10,20,50,100,1000,10**6):
        al=lambda m,i: a0*(0 if i==0 else i*np.log(m*np.log(2)-np.log(abs(i)))); cd=lambda m,i:(al(m,i+1)-al(m,i-1))/2
        print('   2^-%d'%m,'%.1e'%max(abs(cd(m,i)-cd(m+1,2*i)) for i in range(-9,10)))
