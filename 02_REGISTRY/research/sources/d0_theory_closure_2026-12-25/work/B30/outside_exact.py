"""Точная запись двух уровней вне семейства B29. Оси r, s, a, b; N сохраняет строки b^r и b^s.
Мелкий уровень: U_r(x) = exp(sigma(x_r) (-1)^(x_a+x_b) g(x_s) N), sigma = + + - -; остальные повороты 1. g любая."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
from scipy.linalg import expm
def let(U): K = 2*np.linalg.solve(U+I4, U-I4); return np.array([K[a, b] for a, b in PAIRS])@PI.T
def gen(e, a, b): v = e[:, a]; w = e[:, b]; m = (np.outer(v, w)-np.outer(w, v))@ETA; return m/np.sqrt(abs(np.linalg.eigvals(m)**2).max())
def rows(T, e, w): return [abs(q).max() for q in T.grad(np.broadcast_to(e, (T.N, 4, 4)), np.zeros(T.N), np.zeros((T.N, 4)), w)[1:]]
if __name__ == '__main__':
    rng = np.random.default_rng(30)
    for r, s, a, b in ((2, 3, 0, 1), (0, 1, 2, 3), (3, 0, 1, 2)):
        for size in (.3, 1., 2.):
            e = random_e(rng, .25); B = np.linalg.inv(e); N = gen(e, a, b); shape = [1]*4; shape[r], shape[s], shape[a], shape[b] = 4, 10, 2, 2; T = Torus(tuple(shape)); g = size*rng.uniform(-1, 1, size=10)
            def rec(sig, alt=3, M=N):
                w = np.zeros((T.N, 4, 6))
                for i, x in enumerate(T.X): w[i, r] = let(expm(sig[x[r]]*(-1)**(x[a]*(alt > 0)+x[b]*(alt > 1))*g[x[s]]*M))
                return w
            w = rec((1, 1, -1, -1)); sh, y, wc = coarse(T.X, T.nb, tuple(shape), np.zeros((1, T.N, 4)), w[None]); C = Torus(sh); U = np.linalg.solve(I4-np.einsum('nrp,pab->nrab', wc[0], GEN)/2, I4+np.einsum('nrp,pab->nrab', wc[0], GEN)/2)
            f = lambda q: ' '.join(f'{z:.0e}' for z in q); print(f'оси {r, s, a, b} размах {size} b^rN, b^sN {abs(B[[r, s]]@N).max():.0e} | мелкий: {f(rows(T, e, w))} | старший, ячейка {sh}: {f(rows(C, e, wc[0]))}, буква {abs(wc).max():.2f}, период 2 по оси s нарушен на {abs(U[C.nb[s, 1][C.nb[s, 1]]]-U).max():.1e}, ещё уровнем старше {abs(U[:, r]@U[C.nb[r, 1]][:, r]-I4).max():.0e} | контроль: без чередования по b {f(rows(T, e, rec((1, 1, -1, -1), 1)))}; |sigma| разные {f(rows(T, e, rec((1, .5, -1, -.5))))}; другая N {f(rows(T, e, rec((1, 1, -1, -1), 3, gen(e, a, r))))}', flush=True)
