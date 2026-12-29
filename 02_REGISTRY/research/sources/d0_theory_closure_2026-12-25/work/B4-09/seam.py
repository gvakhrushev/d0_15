"""К HIDDEN_RU.md и списку стыков: строка связи на записи Шварцшильда при замене шага x0 -> x0 + x1, один порядок пути и полусумма двух. seam.py"""
import numpy as np
from hidden_lib import omega, mass, eta, I4, T
from rows import site_rows
f = mass(1.); X0 = np.array([0, 1.7, .9, 1.1])
def transport(x, n, h, M=8):
    R = np.broadcast_to(I4, x.shape + (4,))
    for m in range(M): k = h / M * np.einsum('m,...mab->...ab', n, omega(f, x + n * h * (m + .5) / M, 1e-4 * np.ones(x.shape[:-1]))) / 2; R = R @ np.linalg.solve(I4 - k, I4 + k)
    return R
class R:
    def __init__(s, h, A, order): s.h, s.A, s.o = h, A, order
    def e(s, p): return f(p @ s.A.T + X0) @ s.A
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); out = np.zeros(p.shape + (4,))
        for q in range(4):
            on = r == q
            if not on.any(): continue
            x = (p[on] - I4[q] * s.h / 2) @ s.A.T + X0; P = np.broadcast_to(I4, x.shape + (4,))
            for c in s.o:
                if s.A[c, q]: n = I4[c] * s.A[c, q]; P = P @ transport(x, n, s.h); x = x + n * s.h
            out[on] = 2 * T(np.linalg.solve(T(P + I4), T(P - I4)))
        return out
A1 = I4.copy(); A1[1, 2] = 1
for name, A, o in (('свои шаги', I4, (0, 1, 2, 3)), ('сдвиг, один порядок', A1, (0, 1, 2, 3)), ('сдвиг, другой порядок', A1, (3, 2, 1, 0))):
    v = []
    for j in (3, 5, 7): h = 2.**-j; q = site_rows(R(h, A, o), np.zeros((1, 4)), h, eta); v.append((abs(q[1]).max() * h, abs(q[0]).max(), abs(q[3]).max() * h))
    print('%-22s h = 2^-3, -5, -7: E_w = dW/dw %s | e %s | y %s' % (name, *[' '.join('%.1e' % z[i] for z in v) for i in range(3)]))
v = []
for j in (3, 5, 7):
    h = 2.**-j; a, b = (site_rows(R(h, A1, o), np.zeros((1, 4)), h, eta) for o in ((0, 1, 2, 3), (3, 2, 1, 0))); v.append((abs(a[1] + b[1]).max() * h / 2, abs(a[0] + b[0]).max() / 2, abs(a[3] + b[3]).max() * h / 2))
print('%-22s h = 2^-3, -5, -7: E_w = dW/dw %s | e %s | y %s' % ('сдвиг, полусумма', *[' '.join('%.1e' % z[i] for z in v) for i in range(3)]))
