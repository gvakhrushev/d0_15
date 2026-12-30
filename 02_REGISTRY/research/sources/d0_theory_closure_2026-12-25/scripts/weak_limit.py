#!/usr/bin/env python3
"""Проверка теоремы о пределе на негладких записях: e, Phi с изломами, omega и y со скачками
(первые разности e, Phi ограничены, полная вариация omega, y ограничена, третьих разностей нет).
Поля зависят от x^1, период 1. Сравниваются dW_h[psi] конечной цены (точная формула петли, без округления)
и первая вариация предельного действия (Ск36) в слабой форме. Запуск: python3 weak_limit.py"""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import numpy as np, itertools
eta=np.diag([1.,-1,-1,-1]); PAIRS=list(itertools.combinations(range(4),2)); rng=np.random.default_rng(5); I4=np.eye(4)
def gen(v):
    X=np.zeros(v.shape[:-1]+(4,4))
    for m,(i,j) in enumerate(PAIRS): X[...,i,j]=v[...,m]; X[...,j,i]=-eta[i,i]*eta[j,j]*v[...,m]
    return X
class Lip:      # кусочно-линейная с изломами + гладкая
    def __init__(s,shape,amp,smooth=False):
        s.c=rng.uniform(0,1,(3,)); s.a=rng.normal(size=(3,)+shape)*amp*(0 if smooth else 1); s.b=rng.normal(size=(2,)+shape)*amp; s.sh=shape
    def __call__(s,x):
        x=np.asarray(x)[(...,)+(None,)*len(s.sh)]; o=s.b[0]*np.sin(2*np.pi*x)+s.b[1]*np.cos(2*np.pi*x)
        for c,a in zip(s.c,s.a): o=o+a*np.abs((x-c)%1-.5)*2
        return o
    def d(s,x):
        x=np.asarray(x)[(...,)+(None,)*len(s.sh)]; o=2*np.pi*(s.b[0]*np.cos(2*np.pi*x)-s.b[1]*np.sin(2*np.pi*x))
        for c,a in zip(s.c,s.a): o=o+2*a*np.sign((x-c)%1-.5)
        return o
class BV:       # ступеньки + гладкая
    def __init__(s,shape,amp,smooth=False):
        s.c=rng.uniform(0,1,(4,)); s.a=rng.normal(size=(4,)+shape)*amp*(0 if smooth else 1); s.b=rng.normal(size=(2,)+shape)*amp; s.sh=shape
    def __call__(s,x):
        x=np.asarray(x)[(...,)+(None,)*len(s.sh)]; o=s.b[0]*np.sin(2*np.pi*x)+s.b[1]*np.cos(2*np.pi*x)
        for c,a in zip(s.c,s.a): o=o+a*(((x-c)%1)<.37)
        return o
F=dict(e=Lip((4,4),.05),f=Lip((2,),.1),w=BV((2,4,6),.3),y=BV((2,4),.3)); P=dict(e=Lip((4,4),.3,1),f=Lip((2,),.3,1),w=BV((2,4,6),.5,1),y=BV((2,4),.5,1))
def discrete(N,eps,signs):
    h=1/N; x=np.arange(N)*h; g=lambda k,z:F[k](z)+eps*P[k](z)
    e=I4+g('e',x); f=g('f',x); y=g('y',x); wm=gen(g('w',x+h/2)); wn=gen(g('w',x))   # ребро вдоль 1: середина; прочие: поле от x^1 в узле
    b=np.linalg.inv(e); det=np.linalg.det(e); tot=0
    sh=lambda A,j:np.roll(A,-j,0)
    for a in (0,1):
        th=np.exp(f[:,a])[:,None,None]*e
        def step(j,r,s):       # поворот от x+j к x+j+s*(r==1)
            K=h*(sh(wm,j if s>0 else j-1)[:,a,1] if r==1 else sh(wn,j)[:,a,r])
            return np.linalg.solve(I4-s*K/2,I4+s*K/2),j+(s if r==1 else 0)
        for (r,t) in itertools.permutations(range(4),2):
            for s,u in signs:
                R1,j1=step(0,r,s); R2,j2=step(j1,t,u); S1,k1=step(0,t,u); S2,k2=step(k1,r,s); assert j2==k2
                col=lambda j,r:sh(th,j)[:,:,r,None]
                Dw=s*h/2*(col(0,r)+R1@col(j1,r))+u*h/2*(R1@col(j1,t)+R1@R2@col(j2,t))
                Db=u*h/2*(col(0,t)+S1@col(k1,t))+s*h/2*(S1@col(k1,r)+S1@S2@col(k2,r))
                Q=R1@R2@np.linalg.inv(S1@S2); tau=(Dw-Q@Db)*np.exp(-f[:,a])[:,None,None]
                m=b@(Q@eta-eta+tau@y[:,a][:,None,:])@np.swapaxes(b,1,2)
                tot+=s*u*(det*(m[:,r,t]-m[:,t,r])).sum()
    return tot*h/(32*h*h)*(4/len(signs))
def limit(eps,N=200000):
    x=(np.arange(N)+.5)/N; g=lambda k,z:F[k](z)+eps*P[k](z); e=I4+g('e',x); de=F['e'].d(x)+eps*P['e'].d(x); df=F['f'].d(x)+eps*P['f'].d(x)
    y=g('y',x); w=gen(g('w',x)); b=np.linalg.inv(e); det=np.linalg.det(e); db=-b@de@b; dd=det*np.einsum('nij,nji->n',b,de); tot=0
    for a in (0,1):
        for r,t in itertools.permutations(range(4),2):
            wr,wt=w[:,a,r],w[:,a,t]
            c=lambda X:np.einsum('n,ni,nij,j,nj->n',det,b[:,r],X,np.diag(eta),b[:,t])
            dc=lambda X:np.einsum('n,ni,nij,j,nj->n',dd,b[:,r],X,np.diag(eta),b[:,t])+np.einsum('n,ni,nij,j,nj->n',det,db[:,r],X,np.diag(eta),b[:,t])+np.einsum('n,ni,nij,j,nj->n',det,b[:,r],X,np.diag(eta),db[:,t])
            v=c(wr@wt-wt@wr)
            if r==1: v=v-dc(wt)
            if t==1: v=v+dc(wr)
            T=np.einsum('nij,nj->ni',wr,e[:,:,t])-np.einsum('nij,nj->ni',wt,e[:,:,r])
            if r==1: T=T+de[:,:,t]+df[:,a,None]*e[:,:,t]
            if t==1: T=T-de[:,:,r]-df[:,a,None]*e[:,:,r]
            v=v+det*np.einsum('ni,ni->n',b[:,r],T)*np.einsum('ni,ni->n',b[:,t],y[:,a]); tot+=v.mean()
    return tot/4
if __name__=='__main__':
    d=1e-4; L=(limit(d)-limit(-d))/(2*d); L0=limit(0); print('предел: действие',L0,' вариация',L)
    A=list(itertools.product((1,-1),repeat=2))
    for N in (16,64,256,1024,4096,16384):
        o=[]
        for S in (A,[(1,1),(-1,-1)],[(1,-1),(-1,1)]):
            o.append((discrete(N,0,S)-L0,(discrete(N,d,S)-discrete(N,-d,S))/(2*d)-L))
        print(N,' отклонение действия и вариации | принятая %.2e %.2e | S+ %.2e %.2e | S- %.2e %.2e'%tuple(z for p in o for z in p),flush=True)
