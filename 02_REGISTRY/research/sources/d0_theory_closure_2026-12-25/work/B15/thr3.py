"""Порог числом по трём уровням: Q_0 = R*R + tau, Q_L = R*R + tau + (I + sum_n D_n Q_{L-1}(k/2+pi n)^-1 D_n*)^-1."""
import sys, numpy as np, multiprocessing as mp
from sym import *
from two import NN, D
from thr import points, c2
np.seterr(all='ignore')
def Q(S, k, L, tau):
    """k: (m, 4). Возвращает (m, 28, 28)."""
    R = S.raw(k); q = np.conj(T(R))@R+tau*np.eye(28)
    if L:
        kk = (k[:, None]/2+np.pi*NN[None]).reshape(-1, 4); d = np.concatenate([np.repeat(1+np.exp(1j*kk), 6, 1), np.full((len(kk), 4), 2.)], 1)
        P = np.linalg.inv(Q(S, kk, L-1, tau)); P = (d[:, :, None]*P*np.conj(d)[:, None]).reshape(len(k), 16, 28, 28).sum(1); q = q+np.linalg.inv(np.eye(28)+(P+np.conj(T(P)))/2)
    return (q+np.conj(T(q)))/2
def lam(S, tau, rng, L=2, n=240, it=20):
    f = lambda k: np.concatenate([np.linalg.eigvalsh(Q(S, q, L, tau))[:, 0] for q in np.array_split(k, max(1, len(k)//12))])
    k = np.concatenate([points(rng, n), np.pi*np.array(list(itertools.product((0, 1), repeat=4)))+1e-7]); v = f(k); o = np.argsort(v)[:12]; k, v = k[o], v[o]
    for j in range(it): q = k+rng.normal(size=k.shape)*10.**-rng.uniform(.3, 4, (len(k), 1)); w = f(q); b = w < v; k[b], v[b] = q[b], w[b]
    return v.min(), k[v.argmin()]
def job(i):
    rng = np.random.default_rng(100+i); e = I4 if i == 0 else np.diag([1.3, .7, 1.1, .9]) if i == 1 else random_e(rng, .25); S = Sym(e); out = []
    for eps in 10.**-np.arange(1, 5.1, .5): l, k = lam(S, eps**2, rng); out.append((eps, 6*eps**2/l, k))
    return i, np.linalg.cond(e), c2(e, rng), out
if __name__ == '__main__':
    with mp.Pool(6) as p:
        for i, c, C2, out in p.imap(job, range(int(sys.argv[1]) if len(sys.argv) > 1 else 6)):
            print(f'репер {i}, обусловленность {c:.1f}, C2 = {C2:.1f}')
            for eps, q, k in out: print(f'   eps {eps:.1e}: q = {q:.3g} при k = {np.round(k, 2).tolist()}', flush=True)
