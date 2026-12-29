"""Четыре координаты, запись без кривизны: U_r(x) = V(x)^-1 V(x+r). Проверка точного семейства V(x+2r) = V(x) и поиск других."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import least_squares
A6 = np.linalg.inv(np.array([[GEN[p][a, b] for p in range(6)] for a, b in PAIRS]))
def rot(w): K = np.einsum('...p,pab->...ab', w, GEN); return np.linalg.solve(I4-K/2, I4+K/2)
def letters(G, V):
    Vi = np.linalg.inv(V); R = np.stack([Vi@V[G.nb[r, 1]] for r in range(4)], 1); K = 2*np.linalg.solve(R+I4, R-I4); return np.stack([K[..., a, b] for a, b in PAIRS], -1)@A6.T
def rows(G, e, V): g = G.grad(np.broadcast_to(e, (G.N, 4, 4)), np.zeros(G.N), np.zeros((G.N, 4)), letters(G, V)); return g[1:]
def cell2(rng, amp, shape):
    q = rot(amp*rng.normal(size=(2, 2, 2, 2, 6))); X = np.array(list(itertools.product(*map(range, shape)))) % 2; return q[tuple(X.T)]
def search(a):
    shape, seed, amp = a; rng = np.random.default_rng([seed, int(100*amp), 28]); e = random_e(np.random.default_rng(100+seed % 3), .25) if seed % 3 else I4.copy(); G = Torus(shape)
    f = lambda z: np.nan_to_num(np.concatenate([q.ravel() for q in rows(G, e, rot(z.reshape(-1, 6)))]), nan=1e3, posinf=1e3, neginf=-1e3)
    s = least_squares(f, amp*rng.normal(size=6*G.N), method='trf', max_nfev=60, xtol=1e-14, ftol=1e-14, gtol=1e-14); V = rot(s.x.reshape(-1, 6)); d = max(abs(np.linalg.inv(V)@V[G.nb[r, 1]][G.nb[r, 1]]-I4).max() for r in range(4)); big = max(abs(np.linalg.inv(V)@V[G.nb[r, 1]]-I4).max() for r in range(4))
    return shape, seed, amp, np.linalg.norm(s.fun), d, big
if __name__ == '__main__':
    rng = np.random.default_rng(0)
    for amp in (.1, .5, 1.5):
        e = random_e(rng, .25); G = Torus((2, 2, 4, 2)); g = rows(G, e, cell2(rng, amp, (2, 2, 4, 2))); V = rot(amp*rng.normal(size=(G.N, 6))); h = rows(G, e, V); print('размах', amp, '| 16 любых поворотов, период 2: наибольшие строки e, Phi, y, K', [f'{abs(q).max():.0e}' for q in g], '| отрицательный контроль, V без периода', [f'{abs(q).max():.0e}' for q in h], flush=True)
    SH = ((1, 1, 1, 3), (1, 1, 1, 4), (1, 1, 3, 3), (1, 1, 4, 4)); J = [(sh, s, a) for sh in SH for a in (.3, 1.) for s in range(9 if sh != SH[3] else 3)]
    with ProcessPoolExecutor(3) as ex:
        R = []
        for r in ex.map(search, J): R.append(r); print(r[0], r[1], r[2], f'остаток {r[3]:.1e}, V(x+2)-V(x) {r[4]:.1e}, наибольший поворот {r[5]:.1e}', flush=True)
    for sh in SH:
        q = [r for r in R if r[0] == sh]; ok = [r for r in q if r[3] < 1e-8]; print(sh, 'стартов', len(q), 'точных', len(ok), '| из них без поворота', sum(r[5] < 1e-5 for r in ok), '| период 2', sum(r[4] < 1e-5 <= r[5] for r in ok), '| другие', [(r[1], r[2], f'{r[4]:.2g}') for r in ok if r[4] >= 1e-5], flush=True)
