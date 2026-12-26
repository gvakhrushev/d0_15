"""Своя проверка примеров C1 (FRAME_RU) и C4 (WAVE_RU, THRESHOLD_RU). Программы C1 и C4 не используются.
C1: плоский репер E, в каждом месте рамка повёрнута бустом S(p) в плоскости (0, 3), p = f(x0) + x1/64, f(h) ~ h^(2/5). Все строки site_rows (e, K, Phi, y), сохранность, рост разностей.
C4: имена U, V одной гладкой полосы, буква beta = h Re exp(iks), центральные разности задания LINE_GROWTH; строка rho и сумма vol X_-^2 на ширину полосы."""
import sys
import numpy as np
from rows import site_rows
ETA = np.diag([1., -1, -1, -1]); E0 = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1.]]); ok = True
E0 = np.zeros((4, 4)); E0[1, 0] = 1; E0[1, 1] = E0[2, 1] = 1; E0[0, 2] = 1; E0[3, 3] = 1
def f(u):
    a = np.abs(u); j = np.floor(-np.log2(np.maximum(a, 1e-300))); lo, hi = 2.**(-j - 1), 2.**(-j); v = lambda j: 2.**(-5 - np.ceil(2 * j / 5)); return np.sign(u) * np.where(a > 0, v(j + 1) + (v(j) - v(j + 1)) * (a - lo) / (hi - lo), 0)
def S(x):
    p = f(x[..., 0]) + x[..., 1] / 64; q = 1 / (1 - p * p); M = np.zeros(p.shape + (4, 4)); M[..., 1, 1] = M[..., 2, 2] = 1; M[..., 0, 0] = M[..., 3, 3] = (1 + p * p) * q; M[..., 0, 3] = M[..., 3, 0] = 2 * p * q; return M
class F:
    def __init__(s, h): s.h = h
    def e(s, p): return S(p) @ E0
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): d = np.eye(4)[np.broadcast_to(r, p.shape[:-1])] * s.h / 2; R = S(p - d) @ np.linalg.inv(S(p + d)); I = np.eye(4); return 2 * (R - I) @ np.linalg.inv(R + I)
print('C1'); g = []
for j in (4, 6, 8, 10, 12):
    h = 2.**-j; N = 2**(j - 2); x = np.zeros((9, 4)); x[:, 0] = np.repeat([-1, 0, 1], 3) * h; x[:, 1] = np.tile([-3, 0, 5], 3) * h; G = site_rows(F(h), x, h, ETA); r = max(abs(v).max() for v in G) * h**2; u = np.arange(-N, N) * h; X = np.zeros((2 * N, 4)); X[:, 0] = u; Y = X.copy(); Y[:, 0] += h; d = np.linalg.norm((F(h).e(Y) - F(h).e(X))[:, :, 2], axis=1) / h; g.append((d**2).mean()); ok &= r < 1e-13
    print(f'  h = 2^-{j}: наибольшая из всех строк * h^2 {r:.0e}, среднее |разность e_2|^2 = {g[-1]:.4g}, оно же * h^(1/5) = {g[-1] * h**.2:.3g}')
print('C4'); w = 2 * np.pi / (3 / 16); lam = -1 / np.sqrt(5); k = np.array([np.arctan2(1, 2), np.arctan2(2, -1)]); out = []
for al in (0., .9, .99, .999):
    for n in (12, 14):
        h = 2.**-n; T = 3 / 16; s = np.random.default_rng(1); t = s.uniform(0, T, 20000); b = 1 - al * np.cos(w * t); V = s.uniform(-1, 1, 20000) / 128; z = V * b; y = (4 * z - t) / 6 * 1.0; y = (z - t / 4) / 1.5 * 1.0; x = -t - 2 * y; m = np.stack([np.rint(x / h), np.rint(y / h)], 1)
        def U_(q): t = -(q[..., 0] + 2 * q[..., 1]) * h; return t - al * np.sin(w * t) / w
        def V_(q): t = -(q[..., 0] + 2 * q[..., 1]) * h; return (q[..., 1] - q[..., 0] / 4) * h / (1 - al * np.cos(w * t))
        B = lambda q: h * np.cos(q @ k); I = np.eye(2); D = lambda f, r: lambda q: (f(q + I[r]) - f(q - I[r])) / 2; mul = lambda a, c: lambda q: a(q) * c(q); C = lambda a: lambda q: D(a[1], 0)(q) - D(a[0], 1)(q)
        u, v = [D(U_, r) for r in (0, 1)], [D(V_, r) for r in (0, 1)]; vol = lambda q: v[0](q) * u[1](q) - v[1](q) * u[0](q); cu, cv = C([mul(a, B) for a in u]), C([mul(a, B) for a in v]); Xm = lambda q: -cv(q) / vol(q); Xp = lambda q: cu(q) / vol(q)
        rho = v[1](m) * D(Xp, 0)(m) - v[0](m) * D(Xp, 1)(m) - u[1](m) * D(Xm, 0)(m) + u[0](m) * D(Xm, 1)(m); J = abs(vol(m)) / h**2; e = (J * Xm(m)**2 * b / J).mean() * T          # J dx dy = b dt dV
        th = T / 10 / np.sqrt(1 - al * al); out.append(abs(e / th - 1)); print(f'  размах {al}, h = 2^-{n}: vol/h^2 от {J.min():.3f} до {J.max():.3f}, |rho|/h^2 {abs(rho).max() / h**2:.1e}, |X_+| {abs(Xp(m)).max():.1e}, энергия на ширину {e:.4g}, предел {th:.4g}')
ok &= max(out) < .1; print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
