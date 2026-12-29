"""Поиск записи с большим поворотом, точной на трёх уровнях подряд. Постоянный репер, повторяющаяся ячейка.
Неизвестные: буквы мелкого уровня. Старые буквы: K из произведения двух поворотов, Y удвоенное. На старшем уровне задан размах c."""
import os, sys, time
import numpy as np
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
np.seterr(all='ignore'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
from concurrent.futures import ProcessPoolExecutor
PR = np.array([[GEN[p][a, b] for p in range(6)] for a, b in PAIRS])  # K_ab на парах -> 6 чисел
PI = np.linalg.inv(PR)
def coarse(fine, nb, shape, y, w):
    """y, w: (C, N, ...). Возвращает буквы вдвое более крупной сетки."""
    K = np.einsum('cnrp,pab->cnrab', w, GEN); R = np.linalg.solve(I4-K/2, I4+K/2)
    P = np.stack([R[:, :, r]@R[:, nb[r, 1]][:, :, r] for r in range(4)], 2)
    X = fine; new = [max(1, s//2) for s in shape]; keep = [i for i, x in enumerate(X) if all(x[a] % 2 == 0 and x[a] < 2*new[a] for a in range(4))]
    P = P[:, keep]; Kc = 2*np.linalg.solve(P+I4, P-I4)
    v = np.stack([Kc[..., a, b] for a, b in PAIRS], -1)@PI.T
    return tuple(new), 2*y[:, keep], v
class Sys:
    def __init__(s, shape, e, c, levels=3):
        s.shape, s.e, s.c, s.levels = shape, e, c, levels; s.N = int(np.prod(shape)); s.cache = {}
    def tor(s, shape, C):
        k = (shape, C)
        if k not in s.cache: s.cache[k] = Torus(shape, C)
        return s.cache[k]
    def res(s, v):
        """v: (C, 28N)."""
        C = len(v); shape = s.shape; y = v[:, :4*s.N].reshape(C, s.N, 4); w = v[:, 4*s.N:].reshape(C, s.N, 4, 6); out_ = []
        for L in range(s.levels):
            T1, G = s.tor(shape, 1), s.tor(shape, C); n = T1.N
            g = G.grad(np.broadcast_to(s.e, (C*n, 4, 4)), np.zeros(C*n), y.reshape(-1, 4), w.reshape(-1, 4, 6))[1:]
            out_.append(np.concatenate([a.reshape(C, -1) for a in g], 1))
            if L < s.levels-1: shape, y, w = coarse(T1.X, T1.nb, shape, y, w)
        s.top = np.sqrt((w.real**2).sum((2, 3)).max(1)); m = (w**2).sum((1, 2, 3))/w.shape[1]
        return np.concatenate(out_+[(m-s.c**2)[:, None]/max(s.c, 1e-9)], 1)
    def jac(s, v, chunk=128):
        n = len(v); J = []
        for i in range(0, n, chunk):
            m = min(chunk, n-i); V = np.repeat(v[None], m, 0).astype(complex); V[np.arange(m), i+np.arange(m)] += 1e-30j; J.append(s.res(V).imag/1e-30)
        return np.concatenate(J).T
def solve(S, v, it=60):
    mu = 1e-2; r = S.res(v[None])[0]; f = r@r
    for k in range(it):
        J = S.jac(v); A = J.T@J; b = J.T@r; ok = False
        for _ in range(8):
            d = np.linalg.solve(A+mu*np.eye(len(A)), -b); r2 = S.res((v+d)[None])[0]; f2 = r2@r2
            if np.isfinite(f2) and f2 < f: ok = True; break
            mu *= 5
        if not ok: break
        done = (f-f2) < 1e-5*f; v, r, f = v+d, r2, f2; mu = max(mu/5, 1e-12)
        if f < 1e-22 or (done and k > 12): break
    return v, f
def job(a):
    shape, levels, fr, c, seed = a; rng = np.random.default_rng([seed, fr, int(100*c)]); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25)
    S = Sys(shape, e, c, levels); t = time.time(); v = np.concatenate([.1*rng.normal(size=4*S.N), .5*c*rng.normal(size=24*S.N)/2]); v, f = solve(S, v)
    S.res(v[None]); return shape, levels, fr, c, seed, np.sqrt(f), float(S.top[0]), float(abs(v).max()), time.time()-t
if __name__ == '__main__':
    print('ячейка | уровней | репер | заданный размах | старт | остаток | поворот старшего уровня | наибольшая буква | с', flush=True)
    J = [((1, 1, 2, 2), 1, fr, c, s) for fr in (0, 1) for c in (.3, 1., 2.) for s in range(3)]+[((1, 1, 4, 4), 2, fr, c, s) for fr in (0, 1) for c in (.3, 1., 2.) for s in range(4)]
    if len(sys.argv) > 1: J = [((1, 1, 8, 8), 3, fr, c, s) for c in (1., 2., .3) for fr in (0, 1) for s in range(2)]
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(job, J): print(*[f'{x:.3g}' if isinstance(x, float) else x for x in r], sep=' | ', flush=True)
