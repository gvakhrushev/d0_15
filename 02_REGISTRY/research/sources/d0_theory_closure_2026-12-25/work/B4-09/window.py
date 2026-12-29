# -*- coding: utf-8 -*-
"""К GAUGE_RU.md. axes: плоская метрика, волны вдоль световых осей сетки до и после линейной замены имён.
frame: симметричный репер убирает дрожание рамок из levels.py."""
import sys, itertools
import numpy as np
from review_b9 import ETA
from two_scales import matrix
from levels import Frames

def axes():
    L = [l for l in itertools.product((-1, 0, 1), repeat=4) if any(l) and next(x for x in l if x) > 0]; rng = np.random.default_rng(5)
    A = np.eye(4) + .12 * rng.normal(size=(4, 4))
    for name, E in (('обычные имена', np.eye(4)), ('после линейной замены', A)):
        gi = np.linalg.inv(E.T @ ETA @ E); q = np.array([np.array(l) @ gi @ np.array(l) for l in L]); null = [l for l in L if abs(np.array(l) @ ETA @ np.array(l)) < 1e-12]
        print(f'   {name}: осей {len(L)}, световых {int((abs(q) < 1e-9).sum())}, наименьшее |g^-1(l,l)| {abs(q).min():.1e}')
        for l in null[:2]:
            out = []
            for i in range(5):
                s = np.linalg.svd(matrix(E, 1.7 / 2**i * np.array(l, float)))[1]; out.append(int((s < 1e-9).sum()))
            print(f'      ось {l}: число решений на пяти уровнях подряд {out}, из них имён и рамок 10')

class Fixed(Frames):
    """Та же запись после поворота рамки к симметричному реперу: g = e^T eta e, e = (eta g)^(1/2)."""
    def U(s, p):
        t = s.th(p); U = np.zeros(p.shape + (4,)); U[..., 0, 0] = U[..., 3, 3] = 1; U[..., 1, 1] = U[..., 2, 2] = np.cos(t); U[..., 1, 2] = np.sin(t); U[..., 2, 1] = -np.sin(t); return U
    def e(s, p):
        E = super().e(p); g = np.swapaxes(E, -1, -2) @ ETA @ E; w, V = np.linalg.eig(ETA @ g); return (V * np.sqrt(w)[..., None, :] @ np.linalg.inv(V)).real
def frame():
    rng = np.random.default_rng(0)
    for J in (6, 8, 10):
        F, G = Frames(J), Fixed(J); h = F.h; m = int(2**(J / 2)); x = rng.integers(-2**J, 2**J, (4000, 4)) * h; x[:, 3] = rng.integers(-m, m + 1, 4000) * h
        d = lambda A: max(abs(A.e(x + h * np.eye(4)[r]) - A.e(x)).max() / h for r in range(4))
        print(f'   J = {J}: наибольшая разность репера до {d(F):.1f}, после {d(G):.0e}; отличие от поворота U e {abs(G.e(x) - G.U(x) @ F.e(x)).max():.0e}')
if __name__ == '__main__': globals()[sys.argv[1]]()
