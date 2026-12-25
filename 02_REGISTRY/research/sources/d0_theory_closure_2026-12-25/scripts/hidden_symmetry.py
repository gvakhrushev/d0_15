#!/usr/bin/env python3
"""Точная скрытая симметрия показаний сдвига (Ск21) при любых K, l:
e_r(x) -> e_r(x)+a_r(x), где B_xy a_r(y) = -a_r(x) вдоль своей оси r. Все D_w и все обходы не меняются,
а столбцы e, det e и цена (Ск35) меняются. Проверка на случайной записи и случайных словах.
Запуск: python3 hidden_symmetry.py"""
import numpy as np
rng=np.random.default_rng(1); eta=np.diag([1.,-1,-1,-1]); L=3; pts=list(np.ndindex(*(2*L+1,)*4)); h=1/16
sh=(2*L+1,)*4
K=np.zeros(sh+(4,4,4))                      # K[x][r], ребро x -> x+r
for i in range(4):
    for j in range(i+1,4):
        v=rng.normal(size=sh+(4,))*.2; K[...,i,j]=v; K[...,j,i]=-eta[i,i]*eta[j,j]*v
l=np.exp(rng.normal(size=sh)*.2); e=np.eye(4)+rng.normal(size=sh+(4,4))*.1
up=lambda x,r,s=1:tuple(x[m]+s*(m==r) for m in range(4))
def B(x,r): k=K[x][r]; return l[up(x,r)]/l[x]*np.linalg.solve(np.eye(4)-k/2,np.eye(4)+k/2)
def G(E,x,r):
    b=B(x,r); g=np.eye(5); g[:4,:4]=b; g[:4,4]=h*(E[x][:,r]+b@E[up(x,r)][:,r])/2; return g
a=np.zeros_like(e)
for x in pts:
    for r in range(4):
        if x[r]==0: a[x][:,r]=rng.normal(size=4)*.1
        else: y=up(x,r,-1); a[x][:,r]=-np.linalg.solve(B(y,r),a[y][:,r])
def word(E,x,w):
    g=np.eye(5)
    for r,s in w:
        if s>0: g=g@G(E,x,r); x=up(x,r)
        else: x=up(x,r,-1); g=g@np.linalg.inv(G(E,x,r))
    return g
mx=0
for _ in range(300):
    x=[L]*4; w=[]
    for _ in range(12):
        r,s=rng.integers(4),rng.choice([-1,1])
        if 0<=x[r]+s<=2*L: x[r]+=s; w.append((r,s))
    mx=max(mx,abs(word(e,(L,)*4,w)-word(e+a,(L,)*4,w)).max())
c=(L,)*4; print('300 слов до 12 шагов: наибольшее изменение показаний',mx,'| изменение репера в узле',abs(a[c]).max(),'| det e:',np.linalg.det(e[c]),'->',np.linalg.det(e[c]+a[c]))
