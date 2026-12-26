"""Пила вдоль своей оси: K_r(x) = (-1)^{x_r} A_r(остальные координаты). Репер постоянный, Phi и y нулевые."""
import numpy as np
from lat import *
rng = np.random.default_rng(4); G = Torus((4, 2, 2, 2)); N = G.N; X = G.X
for amp in (.01, .3, 1., 5.):
    for name in ('одна ось', 'одна ось, размах зависит от других мест', 'все четыре оси', 'отрицательный контроль: знак не меняется'):
        w = np.zeros((N, 4, 6)); e = random_e(rng, .25)
        for r in (range(4) if name.startswith('все') else (0,)):
            A = rng.normal(size=(4, 2, 2, 2, 6)); q = X.copy(); q[:, r] = 0
            A = A[tuple(q.T)] if 'зависит' in name else np.broadcast_to(A[0, 0, 0, 0], (N, 6)); w[:, r] = amp*A*(1. if 'контроль' in name else (-1.)**X[:, [r]])
        g = G.grad(np.broadcast_to(e, (N, 4, 4)), np.zeros(N), np.zeros((N, 4)), w); print(f'   размах {amp}: {name}: наибольшая строка {max(abs(v).max() for v in g[1:]):.0e}')
