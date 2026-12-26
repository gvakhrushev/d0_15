"""К ROW_UNITS_RU.md и STRETCH_RU.md. Плоская волна 2 du dv + F^2 (exp(2 beta) dx^2 + exp(-2 beta) dy^2), F'' = -beta'^2 F, точные строки петель.
Энергия m волны beta собрана в полосе ширины s. Запись каждого уровня читает одни и те же функции. Мера контракта: строка e есть производная плотности по e, строка связи производная по K/h. Печатаются обе.
Запуск: late_wave.py"""
import sys
import numpy as np
from rows import site_rows
ETA = np.diag([1., -1, -1, -1]); R2 = np.sqrt(.5); U = np.array([1., 0, 0, 1]) * R2; V = np.array([1., 0, 0, -1]) * R2; X = np.eye(4)[1]; Y = np.eye(4)[2]; gen = lambda a: np.outer(a, ETA @ U) - np.outer(U, ETA @ a)
def wave(s, N, m):
    """N гармоник равного наклона на масштабах s, s/2, ...; beta' непрерывна, вся энергия m."""
    n = 2**19; v = np.linspace(-.5, .5, n + 1); w = np.where(abs(v) < s / 2, np.cos(np.pi * v / s)**2, 0); b = sum(np.cos(2 * np.pi * 2**i * v / s + i) for i in range(1, N + 1)) * w; d = v[1] - v[0]; b *= np.sqrt(m / (b**2).sum() / d)
    B = np.cumsum((b[1:] + b[:-1]) / 2) * d; B = np.r_[0, B]; F = np.ones(n + 1); I = np.r_[0, np.cumsum(((b**2)[1:] + (b**2)[:-1]) / 2) * d]
    for _ in range(4): q = b**2 * F; S = -np.r_[0, np.cumsum((q[1:] + q[:-1]) / 2) * d]; F = 1 + np.r_[0, np.cumsum((S[1:] + S[:-1]) / 2) * d]
    return v, F * np.exp(B), F * np.exp(-B)
def rows(W, h, s=.5):
    v, f1, f2 = W; I = lambda f, x: np.interp(x, v, f); x = np.zeros((min(int(.6 / h), int(3 * s / h) + 40), 4)); x[:, 1] = (np.arange(len(x)) - len(x) // 2) * h; best = None
    for sg in (1, -1):
        class F:
            def e(_, p): E = np.zeros(p.shape[:-1] + (4, 4)); E[..., 0] = U; E[..., 1] = V; E[..., 2] = I(f1, p[..., 1])[..., None] * X; E[..., 3] = I(f2, p[..., 1])[..., None] * Y; return E
            def phi(_, p, a): return 0 * p[..., 0]
            def y(_, p, a): return 0 * p
            def K(_, p, r, a):
                r = np.broadcast_to(r, p.shape[:-1]); D = lambda f: (I(f, p[..., 1] + h) - I(f, p[..., 1] - h)) / 2; return sg * ((r == 2) * D(f1))[..., None, None] * gen(X) + sg * ((r == 3) * D(f2))[..., None, None] * gen(Y)
        ge, gK, gP, gy = site_rows(F(), x, h, ETA); t = (abs(gK).max() / h, abs(ge).max() / h**2); best = t if best is None or t[0] < best[0] else best
    return best
def curv(th, w, L):
    """Дрожание имён размаха th и масштаба L вдоль осей 0 и 1 с множителем ширины w поперёк световой линии, волн нет. Наибольшая гауссова кривизна, умноженная на L."""
    V0, U0 = (1., .62), (1., -.45); n = 1200; d = L / 60; x = (np.arange(n) - n / 2) * d; a, b = np.meshgrid(x, x, indexing='ij'); v = V0[0] * a + V0[1] * b + .6 * w; c = np.exp(-(v / w)**2)
    p = np.exp(th * np.cos(2 * np.pi * a / L) * c); q = np.exp(th * np.cos(2 * np.pi * V0[1] * b / L) * c); E = V0[0] * p, V0[1] * q, U0[0] / p, U0[1] / q
    D = lambda f, k: np.gradient(f, d, axis=k); J = E[0] * E[3] - E[1] * E[2]; A = (D(E[1], 0) - D(E[0], 1)) / J; B = (D(E[3], 0) - D(E[2], 1)) / J        # d theta = A vol, d nu = B vol
    W = [A * E[2 + k] + B * E[k] for k in (0, 1)]; return abs((D(W[1], 0) - D(W[0], 1)) / J)[5:-5, 5:-5].max() * L
ok = True
print('Мера контракта (Ск38): строка e и строка связи по K/h; обе должны стремиться к нулю.')
print('гладкая волна, ширина 1/2, m = 0.05'); W = wave(.5, 1, .05); t = []
for j in range(5, 10): r = rows(W, 2.**-j); t.append(r[1] * 4.**-j); print('   2^-%d  связь %.1e  e %.1e' % (j, r[0] * 4.**-j, t[-1]))
ok &= t[-1] < t[0] / 20
for s, m in ((2.**-7, .05), (2.**-9, .05), (2.**-9, .0125)):
    W = wave(s, 6, m); print('полоса s = 2^%d, 6 гармоник, m = %g: шаг, строка связи, строка e, строка e * h / m' % (np.log2(s), m)); t = []
    for j in range(5, 14): r = rows(W, 2.**-j, s); t.append(r[1] * 8.**-j / m); print('   2^-%d  %.1e  %.1e  %.3f' % (j, r[0] * 4.**-j, r[1] * 4.**-j, t[-1]))
    c = [q for j, q in zip(range(5, 14), t) if 2.**-j >= 2 * s]; ok &= min(c) > .1 and max(c) < 2
print('дрожание с множителем: размах, ширина, масштаб, кривизна * масштаб / (размах / ширина)')
for th, w, L in ((.02, 1., .05), (.01, 1., .05), (.01, 1., .025), (.01, .5, .025), (.01, .5, .0125)): q = curv(th, w, L) / (th / w); print('   %g %g %g  %.2f' % (th, w, L, q)); ok &= .5 < q < 50
print('плотность энергии вместо энергии: m = d * s, шаг h = s')
for s, d in ((2.**-6, 1.), (2.**-8, 1.), (2.**-10, 1.), (2.**-8, .25)): W = wave(s, 6, d * s); q = rows(W, s, s)[1] * s * s; print('   s = 2^%d, d = %g: строка e %.3f, она же / d %.3f' % (np.log2(s), d, q, q / d)); ok &= .1 < q / d < 2
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
