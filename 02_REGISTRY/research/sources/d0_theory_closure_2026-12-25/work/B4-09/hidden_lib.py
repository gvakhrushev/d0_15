"""К HIDDEN_RU.md. Поток через тонкую оболочку вокруг исключённого места и строки в ближайших узлах.
Метрика не зависит от времени. e(x) есть репер как функция метрики, связь omega(e) берётся из de + omega e = 0. Счёт: hidden.py"""
import os, sys, itertools
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '2')
import numpy as np
from review_b9 import ETA, GEN
from rows import site_rows
eta = np.array(ETA, float); I4 = np.eye(4); T = lambda m: np.swapaxes(m, -1, -2)
PR = list(itertools.combinations(range(4), 2)); G6 = np.array(GEN, float)
S = np.array([[[(G6[n][a, d] * (c == g) - G6[n][a, c] * (d == g)) for n in range(6) for g in range(4)] for c, d in PR] for a in range(4)]).reshape(24, 24); Si = np.linalg.inv(S)   # (omega_c)_ad - (omega_d)_ac
def omega(e, x, d):
    """omega[..., mu, a, b]: d_mu e_nu + omega_mu e_nu симметрично по mu, nu."""
    D = np.stack([(e(x + d[..., None] * I4[m]) - e(x - d[..., None] * I4[m])) / (2 * d[..., None, None]) for m in range(4)], -3)     # D[mu, a, nu]
    E = e(x); b = np.linalg.inv(E); t = np.einsum('...man->...amn', D); t = t - T(t); t = np.einsum('...amn,...mc,...nd->...acd', t, b, b)
    v = np.stack([t[..., a, c, q] for a in range(4) for c, q in PR], -1); w = -(v @ Si.T).reshape(v.shape[:-1] + (6, 4)); return np.einsum('...ng,nab,...gm->...mab', w, G6, E)
def flux(e, codim, r):
    """J_r(A) = sum_rt int d_r chi c_A^rt(omega_t); chi = 1 при |x| < r, 0 при |x| > 2r. Наибольшее по 16 единичным A."""
    u, wu = np.polynomial.legendre.leggauss(24); q = 1.5 + u / 2; wr = wu / 2; dchi = -30 * (q - 1)**2 * (2 - q)**2; P, W, N = [], [], []
    if codim == 3: c, wc = np.polynomial.legendre.leggauss(24); f = (np.arange(48) + .5) * np.pi / 24; n = np.array([(0, np.sqrt(1 - a * a) * np.cos(b), np.sqrt(1 - a * a) * np.sin(b), a) for a in c for b in f]); wn = np.repeat(wc, 48) * np.pi / 24
    if codim == 2: f = (np.arange(96) + .5) * np.pi / 48; n = np.stack([0 * f, np.cos(f), np.sin(f), 0 * f], 1); wn = 0 * f + np.pi / 48
    if codim == 1: n = np.array([[0, 1., 0, 0], [0, -1., 0, 0]]); wn = np.ones(2)
    x = r * q[:, None, None] * n; w = r**(codim - 1) * q[:, None]**(codim - 1) * (wr * dchi)[:, None] * wn; E = e(x); b = np.linalg.inv(E); om = omega(e, x, r * 1e-4 * np.ones(x.shape[:-1])); D = np.linalg.det(E); J = np.zeros((4, 4))
    for i, k in itertools.product(range(4), repeat=2):
        A = np.zeros((4, 4)); A[i, k] = 1; tr = A.trace(); M = np.einsum('...tab,bc,...tc->...ta', om, eta, b); c0 = np.einsum('...ra,...ta->...rt', b, M)
        cA = tr * c0 - np.einsum('...ra,ab,...tb->...rt', b, A, M) - np.einsum('...ra,...tab,bc,cd,...td->...rt', b, om, eta, A.T, b); cA = cA * D[..., None, None]
        J[i, k] = (np.einsum('...r,...rt->...', np.broadcast_to(n, x.shape), cA) * w).sum()
    return J
def spd(D): g = T(D) @ D; w, V = np.linalg.eigh(g); return V @ (np.sqrt(w)[..., None] * T(V))
M3 = np.array([[1, .4, -.2], [-.3, 1.2, .5], [.1, -.4, .9]])
def names(dim, raw=False):                                                     # плоская область, имена X = |x|^2 M x
    def e(x):
        z = x[..., 1:1 + dim]; m = M3[:dim, :dim]; D = (z**2).sum(-1)[..., None, None] * m + 2 * (z @ m.T)[..., None] * z[..., None, :]; E = np.zeros(x.shape + (4,)); E[...] = I4; E[..., 1:1 + dim, 1:1 + dim] = D if raw else spd(D); return E
    return e
def mass(m):                                                        # Шварцшильд, падающие наблюдатели
    def e(x): z = x[..., 1:]; r = np.sqrt((z**2).sum(-1)); E = np.zeros(x.shape + (4,)); E[...] = I4; E[..., 1:, 0] = z / r[..., None] * np.sqrt(2 * m / r)[..., None]; return E
    return e
def naked(m):                                                       # отрицательная масса, изотропные имена
    def e(x): r = np.sqrt((x[..., 1:]**2).sum(-1)); E = np.zeros(x.shape + (4,)); p = 1 + abs(m) / 2 / r; E[...] = I4; E[..., 0, 0] = p / (p - 1) ; return E
    return e
def cone(al, deg=0):                                                # угол 2 pi al; deg: вырожденные имена w = |x|^deg x
    def e(x):
        z = x[..., 1:3]; r = np.sqrt((z**2).sum(-1)); n = z / r[..., None]; E = np.zeros(x.shape + (4,)); E[...] = I4; E[..., 1:3, 1:3] = (r**(al * (1 + deg) - 1))[..., None, None] * (np.eye(2) + deg * n[..., None] * n[..., None, :]); return E
    return e
def wall(m, deg=0):
    def e(x): t = x[..., 1]; s = abs(t)**(deg + 1) / (deg + 1); E = np.zeros(x.shape + (4,)); E[..., 0, 0] = 1; E[..., 1, 1] = abs(t)**deg; E[..., 2, 2] = E[..., 3, 3] = 1 + m * s; return E
    return e
