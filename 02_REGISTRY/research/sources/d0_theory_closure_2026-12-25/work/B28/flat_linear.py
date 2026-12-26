"""Малые записи без кривизны: волна V = 1 + v exp(ikx), K_r = (exp(ik_r) - 1) v, y = 0. Сколько v проходят все строки при каждом наборе частот."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B15')); from sym import *
from collections import Counter
val = {'0': 0., 'p': np.pi, 'a': .7, 'b': 1.9, 'c': -2.4, 'd': 1.1}
if __name__ == '__main__':
    for fr in range(4):
        S = Sym(I4 if fr == 0 else random_e(np.random.default_rng(100+fr), .25)); C = Counter()
        for m in itertools.product('0pabcd', repeat=4):
            if any(m.count(q) > 1 for q in 'abcd'): continue
            k = np.array([val[q] for q in m]); W = np.concatenate([np.concatenate([(np.exp(1j*q)-1)*np.eye(6) for q in k]), np.zeros((4, 6))]); s = np.linalg.svd(S.raw(k)@W, compute_uv=False); dim = 6-int((s > 1e-9).sum())
            C[(sum(q not in '0p' for q in m), m.count('0'), dim)] += 1
        print('репер', fr, '| (частот не 0 и не pi, нулевых частот, размерность v): наборов'); print('  ', sorted((k, n) for k, n in C.items() if k[2] and k[0]), '| без волн:', sorted(k[:2] for k in C if not k[2]), '| только 0 и pi:', sorted((k, n) for k, n in C.items() if not k[0]), flush=True)
    # пара (pi/2, pi/2, pi, pi) и равные частоты
        for nm, k in (('(q,-q,pi,pi)', (.7, -.7, np.pi, np.pi)), ('(pi/2,pi/2,pi,pi)', (np.pi/2, np.pi/2, np.pi, np.pi)), ('(pi/2,pi,pi,pi)', (np.pi/2, np.pi, np.pi, np.pi)), ('(pi/2,pi/2,pi/2,pi)', (np.pi/2,)*3+(np.pi,))):
            k = np.array(k); W = np.concatenate([np.concatenate([(np.exp(1j*q)-1)*np.eye(6) for q in k]), np.zeros((4, 6))]); print('    ', nm, 'размерность', 6-int((np.linalg.svd(S.raw(k)@W, compute_uv=False) > 1e-9).sum()))
