"""Первый порядок: какие волны старшего уровня точны и собираются из точных мелких волн, и какие из них вне семейства."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B15')); from sym import *
np.seterr(all='ignore'); from collections import defaultdict; from concurrent.futures import ProcessPoolExecutor
val = {'0': 0., 'p': np.pi, 'h': np.pi/2, 'a': .7, '-a': -.7, 'b': 1.9}
def ker(M, tol=1e-9): u, s, V = np.linalg.svd(M); r = int((s > tol*max(1, s[0])).sum()); return V[r:].conj().T
MEMO = {}
def one(a):
    fr, m = a
    if fr not in MEMO: MEMO[fr] = Sym(I4 if fr == 0 else random_e(np.random.default_rng(100+fr), .25))
    S = MEMO[fr]; k = np.array([val[q] for q in m]); C = []
    for n in itertools.product((0, 1), repeat=4):
        q = k/2+np.pi*np.array(n); Z = ker(S.raw(q)); D = np.concatenate([np.repeat(1+np.exp(1j*q), 6), 2*np.ones(4)]); C.append(D[:, None]*Z)
    C = np.concatenate(C, 1); u, s, V = np.linalg.svd(C, full_matrices=False) if C.shape[1] else (np.zeros((28, 0)), np.zeros(0), 0); B = u[:, s > 1e-9]; own = ker(S.raw(k)).shape[1]
    X = B@ker(S.raw(k)@B) if B.shape[1] else B; F = np.zeros(28)
    if all(q in '0p' for q in m): F[:24] = np.repeat([q == 'p' for q in m], 6)
    return m, own, B.shape[1], X.shape[1], int((np.linalg.svd(X*(1-F)[:, None], compute_uv=False) > 1e-7).sum()) if X.shape[1] else 0
if __name__ == '__main__':
    for fr in (1, 0, 2):
        J = [(fr, m) for m in itertools.product(val, repeat=4) if (fr == 1 and m.count('b') < 2) or (fr != 1 and sum(q in '0p' for q in m) >= 2)]
        with ProcessPoolExecutor(2) as ex: R = list(ex.map(one, J, chunksize=20))
        print('репер', fr, 'наборов', len(R), '| ядро старшего не нуль', sum(r[1] > 0 for r in R), '| из них собираются', sum(r[3] > 0 for r in R), '| вне семейства', [r for r in R if r[4]][:40], flush=True); print('   собираются:', sorted({(tuple(r[0]), r[3]) for r in R if r[3]})[:20], flush=True)
