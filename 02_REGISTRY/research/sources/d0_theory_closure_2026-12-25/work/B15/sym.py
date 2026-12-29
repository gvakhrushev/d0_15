"""Символ всех 45 строк Строится прямо с точных петель комплексным шагом: M(k) = сумма ядра по сдвигам."""
import os, sys, itertools, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, '..', 'B14'))
from lat import *
class Sym:
    """Линейная часть строк (e 16, Phi 1, y 4, K 24) по (K 24, Y 4) при постоянном репере, шаг 1. Радиус ядра не больше 2, тор 5^4."""
    def __init__(s, e):
        G = Torus((5,)*4); N = G.N; E = np.broadcast_to(e+0j, (N, 4, 4)); s.X = (G.X+2) % 5-2; s.M = np.zeros((N, 45, 28)); s.G = G
        for c in range(28):
            w = np.zeros((N, 24), complex); y = np.zeros((N, 4), complex)
            if c < 24: w[0, c] = 1e-30j
            else: y[0, c-24] = 1e-30j
            g = G.grad(E, np.zeros(N, complex), y, w.reshape(N, 4, 6)); s.M[:, :, c] = np.concatenate([g[1].reshape(N, 16), g[2][:, None], g[3], g[4].reshape(N, 24)], 1).imag/1e-30
        keep = abs(s.M).max((1, 2)) > 1e-14; s.X, s.M = s.X[keep], s.M[keep]
    def raw(s, k): return np.einsum('...n,nij->...ij', np.exp(-1j*np.asarray(k)@s.X.T), s.M)
