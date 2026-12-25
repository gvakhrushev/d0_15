#!/usr/bin/env python3
"""Можно ли спрашивать о порядке по отдельным знакам и по отдельным парам направлений (docs/08, четыре входа).

Верное искривлённое решение (Ск17): g = dt^2 - t^(2/3) dx^2, обе мерки Phi = (1/3) log t. Наибольшие строки у места t = 1.
Общий счёт и обе диагонали решение принимают. Один выбор знаков даёт по сырой букве связи постоянный отклик,
одна пара направлений даёт постоянный отклик по реперу. Такие вопросы отвергают верную запись."""
from finite_loops import *
def kas(n,m=9,q=1/3):
    h=1/n; t=1+h*(np.arange(m)-m//2); T=lambda x:x
    e=np.zeros((m,4,4)); e[:,0,0]=1
    for i in (1,2,3): e[:,i,i]=t**(1/3)
    P=q*np.log(t); y=np.zeros((m,4)); y[:,0]=4*q/t
    om=np.zeros((m,4,4,4)); k=(1/3+q)*t**(1/3+q-1)/t**q
    for i in (1,2,3): om[:,i,i,0]=k; om[:,i,0,i]=k
    return h,e,P,y,om
def rows(n,pairs=None):
    h,e,P,y,om=kas(n); c=len(P)//2; ep=1e-30
    def go(kind,E,PP,Y,O):
        d=dens(E,PP,Y,O,h,pairs)
        for k in d: v=d[k][c-2:c+3].imag.sum()/ep; acc.setdefault((kind,),{}).setdefault(k,[]).append(v)
    acc={}
    Z=lambda A:A.astype(complex).copy()
    for a in range(4):
        for r in range(4): E=Z(e); E[c,a,r]+=1j*ep; go('e',E,Z(P),Z(y),Z(om))
    E=Z(P);E[c]+=1j*ep;
    for a in range(4): Y=Z(y); Y[c,a]+=1j*ep; go('y',Z(e),Z(P),Y,Z(om))
    for r in range(4):
        for p in range(6): O=Z(om); O[c,r]+=1j*ep*GEN[p]; go('om',Z(e),Z(P),Z(y),O)
    return acc
A4 = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
top = lambda A, kind, ks: np.abs(sum(np.array(A[(kind,)][k]) for k in ks)).max()
print('n | вопрос | строки репера | строки y | строки связи по сырой букве K')
for n in (16, 64, 256, 1024):
    A = rows(n)
    for name, ks in (('общий счёт', A4), ('диагональ s = u', [(1, 1), (-1, -1)]), ('диагональ s = -u', [(1, -1), (-1, 1)]), ('знаки (+,+)', [(1, 1)])):
        print(n, '|', name, '|', '%.1e | %.1e | %.1e' % (top(A, 'e', ks), top(A, 'y', ks), top(A, 'om', ks)*n))
    A = rows(n, [(0, 1), (1, 0)]); print(n, '| только пара 0 и 1 |', '%.3f' % top(A, 'e', A4))
