"""Строение точных записей на двух уровнях, которые зависят от одной координаты."""
from small_cell import *
np.set_printoptions(precision=4, suppress=True, linewidth=170)
def rots(w): K = np.einsum('...p,pab->...ab', w, GEN); return np.linalg.solve(I4-K/2, I4+K/2)
if __name__ == '__main__':
    n = 0
    for sd in range(24):
        for fr, c in ((1, .3), (2, 1.)):
            shape = (1, 1, 1, 4); rng = np.random.default_rng([sd, fr, int(100*c), 2, 23]); e = random_e(np.random.default_rng(100+fr), .25); s = Sys(shape, e, c, 2); amp = rng.uniform(.1, 1.2)
            v = np.concatenate([.1*rng.normal(size=16), amp*c*rng.normal(size=96)]); v, f = solve(s, v, 150)
            if f > 1e-16: continue
            U = rots(v[16:].reshape(4, 4, 6)); w = v[16:].reshape(4, 4, 6); nul = int((np.linalg.svd(s.jac(v), compute_uv=False) < 1e-6).sum()); T1 = s.tor(shape, 1); sh, yc, wc = coarse(T1.X, T1.nb, shape, v[None, :16].reshape(1, 4, 4), w[None])
            print(f'репер {fr} размах {c} старт {sd} остаток {np.sqrt(f):.1e} ядро {nul}; |K_r(x)|, строки x = 0..3:'); print(np.linalg.norm(w, axis=2)); print(' старший |K_r(x)|', np.linalg.norm(wc[0], axis=2).tolist()); print(' U_r(1)U_r(3)-1:', [round(float(abs(U[1, r]@U[3, r]-I4).max()), 4) for r in range(4)], 'коммутаторы поперечных при x=1:', [round(float(abs(U[1, a]@U[1, b]-U[1, b]@U[1, a]).max()), 4) for a in range(3) for b in range(a)], 'y', f'{abs(v[:16]).max():.0e}', flush=True); n += 1
        if n >= 5: break
