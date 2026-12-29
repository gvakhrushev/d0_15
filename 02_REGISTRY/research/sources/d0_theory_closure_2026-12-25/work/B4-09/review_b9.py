# -*- coding: utf-8 -*-
"""Независимая сверка B9. Система колебания снята с петель rows.py, без формул B9; форма от y и разложение по модулю 2 выведены заново.
Запуск: python3 -B review_b9.py loops [папка с jitter.py] | mod2 | odd | special"""
import sys, itertools, math
import numpy as np, sympy as sp
from rows import site_rows
ETA = np.diag([1., -1, -1, -1]); PR = list(itertools.combinations(range(4), 2))
GEN = []
for a, b in PR: m = np.zeros((4, 4)); m[a, b] = ETA[b, b]; m[b, a] = -ETA[a, a]; GEN.append(m)

class Osc:
    """Постоянный репер, связь и y колеблются с частотой k, амплитуды малы, шаг 1."""
    def __init__(s, e, k, w, y, d): s.E, s.k, s.w, s.Y, s.d = e, k, w, y, d
    def wave(s, p, A): f = np.exp(1j * (p @ s.k)); return s.d * (f.reshape(f.shape + (1,) * (A.ndim - f.ndim if A.ndim > f.ndim else 0)) * A).real
    def e(s, p): return np.broadcast_to(s.E, p.shape[:-1] + (4, 4))
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return s.d * (np.exp(1j * (p @ s.k))[..., None] * s.Y).real
    def K(s, p, r, a): A = s.w[np.broadcast_to(r, p.shape[:-1])]; return s.d * (np.exp(1j * (p @ s.k))[..., None, None] * A).real

def matrix(e, k, d=1e-5):
    M = np.zeros((28, 28), complex); x = np.zeros((1, 4))
    for j in range(28):
        w = np.zeros((4, 4, 4), complex); y = np.zeros(4, complex)
        if j < 24: w[j // 6] = GEN[j % 6]
        else: y[j - 24] = 1
        out = []
        for ph in (1, -1j):
            v = [site_rows(Osc(e, k, ph * w, ph * y, t), x, 1., ETA) for t in (d, -d)]; gK = (v[0][1] - v[1][1])[0, 0] / (2 * d); gy = (v[0][3] - v[1][3])[0, 0] / (2 * d)
            out.append(np.r_[[gK[r][a, b] for r in range(4) for a, b in PR], gy])
        M[:, j] = out[0] + 1j * out[1]
    return M

def symmetric_form(g, k):
    """N(y) из текста B9, матрица 4x4."""
    s, c, t = np.sin(k), np.cos(k), np.tan(k / 2); u = np.diag(.5 * t * g); N = np.zeros((4, 4)); I = np.eye(4)
    for q in range(4):
        R = [r for r in range(4) if r != q]; U = u[R].sum(0); y = I[q]
        N += 1.5 * g[q] * c[q]**2 * np.outer(y, y) - s[q] * c[q] * (np.outer(y, U) + np.outer(U, y)) / 2 + s[q]**2 / g[q] * (.5 * np.outer(U, U) - sum(np.outer(u[r], u[r]) for r in R))
    return N

def loops():
    rng = np.random.default_rng(5); J = None
    if len(sys.argv) > 2: sys.path.insert(0, sys.argv[2]); import jitter as J
    for t in range(3):
        e = np.eye(4) + (.25 * rng.normal(size=(4, 4)) if t else 0); rat = []
        for i in range(6):
            k = rng.uniform(-3, 3, 4); D = abs(np.linalg.det(matrix(e, k)));
            if J: rat.append(D / abs(np.linalg.det(J.symbol(J.base(e), k, False))))
        if J: print(f'   репер {t}: |det| с петель / |det| формулы B9 на 6 частотах: разброс {max(rat) / min(rat) - 1:.1e}', flush=True)
        print(f'   репер {t}: k = 0, наименьшее сингулярное число {np.linalg.svd(matrix(e, 0 * k))[1][-1]:.3f}', flush=True)
    for t in range(3):                                                                  # дополнение Шура против формы N: отношение не должно зависеть от частоты
        g = rng.uniform(.5, 2, 4) * [1, -1, -1, -1]; e = np.diag(np.sqrt(abs(g))); rat = []
        for i in range(4): k = rng.uniform(-3, 3, 4); M = matrix(e, k); rat.append(abs(np.linalg.det(M[24:, 24:] - M[24:, :24] @ np.linalg.solve(M[:24, :24], M[:24, 24:])) / np.linalg.det(symmetric_form(g, k))))
        print(f'   прямоугольный репер {t}: |det| дополнения Шура / |det N| на 4 частотах, разброс {max(rat) / min(rat) - 1:.1e}')

def mod2():
    """D_m = det(32 N) в целых многочленах от z, при нечётных g: g_r входит символом, обратные степени убраны множителем."""
    for m in (1, 2, 3, 4):
        z = sp.symbols(f'z0:{m}'); g = sp.symbols(f'g0:{m}') if m < 4 else (1, 1, 1, 1); x = sp.symbols(f'x0:{m}'); G = sp.prod(g); GG = g if m < 4 else (); Z = sp.prod(z)
        i = sp.I; u = [-i * (z[r] - 1) * g[r] * x[r] / 2 for r in range(m)]; N = 0
        for q in range(m):
            U = sum(u[r] for r in range(m) if r != q); s = (z[q] - 1 / z[q]) / (2 * i); c = (z[q] + 1 / z[q]) / 2; y = (z[q] + 1) * x[q]
            N += sp.Rational(3, 2) * g[q] * c**2 * y**2 - s * c * y * U + s**2 / g[q] * (U**2 / 2 - sum(u[r]**2 for r in range(m) if r != q))
        F = sp.expand(sp.expand(32 * N) * G * Z**2); H = sp.Matrix(m, m, lambda a, b: sp.expand(sp.diff(F, x[a], x[b]) / 2)); P = sp.Poly(H.det(method='berkowitz'), *z, *GG)
        co = [int(v) for v in P.coeffs()]; ct = 0
        for v in co: ct = math.gcd(ct, v)
        two = ct & -ct; T = {}                                                     # степень двойки в содержании; остаток по модулю 2 при g = 1
        for mm, v in P.terms():
            if (int(v) // two) % 2: T[mm[:m]] = T.get(mm[:m], 0) ^ 1
        T = {k for k, v in T.items() if v}; pw = []
        def div(T, r):                                                             # деление на z_r + 1 по модулю 2
            out = set(); T = set(T)
            while T:
                t = max(T, key=lambda v: v[r])
                if t[r] == 0: return None
                w = t[:r] + (t[r] - 1,) + t[r + 1:]; out ^= {w}; T ^= {t, w}
            return out
        for r in range(m):
            n = 0
            while (Q := div(T, r)) is not None: T, n = Q, n + 1
            pw.append(n)
        print(f'   m = {m}: H целая: {all(v.is_Integer for h in H for v in sp.Poly(h, *z, *GG).coeffs())}; степень двойки в содержании {two}; по модулю 2: степени z_r + 1 = {pw}, остаток есть одночлен: {len(T) == 1}', flush=True)

def odd():
    """Точки нечётного порядка: прямоугольные метрики с нечётными целыми g, прямой определитель формы N."""
    rng = np.random.default_rng(1); worst = {}
    for t in range(30000):
        n = rng.choice([3, 5, 7, 9, 11, 15, 21]); j = rng.integers(0, n, 4); g = rng.choice([1, 3, 5, 7, 9], 4) * [1, -1, -1, -1]
        N = symmetric_form(g.astype(float), 2 * np.pi * j / n); D = abs(np.linalg.det(32 * N)); worst[n] = min(worst.get(n, 9e9), D)
    print('   наименьший |det 32N| по порядкам:', {int(n): float('%.2g' % v) for n, v in sorted(worst.items())})

def special():
    """Раздел 4 B9: волны на особой прямоугольной метрике, где поворот старого ребра не гаснет (связь только в направлениях с k_r = 0)."""
    rng = np.random.default_rng(3); res = []
    for t in range(60):
        g = np.exp(rng.uniform(-1.5, 1.5, 4)) * [1, -1, -1, -1]; e = np.diag(np.sqrt(abs(g))); n = rng.choice([3, 5, 7]); j = rng.integers(0, n, 4)
        if not j.any(): continue
        M = matrix(e, 2 * np.pi * j / n); keep = [6 * r + p for r in range(4) if j[r] == 0 for p in range(6)] + [24, 25, 26, 27]; res.append((np.linalg.svd(M[:, keep])[1][-1], tuple(int(v) for v in j), int(n)))
    print('   случаев', len(res), '; наименьшее сингулярное число и частота:', min(res))

if __name__ == '__main__': globals()[sys.argv[1]]()
