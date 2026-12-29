"""Какие волны (K,Y) решают строки точно, что они дают на старом ребре и что из этого проходит строки старого уровня."""
import sys, itertools, numpy as np
from sym import *
np.seterr(all='ignore'); NN = np.array(list(itertools.product((0, 1), repeat=4)))
def null(A, tol=1e-9): u, s, v = np.linalg.svd(A); return v[(s > tol).sum():].conj().T
def D(k): return np.concatenate([np.repeat(1+np.exp(1j*k), 6), np.full(4, 2.)])
def survive(S, k0, levels):
    """Размер пространства волн с частотой k0, которые продолжаются на levels уровней."""
    N0 = null(S.raw(k0))
    if levels == 0 or N0.shape[1] == 0: return N0
    P = [D(k0/2+np.pi*n)[:, None]*survive(S, k0/2+np.pi*n, levels-1) for n in NN]; P = np.hstack(P)
    if P.shape[1] == 0: return N0[:, :0]
    u, s, _ = np.linalg.svd(P, full_matrices=False); Q = u[:, s > 1e-8]; w = null(np.hstack([N0, -Q]), 1e-8); X = N0@w[:N0.shape[1]]
    if X.shape[1] == 0: return X
    u, s, _ = np.linalg.svd(X, full_matrices=False); return u[:, s > 1e-8]
if __name__ == '__main__':
    rng = np.random.default_rng(3); g = {'0': 0., 'p': np.pi}
    for i in range(3):
        e = random_e(rng, .25) if i else I4; S = Sym(e); print('репер', 'единичный' if i == 0 else 'случайный', flush=True)
        for pat in itertools.product('0px', repeat=4):
            k = np.array([g.get(c, 0) if c != 'x' else rng.uniform(.5, 2.6) for c in pat]); n = [survive(S, k, L).shape[1] for L in (0, 1, 2)]
            old = np.linalg.matrix_rank(D(k)[:, None]*null(S.raw(k)), 1e-8) if n[0] else 0
            print('  ', ''.join(pat), 'волн', n[0], ' не гаснет на старых буквах', old, ' с одним измельчением', n[1], ' с двумя', n[2], flush=True)
