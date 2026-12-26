# -*- coding: utf-8 -*-
"""К LEVELS_RU.md. frames: плоская запись с дрожащими рамками у слоя; names: плоская запись с неровными именами;
tower: волны, которые решают строки на двух уровнях сразу.
Строки сняты с петель rows.py."""
import sys, itertools
import numpy as np
from scipy.optimize import brentq
from rows import site_rows
from review_b9 import ETA, PR, GEN
from two_scales import matrix

class Flat:
    """Плоская запись, Phi = const, y = 0. Рамка в узле повёрнута в плоскости 12 на угол th."""
    bad = 1.
    def __init__(s, J): s.J, s.h = J, 2.**-J
    def th(s, p): return 0 * p[..., 0]
    def f(s, p): return 0 * p[..., 0]
    def e(s, p): t = s.th(p); E = np.zeros(p.shape + (4,)); E[..., 0, 0] = 1; E[..., 3, 3] = 1 + s.f(p); E[..., 1, 1] = E[..., 2, 2] = np.cos(t); E[..., 1, 2] = -np.sin(t); E[..., 2, 1] = np.sin(t); return E
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        d = np.eye(4)[np.broadcast_to(r, p.shape[:-1])] * s.h / 2; q = s.bad * 2 * np.tan((s.th(p - d) - s.th(p + d)) / 2); K = np.zeros(p.shape + (4,)); K[..., 1, 2] = -q; K[..., 2, 1] = q; return K
class Frames(Flat):
    """Узел получает угол на уровне j, где он впервые появился, и больше его не меняет. Слой |x_3| < w_j, размах h_j / sqrt(w_j)."""
    def th(s, p):
        i = np.rint(p / s.h).astype(np.int64); j = np.zeros(i.shape[:-1], int)
        for l in range(1, s.J + 1): j[(j == 0) & (i % 2**(s.J - l) == 0).all(-1)] = l          # первый уровень узла
        w = 2.**(-j / 2); return (j >= 4) * (abs(i[..., 3] * s.h) < w) * 2.**-j / w**.5 * np.sin(p @ np.array([129.898, 782.33, 377.19, 45.81]) * 97)
class Names(Flat):
    """e_3 = 1 + f(x_3), остальное постоянно. axis = 1 есть отрицательный контроль."""
    axis = 3
    def f(s, p): r = np.abs(p[..., s.axis]); return np.where(r > 0, .3 / np.log(np.e**2 / np.maximum(r, 1e-300)), 0)
def size(F, x): return max(abs(v).max() for v in site_rows(F, x, F.h, ETA))
def frames():
    rng = np.random.default_rng(0)
    for J in (4, 6, 8, 10):
        F = Frames(J); h = F.h; w = 2.**(-J / 2); N = 40000
        x = rng.integers(-2**J, 2**J, (N, 4)) * h; z = x.copy(); m = int(np.ceil(w / h)) + 1; z[:, 3] = rng.integers(-m, m + 1, N) * h
        q = lambda p: sum((((F.e(p + h * np.eye(4)[r]) - F.e(p)) / h)**2).sum((1, 2)) for r in range(4))
        inside = q(z).mean() * (2 * m + 1) * h; total = q(x).mean() * 2; mk = max(abs(F.K(z + h / 2 * np.eye(4)[r], r, 0)).max() for r in range(4)); old = z[(np.rint(z / h) % 2 == 0).all(1)]
        g = size(F, z[:20]); B = Frames(J); B.bad = 1.5
        print(f'   J = {J:2}: слой {w:.3f}; интеграл квадратов по слою {inside:.2f}, по всему окну {total:.2f}; max|K| {mk:.3f}; изменение старых реперов {abs(F.e(old) - Frames(J - 1).e(old)).max():.0e}; строки {g:.0e}, при неверной связи {size(B, z[:20]):.0e}')
def names():
    rng = np.random.default_rng(1)
    for J in (4, 8, 12, 16):
        F = Names(J); h = F.h; x = rng.integers(-3, 4, (20, 4)) * h; B = Names(J); B.axis = 1
        print(f'   J = {J:2}: сумма размахов e по уровням до J: {sum(.3 / np.log(np.e**2 * 2.**i) for i in range(1, J + 1)):.3f}; строки {size(F, x):.0e}, при f(x_1) вместо f(x_3) {size(B, x):.0e}')

def names_space(E, k):
    """Волны имён (3) и поворотов рамки (6) на всех 45 числах."""
    s, C = np.sin(k), np.cos(k / 2)**2; q = s * (C.sum() - C); Z = np.linalg.svd(q[None])[2][1:]; out = []
    for z in Z: v = np.zeros(45, complex); v[:16] = np.outer(z, s).ravel(); v[16] = -s @ z; out.append(v)
    Ei = np.linalg.inv(E)
    for p in range(6):
        v = np.zeros(45, complex); v[:16] = (Ei @ GEN[p] @ E).ravel()
        for r in range(4): v[17 + 6 * r + p] = -2j * np.sin(k[r] / 2)
        out.append(v)
    return np.array(out).T
def tower():
    rng = np.random.default_rng(4); E = np.eye(4) + .3 * rng.normal(size=(4, 4)); u = np.array([.61, -.47, .64]); worst = 0
    for size in map(float, sys.argv[2:] or (2., 1.4, 1., .7)):
        def last(w0): return np.linalg.svd(matrix(E, np.r_[w0, u * size]))[1][-10]
        W = np.linspace(.05, 2.6, 60); v = [last(x) for x in W]; i = min((i for i in range(1, 59) if v[i] < v[i - 1] and v[i] < v[i + 1]), key=lambda i: v[i], default=int(np.argmin(v))); a, b = W[i - 1], W[i + 1]
        for _ in range(45):
            c, d = a + .382 * (b - a), a + .618 * (b - a)
            if last(c) < last(d): b = d
            else: a = c
        k = np.r_[(a + b) / 2, u * size]; H = matrix(E, k); G = names_space(E, k); worst = max(worst, np.linalg.norm(H @ G) / np.linalg.norm(G)); _, s, V = np.linalg.svd(H); n0 = int((s < 1e-6).sum()); Q = np.linalg.qr(G)[0]
        X = V[-n0:].conj().T; X = X - Q @ (Q.conj().T @ X); X = np.linalg.svd(X, full_matrices=False)[0][:, :n0 - 9]                      # волны не из имён
        if n0 == 9: print(f'   |k| ~ {size}: лишних волн не найдено, {s[-10]:.1e}'); continue
        ks = [k / 2 + np.pi * np.array(m) for m in itertools.product((0, 1), repeat=4)]; NF = []                                              # все решения мелкого уровня и их чтение в старых местах
        for q, m in zip(ks, itertools.product((0, 1), repeat=4)):
            _, s1, V1 = np.linalg.svd(matrix(E, q)); N1 = V1[(s1 > 1e-7).sum():].conj().T; R = np.zeros((41, 45), complex); R[:17, :17] = np.eye(17)     # старые e и Phi те же
            for r in range(4): R[17 + 6 * r:23 + 6 * r, 17 + 6 * r:23 + 6 * r] = (-1)**m[r] * 2 * np.cos(q[r] / 2) * np.eye(6)      # поворот старого ребра = сумма двух новых, волна отнесена к его середине
            NF.append(R @ N1)
        NF = np.hstack(NF); G0 = Q[:41]; B = np.linalg.svd(np.hstack([NF, G0]), full_matrices=False); U = B[0][:, B[1] > 1e-6]; Y = X[:41]; miss = Y - U @ (U.conj().T @ Y); print(f'   k = {np.round(k, 3)}: волн не из имён {n0 - 9}; доля, которую мелкий уровень не воспроизводит: {np.linalg.svd(miss)[1][min(n0 - 10, 40)]:.2e} (наименьшая по этим волнам), решений мелкого уровня {NF.shape[1]}', flush=True)
    print(f'   проверка имён: невязка {worst:.1e}')
if __name__ == '__main__': globals()[sys.argv[1]]()
