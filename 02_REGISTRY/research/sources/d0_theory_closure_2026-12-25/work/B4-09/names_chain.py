"""К NAME_JITTER_RU.md, теорема 1. e_r = E_r + g_r(x0, x1) E_2 при r = 0, 1, остальное постоянно, K = y = Phi = 0. Цепь уровней 4, 8, 16 на торе: старые столбцы сохраняются точно,
на каждом уровне добавлено новое случайное дрожание. Все строки должны быть нулевыми."""
import sys
import numpy as np
from name_jitter import Cell, EVEN
from chain_gain import reper
from review_b9 import ETA, PR
from rows import site_rows
E, rg = reper(8), np.random.default_rng(4)
def rows(e, n):                                                          # e (n0, n1, n2, 4, 3): столбцы 0, 1, 2
    c = Cell(E, n); c.v = np.zeros(tuple(n) + (45,)); full = np.zeros(tuple(n) + (4, 4)); full[..., :3] = np.linalg.inv(E) @ e - np.eye(4)[:, :3]; c.v[..., :16] = full.reshape(tuple(n) + (16,))
    X = np.array([(*i, 0.) for i in np.ndindex(*n)]); ge, gK, gP, gy = site_rows(c, X, 1., ETA); return np.concatenate([ge.reshape(len(X), -1), gP[0][:, None], np.stack([gK[0][:, r, a, b] for r in range(4) for a, b in PR], 1), gy[0]], 1)
def diff(N):                                                             # g_r = (z(x + r) - z(x - r)) / 2
    I = np.eye(N); T = np.roll(I, 1, 1); d = (T - T.T) / 2; return np.vstack([np.kron(d, I), np.kron(I, d)])
def null(A): u, s, v = np.linalg.svd(A); r = (s > 1e-9).sum(); return v[r:].T
ok, e, N = True, None, 4
print('две координаты')
for lev, kap in enumerate((.1, .07, .05)):
    A = diff(N); z0, Z = np.zeros((N * N, 1)), np.eye(N * N)
    if lev:                                                              # новые имена: старые столбцы прежние, z ближе всего к продолжению старых
        old = e; M = N // 2; i, j = np.meshgrid(np.arange(N), np.arange(N), indexing='ij'); up = sum(2 * z[(i // 2 + a * (i % 2)) % M, (j // 2 + b * (j % 2)) % M] / 4 for a in (0, 1) for b in (0, 1)).reshape(-1, 1)
        P = np.zeros((2, N, N), bool); P[:, ::2, ::2] = True; C = A[P.ravel()]; z0 = up + np.linalg.lstsq(C, old.reshape(-1, 1) - C @ up, rcond=None)[0]; Z = null(C)
    w = Z @ rg.normal(size=(Z.shape[1], 1)); z = z0 + kap * w / abs(A @ w).max(); e = (A @ z).reshape(2, N, N, 1); z = z.reshape(N, N)
    if lev: ok &= abs(e[:, ::2, ::2] - old).max() < 1e-12; print('   старые столбцы изменились на %.0e' % abs(e[:, ::2, ::2] - old).max())
    u = np.zeros((N, N, 1, 4, 3)); u[:] = E[:, :3]
    for r in (0, 1): u[:, :, 0, :, r] += e[r] * E[:, 2]
    R = rows(u, (N, N, 1)); D = max(abs(np.diff(e, axis=q)).max() for q in (1, 2)); cr = abs(np.diff(e[0], axis=1)).max(); ok &= abs(R).max() < 1e-12
    print(f'   сетка {N} x {N}: свободных направлений {Z.shape[1]}, наибольший шаг букв {D:.3f}, из него поперёк своей оси {cr:.3f}, наибольшая строка {abs(R).max():.0e}'); N *= 2
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
