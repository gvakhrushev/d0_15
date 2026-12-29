"""Одна координата и две: точные записи двух уровней на разных ячейках. Лежит ли старший уровень в семействе B29."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
def out_of(s, v):
    n = s.N; T1 = s.tor(s.shape, 1); sh, y, w = coarse(T1.X, T1.nb, s.shape, v[None, :4*n].reshape(1, n, 4), v[None, 4*n:].reshape(1, n, 4, 6)); T2 = s.tor(sh, 1); K = np.einsum('nrp,pab->nrab', w[0], GEN); U = np.linalg.solve(I4-K/2, I4+K/2)
    alt = max(abs(U[:, r]@U[T2.nb[r, 1]][:, r]-I4).max() for r in range(4)); per = max(abs(U[T2.nb[t, 1]][T2.nb[t, 1]]-U).max() if False else abs(U[T2.nb[t, 1][T2.nb[t, 1]]]-U).max() for t in range(4)); return alt, per, abs(y).max(), abs(w).max()
def go(a):
    shape, fr, c, sd = a; e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25); rng = np.random.default_rng([sd, fr, int(100*c), *shape, 30]); s = Sys(shape, e, c, 2); amp = rng.uniform(.1, 1.2); v = np.concatenate([.1*rng.normal(size=4*s.N), amp*c*rng.normal(size=24*s.N)]); v, f = solve(s, v, 120); return a, np.sqrt(f), abs(v).max(), out_of(s, v)
if __name__ == '__main__':
    J = [(shape, fr, c, sd) for shape, m in (((1, 1, 1, 6), 8), ((1, 1, 1, 4), 6), ((1, 1, 1, 8), 5), ((1, 1, 4, 4), 1)) for sd in range(m) for fr in (0, 1, 2) for c in (.1, .3, 1.)]; R = []
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go, J):
            R.append(r); print(r[0], f'остаток {r[1]:.1e} буква {r[2]:.2f} | старший: чередование {r[3][0]:.1e} период {r[3][1]:.1e} y {r[3][2]:.1e} буква {r[3][3]:.2f}', flush=True)
    for shape in sorted({r[0][0] for r in R}):
        q = [r for r in R if r[0][0] == shape]; ok = [r for r in q if r[1] < 1e-7]; print(shape, 'стартов', len(q), 'точных', len(ok), '| вне семейства', sum(max(r[3][:3]) > 1e-5 for r in ok), flush=True)
