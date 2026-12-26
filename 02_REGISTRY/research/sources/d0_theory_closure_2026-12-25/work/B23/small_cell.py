"""Точный счёт: малые ячейки, старший уровень (.., 2). Две и три записи подряд. Много стартов."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
def go(a):
    shape, lv, fr, c, seed = a; rng = np.random.default_rng([seed, fr, int(100*c), lv, 23]); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25)
    s = Sys(shape, e, c, lv); amp = rng.uniform(.1, 1.2); v = np.concatenate([.1*rng.normal(size=4*s.N), amp*c*rng.normal(size=24*s.N)]); v, f = solve(s, v, 150); return a, np.sqrt(f), float(abs(v).max())
if __name__ == '__main__':
    shape = tuple(map(int, sys.argv[1].split(','))); lv = int(sys.argv[2]); n = int(sys.argv[3]); J = [(shape, lv, fr, c, s) for fr in (0, 1, 2) for c in (.1, .3, 1.) for s in range(n)]
    FR = tuple(map(int, sys.argv[4].split(','))) if len(sys.argv) > 4 else (0, 1, 2); J = [j for j in J if j[2] in FR]; R = []
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(go, J): R.append(r); print('.' if r[1] > 1e-7 else 'ТОЧНО %s %.1e %.2f' % (r[0], r[1], r[2]), file=sys.stderr, flush=True)
    for fr in FR:
        for c in (.1, .3, 1.):
            q = sorted([(r[1], r[2]) for r in R if r[0][2] == fr and r[0][3] == c and np.isfinite(r[1])]); ok = [x for x in q if x[0] < 1e-7]; print(shape, 'уровней', lv, 'репер', fr, 'размах', c, '| точных', len(ok), 'из', n, '| наименьшие остатки на размах', [f'{x[0]/c:.2g}' for x in q[:3]], '| буква', round(q[0][1], 2), flush=True)
