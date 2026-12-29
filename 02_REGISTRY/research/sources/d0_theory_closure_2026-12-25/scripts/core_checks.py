#!/usr/bin/env python3
"""Короткие проверки шагов ядра: корень p+p^2=1; Re(uv) на Q8; неподвижные показания внешней алгебры при трёх бустах (14);
Q8 - единственная некоммутативная группа порядка <=8 с нормальными циклическими подгруппами."""
import itertools, numpy as np
from fractions import Fraction as F
from itertools import permutations
p=(5**.5-1)/2; print('p+p^2-1 =',p+p*p-1,' delta0-1/(2phi^3) =',(p-p*p)/2-1/(2*((1+5**.5)/2)**3))
def qm(u,v): a,b,c,d=u; e,f,g,h=v; return (a*e-b*f-c*g-d*h,a*f+b*e+c*h-d*g,a*g-b*h+c*e+d*f,a*h+b*g-c*f+d*e)
B=[tuple(int(i==j) for j in range(4)) for i in range(4)]
print('Re(uv) =',[[qm(u,v)[0] for v in B] for u in B])
subs=[s for k in range(5) for s in itertools.combinations(range(4),k)]
def ext(M): return np.array([[np.linalg.det(M[np.ix_(a,b)]) if len(a)==len(b) and a else float(a==b) for b in subs] for a in subs])
R=[]
for j in (1,2,3):
    U=np.eye(4); U[np.ix_((0,j),(0,j))]=np.array([[5,3],[3,5]])/4; R.append(ext(U).T-np.eye(16))
R=np.vstack(R); r=np.linalg.matrix_rank(R); N=np.linalg.svd(R)[2][r:]
print('неподвижных показаний:',16-r,' на адресах',[subs[i] for i in range(16) if abs(N[:,i]).max()>1e-9])
