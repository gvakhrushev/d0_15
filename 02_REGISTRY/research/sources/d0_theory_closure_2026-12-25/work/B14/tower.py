"""Точные решения всех строк при постоянном случайном репере: какой поворот они дают на старом ребре (произведение двух новых)."""
import sys, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from search import *
def old(G, w):
    K = np.einsum('nrp,pab->nrab', w, GEN); R = np.linalg.solve(I4-K/2, I4+K/2); z = [G.nb[r, 1] for r in range(4)]
    P = np.array([[R[n, r]@R[z[r][n], r]-I4 for r in range(4)] for n in range(G.N)]); return abs(P).max(), abs(R-I4).max()
def go(a):
    shape, seed, amp = a; rng = np.random.default_rng(seed); G = Torus(shape); e0 = random_e(rng, .25); F, J, up = setup(G, e0, False)
    try: s = least_squares(F, amp*rng.normal(size=28*G.N), J, max_nfev=60 if G.N > 4 else 150, xtol=1e-15, ftol=1e-15, gtol=1e-15)
    except Exception: return None
    e, f, y, w = up(s.x); return seed, amp, np.sqrt(2*s.cost), abs(w).max(), abs(y).max(), *old(G, w)
if __name__ == '__main__':
    shape = tuple(map(int, sys.argv[1].split(','))); n = int(sys.argv[2]); t = time.time()
    with ProcessPoolExecutor(8) as p: R = [r for r in p.map(go, [(shape, i, (.1, .3, 1.)[i % 3]) for i in range(n)]) if r]
    ok = [r for r in R if r[2] < 1e-8 and r[3] < 1e3]
    print(shape, f'запусков {len(R)}, сошлось {len(ok)}, поворот на новом ребре больше 0,1 у {sum(r[6] > .1 for r in ok)}, на старом ребре больше 1e-6 у {sum(r[5] > 1e-6 for r in ok)}; {time.time()-t:.0f} с', flush=True)
    for r in sorted(ok, key=lambda r: -r[5])[:4]: print('   зерно %d размах %.1f невязка %.0e max K %.2f max Y %.2f старое ребро %.1e новое %.2f' % r)
