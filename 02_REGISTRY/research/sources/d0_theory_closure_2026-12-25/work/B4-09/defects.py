"""К FOLD_RU.md: другие дефекты на оси.
three: можно ли получить три оборота у Y = sum zeta_l |l.x| + L x (наибольший запас по восьми секторам, спуск).
half: обход одной клетки равен повороту на beta, поворот разделён на четыре ребра клетки, репер постоянен: строки репера и связи, в том числе beta = pi, где sin beta = 0.
Запуск: defects.py"""
import sys
import numpy as np
from scipy.optimize import minimize
from review_b9 import ETA
from rows import site_rows
eta = np.array(ETA, float); I = np.eye(4); LS = np.array([(1, 0), (0, 1), (1, 1), (1, -1)], float)
R8 = np.array([(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0)], float); A = np.concatenate([abs(R8 @ LS.T), R8], 1)
def ang(v): q = A @ v.reshape(6, 2); a, b = q[:-1], q[1:]; n = np.linalg.norm(q, axis=1) + 1e-12; return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1), n
def loss(v, k):
    c, d, n = ang(v); t = np.arctan2(c, d) % (2 * np.pi); return ((np.maximum(0, t - np.pi + .05)) ** 2).sum() + (np.maximum(0, .05 - t) ** 2).sum() + (t.sum() - 2 * np.pi * k) ** 2
rng = np.random.default_rng(5); ok = True
for k in (1, 2, 3):
    best = min(minimize(loss, rng.normal(size=12), args=(k,), method='Nelder-Mead' if False else 'BFGS').fun for _ in range(150)); print('оборотов %d: наименьшее нарушение %.2e' % (k, best)); ok &= (best < 1e-8) == (k < 3)
class Cone:
    def __init__(s, h, b): s.h = h; J = np.zeros((4, 4)); J[1, 2], J[2, 1] = -1, 1; s.k = 2 * np.tan(b / 8) * J
    def e(s, p): return np.broadcast_to(I[:, [1, 2, 0, 3]], p.shape + (4,))
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); u = p[..., :2] / s.h; at = lambda a, b: (abs(u - np.array([a, b])) < .1).all(-1)
        # рёбра клетки [0, 1]^2: обход 0 вперёд, 1 вперёд, 0 назад, 1 назад
        g = (r == 0) * (at(.5, 0) * 1. - at(.5, 1)) + (r == 1) * (at(1, .5) * 1. - at(0, .5)); return g[..., None, None] * s.k
for b in (.1, 1., 2., np.pi, 2 * np.pi):
    h = 2.**-6; n = np.array([(a, c, 0, 0) for a in range(-2, 4) for c in range(-2, 4)], float) * h; r = [abs(q).max() * h * h for q in site_rows(Cone(h, b), n, h, eta)]
    print('обход %.3f: строки в единицах шага, по видам:' % b, ' '.join('%.1e' % q for q in r)); ok &= max(r) > 1e-3
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
