#!/usr/bin/env python3
"""Хватает ли того, что старые буквы не переписывают (docs/03, открытый вопрос; задача B9).

При удвоении сетки старая буква связи есть среднее новых по ребру, старая буква y та же. Поэтому дрожание,
которое держится на всех уровнях, вдоль части направлений (R0) длинноволновое, а вдоль остальных (R1) не трогает связь.
Ищем фазы k на R1, при которых внутренние строки допускают такое дрожание с y != 0.
Потом делим каждую найденную фазу пополам (16 вариантов на четырёх осях) и смотрим, допускает ли дрожание
следующая, более мелкая запись. Отчёт: сколько делений подряд выдержала самая живучая фаза.
Это поиск по трём реперам, а не доказательство."""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import itertools
import numpy as np
from scipy.optimize import minimize

g = np.diag([1., -1, -1, -1]); E4 = np.eye(4); G = []; F3 = np.array([0, 1, -1])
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

def ph(k, s): return np.concatenate([np.full(6, np.exp(.5j*s*k[r])) for r in range(4)]+[np.ones(4)])
def coef(e):                                       # H(k) есть многочлен от exp(ik) степени 1 по каждой оси
    S = np.zeros((3, 3, 3, 3, 28, 28), complex)
    for n in itertools.product(range(3), repeat=4):
        k = 2*np.pi*np.array(n)/3; p = ph(k, 1); S[n] = np.outer(p, p.conj())*symbol(k, e)
    return np.fft.fftn(S, axes=(0, 1, 2, 3))/81
def Hk(C, k):
    for r in range(4): C = np.tensordot(np.exp(1j*F3*k[r]), C, axes=(0, 0))
    p = ph(k, -1); return np.outer(p, p.conj())*C
rng = np.random.default_rng(1)
for name, e in (('e = I', np.eye(4)), ('e случайный', np.eye(4)+.35*rng.normal(size=(4, 4))), ('e случайный', np.eye(4)+.35*rng.normal(size=(4, 4)))):
    C = coef(e); k = rng.uniform(-3, 3, 4); assert abs(Hk(C, k)-symbol(k, e)).max() < 1e-13
    found = deep = 0
    for m in range(1, 5):
        for R1 in itertools.combinations(range(4), m):
            cols = [c for r in range(4) if r not in R1 for c in range(6*r, 6*r+6)]+[24, 25, 26, 27]
            def next_level(x):
                Y = [np.array(x)/2+np.pi*np.array(n) for n in itertools.product((0, 1), repeat=m)]; return [y for y in Y if sv(y) < 1e-5]
            def sv(x):
                k = np.zeros(4); k[list(R1)] = x; return np.linalg.svd(Hk(C, k)[:, cols], compute_uv=False)[-1]
            for _ in range(8*m):
                r = minimize(sv, rng.uniform(-np.pi, np.pi, m), method='Nelder-Mead', options=dict(xatol=1e-7, fatol=1e-12, maxiter=1500))
                if r.fun < 1e-7:
                    found += 1; X = [r.x]; d = 0
                    while X and d < 12: X = [y for x in X for y in next_level(x)]; d += bool(X)
                    deep = max(deep, d)
    print(name, '| нули найдены:', 'да' if found else 'нет', '| делений пополам выдержано:', deep, flush=True)
