"""Случайные частоты и сила квадратичных членов C2 (подъёмом, оценка снизу)."""
import numpy as np
from sym import *
np.seterr(all='ignore')
def points(rng, n):
    k = rng.uniform(-np.pi, np.pi, (n, 4)); m = rng.integers(0, 16, n); near = ((m[:, None] >> np.arange(4)) & 1) == 1; return np.where(near, np.pi+rng.normal(size=k.shape)*10.**-rng.uniform(0, 4, (n, 1)), k)
def c2(e, rng, delta=1e-3, shape=(4, 4, 2, 2)):
    G = Torus(shape); N = G.N; E = np.broadcast_to(e, (N, 4, 4)); g = lambda e_, f, y, w: G.grad(e_, f, y, w)[1:]; best = 0
    lin = lambda y, w: [v.imag/1e-30 for v in g(E+0j, np.zeros(N, complex), 1e-30j*y, 1e-30j*w)]
    for t in range(6):
        y, w = delta*rng.choice([-1, 1], (N, 4)), delta*rng.choice([-1, 1], (N, 4, 6))
        for j in range(15):
            q = [a-b for a, b in zip(g(E, np.zeros(N), y, w), lin(y, w))]; best = max(best, np.sqrt(sum((v**2).sum() for v in q)/((y**2).sum()+(w**2).sum()))/delta)
            h = [v.imag/1e-30 for v in g(E+1e-30j*q[0], 1e-30j*q[1], y+1e-30j*q[2], w+1e-30j*q[3])]; h0 = [v.imag/1e-30 for v in g(E+1e-30j*q[0], 1e-30j*q[1], 0*y+1e-30j*q[2], 0*w+1e-30j*q[3])]
            y, w = delta*np.sign(h[2]-h0[2]), delta*np.sign(h[3]-h0[3])
    return best
