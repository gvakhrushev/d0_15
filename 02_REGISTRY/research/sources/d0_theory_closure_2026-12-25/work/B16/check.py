#!/usr/bin/env python3
"""B16. Оценка отброшенных членов: сырые строки минус линейная часть, делённые на |z|^2; строка репера минус линейная и квадратичная, на |z|^3.
Точный счёт на торе берётся из ../B14/lat.py. Нужен numpy, меньше минуты. Запуск: python3 -B check.py"""
import os, sys
import numpy as np
np.seterr(all='ignore'); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
rng = np.random.default_rng(16); G = Torus((3, 3, 3, 3)); N = G.N
def rows(e, y, w): g = G.grad(e, np.zeros(N, np.result_type(y, w)), y, w)[1:]; return g[0].reshape(N, -1), np.concatenate([g[1][:, None], g[2], g[3].reshape(N, -1)], 1)
print('размах z | строки связи, y и мерки: остаток/|z|^2 | строка репера: остаток/|z|^3 | наибольшее (1-K/2)^-1')
for amp in (.001, .01, .1, .3, 1.):
    a = b = c = 0.
    for _ in range(12):
        e0 = random_e(rng, .25); e = np.broadcast_to(e0, (N, 4, 4)); y, w = [amp*rng.uniform(-1, 1, s) for s in ((N, 4), (N, 4, 6))]
        K = np.einsum('nrp,pab->nrab', w, GEN); q = max(np.linalg.norm(np.linalg.inv(I4-s*K/2), 2, (-2, -1)).max() for s in (1, -1))
        z = max(np.sqrt((w**2).sum((1, 2))+(y**2).sum(1)).max(), 1e-300); t = 1e-30
        E1, L1 = [v.imag/t for v in rows(e+0j, 1j*t*y, 1j*t*w)]; E, L = rows(e, y, w); d = 1e-3
        Ep, Em = rows(e, d/amp*y, d/amp*w)[0], rows(e, -d/amp*y, -d/amp*w)[0]; E2 = (Ep+Em)/2*(amp/d)**2
        a = max(a, abs(L-L1).max()/z**2); b = max(b, abs(E-E1-E2).max()/z**3); c = max(c, q)
    print(f'{amp:7.3f}  | {a:.3f} | {b:.3f} | {c:.1f}')
