#!/usr/bin/env python3
"""Длинные волны на точных петлях: энергия на решениях линейных строк неотрицательна и равна нулю на именах и рамках.
Нужны numpy, scipy. Запуск: python3 -B check.py"""
import os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B9'))
from jitter import exact, ETA
rng = np.random.default_rng(3); d = 1e-4; ETA = np.asarray(ETA, float)
if ETA.ndim == 1: ETA = np.diag(ETA)
print('репер | h/длина | решений | собственные числа энергии, делённые на k^2 | разброс формы между изменениями репера | вклад имён и рамок')
for tr in range(4):
    e = np.eye(4)+(.3*rng.normal(size=(4, 4)) if tr else 0); e[0] *= np.sign(np.linalg.det(e)); ginv = np.linalg.inv(e.T@ETA@e); H = exact(e)
    w = rng.normal(size=3); A, B, C = ginv[0, 0], ginv[0, 1:]@w, w@ginv[1:, 1:]@w; xi = np.r_[(-B+np.sqrt(B*B-A*C))/A, w]; xi /= np.linalg.norm(xi)
    ms = [rng.normal(size=(4, 4)) for _ in range(6)]; HH = [(exact(e@(np.eye(4)+d*m)), exact(e@(np.eye(4)-d*m))) for m in ms]
    for t in (.04, .02, .01):
        k = t*xi; D = np.r_[np.full(17, t), np.ones(28)]                 # e, Phi порядка 1/k против связи: нормируем разности
        M = H(k)/np.outer(D, D); u, s, vh = np.linalg.svd(M); r = 13; N = vh[-r:].conj().T; free = vh[-9:].conj().T; Q = []
        for m, (a, b) in zip(ms, HH):
            q = N.conj().T@((a(k)-b(k))/2/d/np.outer(D, D))@N; dg = ginv@(e.T@ETA@e@m+(e.T@ETA@e@m).T)@ginv; Q.append((q+q.conj().T)/2/(xi@dg@xi))
        F = np.linalg.norm(free.conj().T@N@Q[0]@N.conj().T@free)
        ev = np.linalg.eigvalsh(Q[0]); print(tr, t, r, 's9,s10,s13,s14', *['%.0e'%x for x in s[[-9,-10,-13,-14]]], np.round(ev, 4)[[0, -4, -3, -2, -1]], 'разброс %.1e'%max(np.linalg.norm(q-Q[0]) for q in Q), 'имена %.0e'%F)
    k = .01*rng.normal(size=4); D = np.r_[np.full(17, .01), np.ones(28)]; s, vh = np.linalg.svd(H(k)/np.outer(D, D))[1:]; N = vh[-10:].conj().T
    print('   случайная частота: s10 %.0e, s11 %.0e, энергия десяти решений %.0e' % (s[-10], s[-11], max(np.linalg.norm(N.conj().T@((a(k)-b(k))/2/d/np.outer(D, D))@N) for a, b in HH)))
import itertools
# пилообразные волны имён: сколько независимых (a, phi) на частоте из 0 и pi продолжается на L уровней одними волнами имён
def names(k):
    s=np.sin(k); s[abs(s)<1e-12]=0
    if not s.any(): return np.zeros((17,0))
    C=np.cos(k/2)**2; q=s*(C.sum()-C); nz=C[s!=0]
    Z=np.eye(4)-np.outer(q,q)/(q@q) if np.ptp(nz)>1e-12 else np.eye(4)
    return orth(np.array([np.r_[np.outer(z,s).ravel(),-(s@z)] if np.ptp(nz)>1e-12 else np.r_[np.outer(z,s).ravel(),0*(s@z)] for z in Z]).T)
def orth(A):
    if A.shape[1]==0: return A
    u,s,_=np.linalg.svd(A,full_matrices=False); return u[:,s>1e-9]
def cap(A,B):
    if A.shape[1]==0 or B.shape[1]==0: return np.zeros((17,0))
    u,s,v=np.linalg.svd(A.T@B); return A@u[:,:len(s)][:,s>1-1e-9]
def K(k,L):
    corner=np.all(abs(np.sin(k))<1e-12); base=np.eye(17) if corner else names(k)
    if L==0: return base
    P=orth(np.hstack([K(k/2+np.pi*np.array(n),L-1) if not np.all(abs(np.sin(k/2+np.pi*np.array(n)))<1e-12) else np.zeros((17,0)) for n in itertools.product((0,1),repeat=4)]))
    return cap(base,P)
np.seterr(all='ignore')
print('частота из 0 и pi | продолжается на 1, 2, 3 уровня одними волнами имён')
for k in ((1, 0, 0, 0), (1, 1, 0, 0), (1, 1, 1, 0), (1, 1, 1, 1)): print(k, [K(np.pi*np.array(k, float), L).shape[1] for L in (1, 2, 3)])
