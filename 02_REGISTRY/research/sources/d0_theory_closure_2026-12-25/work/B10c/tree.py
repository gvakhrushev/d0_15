#!/usr/bin/env python3
"""Может ли волна записи продолжаться на L более мелких записей, если старые e, Phi и связь сохранены, а новая рябь любая.
Q_L(v): наименьшая сумма средних квадратов (e, Phi, h*omega) по записям от нулевой до L-й. Нужен numpy. Запуск: python3 -B tree.py"""
import itertools, os, sys
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import H, Hp, Hm, d
SELF = 1.
IX = list(range(17))+list(range(21, 45)); NN = list(itertools.product((0, 1), repeat=4))
def svd(A):
    """SVD через эрмитову матрицу: обычная иногда не сходится."""
    try: return np.linalg.svd(A, full_matrices=False)
    except np.linalg.LinAlgError: r = np.linalg.qr(A.conj().T, mode="reduced"); u, s, w = np.linalg.svd(r[1].conj().T, full_matrices=False); return u, s, w@r[0].conj().T
def ker(k):
    s, vh = np.linalg.svd(H(k))[1:]; n = (s < 1e-8).sum(); return vh[-n:].conj().T
def cost(k0, L):
    """Базис решений (41 x m), которые продолжаются на L уровней, и форма Q_L на нём."""
    q, s, _ = np.linalg.svd(ker(k0)[IX], full_matrices=False); q = q[:, s > 1e-7]
    if L == 0: return q, np.eye(q.shape[1])
    A, B = [], []
    for n in NN:
        k1 = np.array(k0)/2+np.pi*np.array(n); b, Q = cost(k1, L-1)
        if b.shape[1] == 0: continue
        D = np.ones(41)
        for r in range(4): D[17+6*r:23+6*r] = 2*(-1)**n[r]*np.cos(k1[r]/2)
        w, v = np.linalg.eigh(Q); A.append(D[:, None]*b@v/np.sqrt(w))
    A = np.hstack(A); u, s, vh = svd(A); g = s > 1e-7; u, s = u[:, g], s[g]
    x = np.linalg.svd(q-u@(u.conj().T@q)); keep = np.r_[x[1], np.zeros(q.shape[1]-len(x[1]))] < 1e-6; b = q@x[2].conj().T[:, keep]
    c = (u.conj().T@b)/s[:, None]; return b, c.conj().T@c+SELF*np.eye(b.shape[1])
def bounds(k0, L):
    b, Q = cost(np.array(k0, float), L)
    if b.shape[1] == 0: return 0, 0., 0.
    N = ker(np.array(k0, float)); C = np.linalg.lstsq(N[IX], b, rcond=1e-9)[0]; Z = N@C; E = Z.conj().T@((Hp(k0)-Hm(k0))/(2*d))@Z; w, v = np.linalg.eigh(Q); T = v/np.sqrt(w); e = np.linalg.eigvalsh(T.conj().T@(E+E.conj().T)@T/2); return b.shape[1], e[0], e[-1]
def one(a): return cost(*a)
def par(k0,L,pool):
    global cost
    # верхние уровни здесь, нижние в процессах
    k0=np.array(k0,float); kk=[k0/2+np.pi*np.array(n) for n in NN]; res=dict(zip([k.tobytes() for k in kk],pool.map(one,[(k,L-1) for k in kk],chunksize=1))); old=cost
    def c(k,l):
        k=np.array(k,float); return res[k.tobytes()] if l==L-1 and k.tobytes() in res else old(k,l)
    cost=c; r=bounds(k0,L); cost=old; return r
if __name__ == '__main__':
    print('частота, L, размер пространства, наименьшая и наибольшая энергия при среднем квадрате 1 (среднее по всем L + 1 записям)')
    with Pool(5) as p:
        for k, Ls in (([2., 2., 0, 0], (1, 2, 3)), ([1.8, 1.8, 0, 0], (1, 2, 3)), ([1., 1., 0, 0], (1, 2)), ([2., 2., 1.5, 1.5], (1, 2, 3)), ([2., 2., 1.5, 0], (1, 2, 3))):
            for L in Ls: print(k, L, '%d %.3e %.3e' % (lambda r: (r[0], r[1]*(L+1), r[2]*(L+1)))(par(k, L, p)), flush=True)
