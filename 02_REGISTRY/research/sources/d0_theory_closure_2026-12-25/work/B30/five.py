"""Пять стартов B29 с размахом 1, которые не дошли: до 130 шагов, запись сохраняется, печать состояния поворотов."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
from member import out_of
def go(a):
    fr, c, seed = a; shape = (2, 2, 4, 4); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25); rng = np.random.default_rng([seed, fr, int(100*c), 29]); s = Sys(shape, e, c, 2); P = f'{sys.argv[1]}/five_{fr}_{seed}.npy'
    v = np.concatenate([.05*rng.normal(size=4*s.N), .5*c*rng.normal(size=24*s.N)]); r = s.res(v[None])[0]; f = r@r; mu = 1e-2
    for k in range(130):
        J = s.jac(v, 64); A = J.T@J; b = J.T@r; ok = False
        for _ in range(8):
            d = np.linalg.solve(A+mu*np.eye(len(A)), -b); r2 = s.res((v+d)[None])[0]; f2 = r2@r2
            if np.isfinite(f2) and f2 < f: ok = True; break
            mu *= 5
        if not ok: break
        v, r, f = v+d, r2, f2; mu = max(mu/5, 1e-12); np.save(P, v)
        if k % 5 == 0: print(a, 'шаг', k, f'остаток {np.sqrt(f):.2e} буква {abs(v).max():.1f}', file=sys.stderr, flush=True)
        if f < 1e-20: break
    K = np.einsum('nrp,pab->nrab', v[4*s.N:].reshape(s.N, 4, 6), GEN); q = np.array([[min(abs(np.linalg.eigvals(I4-g*K[i, j]/2)).min() for g in (1, -1)) for j in range(4)] for i in range(s.N)]); big = abs(K).max((2, 3)); return a, k+1, np.sqrt(f), abs(v).max(), out_of(s, v), int((big > 8).sum()), float(q.min()), float(np.linalg.cond(np.linalg.solve(I4-K/2, I4+K/2)).max())
if __name__ == '__main__':
    with ProcessPoolExecutor(5) as ex:
        for f in [ex.submit(go, a) for a in ((0, 1., 0), (1, 1., 0), (2, 1., 0), (0, 1., 1), (2, 1., 1))]:
            r = f.result(); print(r[0], 'шагов', r[1], f'остаток {r[2]:.2e} буква {r[3]:.2f} | вне семейства: чередование {r[4][0]:.1e} период {r[4][1]:.1e} y {r[4][2]:.1e} старшая {r[4][3]:.2f} | рёбер с буквой больше 8: {r[5]} | наименьшее |1 +- K/2| {r[6]:.1e} | обусловленность поворота {r[7]:.1e}', flush=True)
