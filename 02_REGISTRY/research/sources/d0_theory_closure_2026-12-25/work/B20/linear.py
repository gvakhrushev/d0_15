"""Линейный счёт: какие волны старшего уровня выдерживают одно измельчение и какой старый поворот они дают."""
import os, sys, itertools
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B15')); from sym import *
def D(k): return np.concatenate([np.repeat(1+np.exp(1j*np.asarray(k)), 6), np.full(4, 2.)])
def null(M, t=1e-9): u, s, v = np.linalg.svd(M); r = (s > t).sum(); return v[r:].conj().T
def survive(S, k, L):
    """пространство волн частоты k, которые продолжаются на L измельчений"""
    N = null(S.raw(np.array(k)));
    if L == 0 or N.shape[1] == 0: return N
    C = []
    for n in itertools.product((0, 1), repeat=4):
        q = np.array(k)/2+np.pi*np.array(n); V = survive(S, q, L-1)
        if V.shape[1]: C.append(D(q)[:, None]*V)
    if not C: return N[:, :0]
    C = np.concatenate(C, 1); Q = np.eye(28)-N@N.conj().T; X = null(Q@C); W = C@X; u, s, _ = np.linalg.svd(W, full_matrices=False); return u[:, s > 1e-8]
if __name__ == '__main__':
    rng = np.random.default_rng(4); a, b = rng.uniform(.3, 2.8, 2)
    val = {'0': 0., 'p': np.pi, 'a': a, 'b': b, 'h': np.pi/2, 't': 2*np.pi/3}
    for fr in (0, 1, 2):
        S = Sym(I4 if fr == 0 else random_e(np.random.default_rng(100+fr), .25)); T = {}
        for m in itertools.product('0pabht', repeat=4):
            k = [val[c] for c in m]; V = survive(S, k, 1)
            if V.shape[1]:
                old = D(k)[:, None]*V; o = np.linalg.matrix_rank(old, 1e-7); act = tuple(r for r in range(4) if abs(V[6*r:6*r+6]).max() > 1e-7); ax = tuple(r for r in range(4) if abs(old[6*r:6*r+6]).max() > 1e-7)
                key = (sum(c == 'p' for c in m), V.shape[1], o, bool(set(m)-set('0p'))); T.setdefault(key, []).append((''.join(m), act, ax))
        print('репер', fr); [print('   pi-компонент, волн, из них видны ещё уровнем старше, есть другие частоты:', q, '| наборов', len(v), '| пример', v[0], v[-1]) for q, v in sorted(T.items())]
