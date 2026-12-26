#!/usr/bin/env python3
"""Какие частоты выдерживают бесконечное удвоение на плоском репере и какая у этих волн энергия при плавном продолжении. Запуск: python3 -B chains.py"""
import itertools, os, sys
import numpy as np
D0=os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(D0,'..','B9')); sys.path.insert(0,D0)
from check import H,Hp,Hm,d,sv,FREE
from jitter import GEN
np.set_printoptions(precision=4,suppress=True,linewidth=170)
print('1) точки нечётного порядка с лишними решениями против трёх семейств из RESULT_RU.md')
def inW(t,a):
    z=[x for x in (t,)+a if x]
    if len(set(z))<=1: return True
    for i in range(3):
        if a[i]==t:
            o=[a[j] for j in range(3) if j!=i]
            if 0 in o or o[0]==o[1]: return True
    return False
for q in (3,5,7,9,11):
    bad=0
    for t in range(0,(q-1)//2+1):
        for a in itertools.combinations_with_replacement(range(0,(q-1)//2+1),3):
            if (t,)+a==(0,0,0,0): continue
            bad+=((sv(2*np.pi*np.array((t,)+a)/q)<1e-9).sum()>FREE)!=inW(t,a)
    print('   порядок',q,'расхождений',bad)
Fr=np.vstack([np.array([g.ravel() for g in GEN]).T,np.zeros((1,6))])
def ker(k,tol=1e-8):
    k=(k+np.pi)%(2*np.pi)-np.pi; s,vh=np.linalg.svd(H(k))[1:]; n=(s<tol).sum(); N=vh[-n:].conj().T; return k,N
def common(k,L,sh=None):
    P=0; ks=[]
    for j in range(L):
        k1,N=ker(k); ks.append(k1); q,s,_=np.linalg.svd(N[:17],full_matrices=False); q=q[:,s>1e-6]; P=P+q@q.conj().T
        k=k1/2+(np.pi*sh[j] if sh is not None else 0)
    w,v=np.linalg.eigh(P/L); return ks,w,v[:,w>1-1e-9]
def en(k,V):
    k,N=ker(k); C=np.linalg.lstsq(N[:17],V,rcond=None)[0]; Z=N@C; Q=Z.conj().T@((Hp(k)-Hm(k))/(2*d))@Z; return np.linalg.eigvalsh((Q+Q.conj().T)/2)
print('2) решения, общие для k, k/2, ..., k/16, сверх рамки, и их энергия на трёх уровнях')
for k in ([2.,2.,1.5,0],[2.,2.,1.5,1.5],[1.,1.,.7,0],[2.,2.,0,0],[2.5,2.5,0,0],[3.,3.,0,0],[1.9,.4,1.3,-.7],[0,0,0,2.],[2.,0,0,0],[2,0,1.3,2]):
    ks,w,V=common(np.array(k),5); W=V-Fr@np.linalg.lstsq(Fr,V,rcond=None)[0]; u,s,_=np.linalg.svd(W,full_matrices=False); m=(s>1e-6).sum(); X=u[:,:m]
    print(k,'размер',V.shape[1],'сверх рамки',m,'след. число',w[w<1-1e-9][-1:]); 
    for q in ks[:3]: print('     k0=%.2f'%q[0],en(q,X))
