#!/usr/bin/env python3
"""Плотность (Ск35) по точным петлям (Ск21-23), отдельно для каждого выбора знаков (s, u). Поля зависят от x0.
Написано заново по лемме 1 docs/03. Модуль для sign_questions.py и flat_spectrum.py."""
import itertools
import numpy as np
g=np.diag([1.,-1,-1,-1]); I=np.eye(4); GEN=[]
for a,b in itertools.combinations(range(4),2):
    m=np.zeros((4,4)); m[a,b]=1; m[b,a]=-1; GEN.append(m@g)
GEN=np.array(GEN)
def cay(K): return np.linalg.solve(I-K/2,I+K/2)
def dens(e,P,y,om,h,pairs=None):
    """поля зависят только от x0; e[n,4,4], P[n], y[n,4], om[n,r,4,4] (om0 на полуцелом n+1/2). Плотность L[s,u][n] по направлениям, края отбрасываются вызывающим"""
    n=len(P); b=np.linalg.inv(e); D=np.linalg.det(e); out={}
    rl=lambda A,k: np.roll(A,-k,axis=0)
    def edge(r,s,base):   # K поворота первого шага из места base (сдвиг по x0), знак s
        A=om[:,r]
        if r==0: A=rl(A,base) if s>0 else rl(A,base-1)
        else: A=rl(A,base)
        return cay(s*h*A)
    for s,u in itertools.product((1,-1),repeat=2):
        L=0
        for r,t in pairs or itertools.permutations(range(4),2):
            i=s if r==0 else 0; j=u if t==0 else 0
            th=lambda k,c: np.exp(rl(P,k)-P)[:,None]*rl(e,k)[:,:,c]
            mv=lambda R,v: np.einsum('nab,nb->na',R,v)
            Ri=edge(r,s,0); Rj=edge(t,u,0); Rij=Ri@edge(t,u,i); Rji=Rj@edge(r,s,j)
            D1=.5*s*h*(th(0,r)+mv(Ri,th(i,r)))+.5*u*h*(mv(Ri,th(i,t))+mv(Rij,th(i+j,t)))
            D2=.5*u*h*(th(0,t)+mv(Rj,th(j,t)))+.5*s*h*(mv(Rj,th(j,r))+mv(Rji,th(i+j,r)))
            Q=Rij@np.linalg.inv(Rji); tau=D1-mv(Q,D2)
            X=(Q-I)@g+np.einsum('na,nb->nab',tau,y); X=b@X@b.swapaxes(1,2)
            L=L+s*u*D*(X[:,r,t]-X[:,t,r])/32/h**2
        out[s,u]=L
    return out
