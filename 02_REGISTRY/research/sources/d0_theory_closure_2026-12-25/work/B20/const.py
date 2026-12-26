"""Постоянная запись (ячейка из одного узла): есть ли ненулевые точные решения. 28 чисел, 45 строк."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
def go(a):
    fr, i = a; rng = np.random.default_rng([fr, i, 5]); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25); s = Sys((1, 1, 1, 1), e, 1., 1); F = s.res; s.res = lambda v: F(v)[:, :-1]
    v = rng.uniform(.1, 3)*rng.normal(size=28); v, f = solve(s, v, 200); return fr, np.sqrt(f), abs(v).max()
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(go, [(fr, i) for fr in range(6) for i in range(60)], chunksize=10))
    for fr in range(6):
        r = [x for x in R if x[0] == fr]; ok = [x for x in r if x[1] < 1e-8]; print(f'репер {fr}: стартов {len(r)}, сошлось {len(ok)}, из них не нулевых (буква > 1e-4): {sum(x[2] > 1e-4 for x in ok)}, наименьший остаток среди прочих {min([x[1] for x in r if x[1] >= 1e-8], default=0):.2g}', flush=True)
