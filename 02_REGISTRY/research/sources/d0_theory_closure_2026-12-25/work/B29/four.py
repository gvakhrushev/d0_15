"""Два уровня, ячейка 2x2x4x4, 1792 неизвестных. Смотрим, гасится ли старший уровень ещё одним уровнем старше."""
import os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
def go(a):
    fr, c, seed = a; t0 = time.time(); shape = (2, 2, 4, 4); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25); rng = np.random.default_rng([seed, fr, int(100*c), 29]); s = Sys(shape, e, c, 2)
    v = np.concatenate([.05*rng.normal(size=4*s.N), .5*c*rng.normal(size=24*s.N)]); r = s.res(v[None])[0]; f = r@r; mu = 1e-2
    for k in range(40):
        J = s.jac(v, 64); A = J.T@J; b = J.T@r; ok = False
        for _ in range(8):
            d = np.linalg.solve(A+mu*np.eye(len(A)), -b); r2 = s.res((v+d)[None])[0]; f2 = r2@r2
            if np.isfinite(f2) and f2 < f: ok = True; break
            mu *= 5
        if not ok: break
        v, r, f = v+d, r2, f2; mu = max(mu/5, 1e-12); print(a, 'шаг', k, f'остаток {np.sqrt(f):.2e}, {time.time()-t0:.0f} с', file=sys.stderr, flush=True)
        if f < 1e-20: break
    n = s.N; T1 = s.tor(shape, 1); sh, y, w = coarse(T1.X, T1.nb, shape, v[None, :4*n].reshape(1, n, 4), v[None, 4*n:].reshape(1, n, 4, 6)); T2 = s.tor(sh, 1); K = np.einsum('nrp,pab->nrab', w[0], GEN); U = np.linalg.solve(I4-K/2, I4+K/2)
    old = max(abs(U[:, r]@U[T2.nb[r, 1]][:, r]-I4).max() for r in range(4)); return a, np.sqrt(f), abs(v).max(), abs(w).max(), old, [round(float(abs(w[0][:, r]).max()), 4) for r in range(4)], abs(y).max(), time.time()-t0
if __name__ == '__main__':
    print('репер, размах, старт | остаток | наибольшая буква | старший уровень | ещё уровнем старше | по осям | y | с', flush=True)
    with ProcessPoolExecutor(6) as ex:
        for f in [ex.submit(go, a) for a in [(fr, c, s) for s in range(2) for c in (.3, 1.) for fr in (0, 1, 2)]]:
            r = f.result(); print(r[0], '|', ' | '.join(f'{x:.2e}' if isinstance(x, float) else str(x) for x in r[1:]), flush=True)
