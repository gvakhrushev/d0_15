#!/usr/bin/env python3
"""Дрожание связи и начал мерок на шаге сетки (docs/03, теорема 3).

Внутренние строки (24 по связи и 4 по y) около записи с постоянным репером линейны по (omega, y).
Для волны exp(ikx) в единицах шага это эрмитова матрица H(k) 28x28, одна на каждую мерку.
1) k = 0: определитель тот же, что в inner_rows; 2) k_r = pi: молчащие волны в строки репера ничего не дают;
3) есть и другие k с det H = 0, и там вклад в строки репера не ноль, а след его равен нулю;
4) волны теоремы 2: на сколько шагов меняется старая буква репера при следующем измельчении."""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import itertools
import numpy as np
from scipy.optimize import brentq

g = np.diag([1., -1, -1, -1]); I = np.eye(4); E4 = np.eye(4); G = []
for a, b in itertools.combinations(range(4), 2):
    m = np.zeros((4, 4)); m[a, b] = 1; m[b, a] = -1; G.append(m@g)
def symbol(k,e):
    """эрмитова матрица 28x28 для (omega_r^A, y) при постоянном e"""
    b=np.linalg.inv(e); d=np.linalg.det(e); H=np.zeros((28,28),complex)
    def om(r,pos):                                # K_r на ребре с серединой pos: массив [4,4,28]
        M=np.zeros((4,4,28),complex); ph=np.exp(1j*(k@pos))
        for A in range(6): M[:,:,6*r+A]=G[A]*ph
        return M
    y=np.zeros((4,28),complex)
    for i in range(4): y[i,24+i]=1
    for r,t in itertools.permutations(range(4),2):
        for s in (1,-1):
            for u in (1,-1):
                er,et=E4[r],E4[t]
                a1=s*om(r,s*er/2); a2=u*om(t,s*er+u*et/2); b1=u*om(t,u*et/2); b2=s*om(r,u*et+s*er/2)
                f=[a1,a2,-b2,-b1]
                # квадратичная часть Q: v^dag H v ; сумма conj(P) P' симметризуется
                Q2=np.zeros((4,4,28,28),complex)
                def prod(P,R): return .5*(np.einsum('ijm,jkn->ikmn',P.conj(),R)+np.einsum('ijn,jkm->ikmn',P,R.conj()))
                for p in range(4):
                    Q2+=.5*prod(f[p],f[p])
                    for q in range(p+1,4): Q2+=prod(f[p],f[q])
                Q1=a1+a2-b1-b2
                cr,ct=e[:,r],e[:,t]
                Dw=s/2*np.einsum('ijm,j->im',a1,cr)+u/2*np.einsum('ijm,j->im',2*a1+a2,ct)
                Dv=u/2*np.einsum('ijm,j->im',b1,ct)+s/2*np.einsum('ijm,j->im',2*b1+b2,cr)
                tau=Dw-Dv-np.einsum('ijm,j->im',Q1,s*cr+u*ct)
                T2=.5*(np.einsum('im,jn->ijmn',tau.conj(),y)+np.einsum('in,jm->ijmn',tau,y.conj()))
                X=np.einsum('ijmn,jk->ikmn',Q2,g)+T2
                H+=s*u*d*(np.einsum('i,ijmn,j->mn',b[r],X,b[t])-np.einsum('i,ijmn,j->mn',b[t],X,b[r]))/32
    return (H+H.conj().T)/2

def dH(k, p, q, t=1e-4):
    d = np.zeros((4, 4)); d[p, q] = t; return (symbol(k, I+d)-symbol(k, I-d))/(2*t)
print('1) det H(0) = %.6e, -81/2^32 = %.6e' % (np.linalg.det(2*symbol(np.zeros(4), I)).real, -81/2**32))
print('2) k, молчащих волн, наибольший вклад в строки репера')
for k in ([np.pi, .5, 2, -1], [np.pi, np.pi, 1, .5]):
    k = np.array(k); w, V = np.linalg.eigh(symbol(k, I)); V = V[:, abs(w) < 1e-10]
    top = max(abs(V.conj().T@dH(k, p, q)@V).max() for p in range(4) for q in range(4)); print('  ', np.round(k, 2), V.shape[1], 'меньше 1e-12' if top < 1e-12 else top)
print('3) k, где det H = 0 и k_r не pi: вклад в строки репера, наибольший и след')
for d, lo, hi in (([2.018, .195, -.982, -1.394], .9, 1.1), ([.619, 1.352, .226, -1.02], .9, 1.1)):
    d = np.array(d); mid = lambda a: np.sort(np.linalg.eigvalsh(symbol(a*d, I)))
    n0 = (mid(lo) > 0).sum(); n1 = (mid(hi) > 0).sum(); assert n0 != n1
    f = lambda a: mid(a)[28-max(n0, n1)]
    k = brentq(f, lo, hi, xtol=1e-13)*d; w, V = np.linalg.eigh(symbol(k, I)); v = V[:, np.argmin(abs(w))]
    T = np.array([[(v.conj()@dH(k, p, q)@v).real for q in range(4)] for p in range(4)])
    print('  ', np.round(k, 3), '%.3f' % abs(T).max(), 'меньше 1e-9' if abs(np.trace(T)) < 1e-9 else np.trace(T))
print('4) n, |e_h - e_h/4| / h для волн теоремы 2')
for m in (8, 16, 24, 32):
    n = 2.**m; u = np.linspace(0, 1, 2001); lam = n**-.125; l2 = (4*n)**-.125
    print('  ', '2^%d' % m, '%.0f' % (n*abs(np.exp(lam*np.sin(u/lam))-np.exp(l2*np.sin(u/l2))).max()))
