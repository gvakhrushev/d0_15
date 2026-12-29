"""К ROAD_RU.md. classes: счёт адресов при смене одной буквы, если получатель помнит адрес, место начала, порог, плоскость петли или ничего.
growth: записи с неограниченными буквами: какие строки они дают на поздних уровнях. Запуск: road.py"""
import os, sys, itertools
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '2')
import numpy as np
from large_step import rot, inv, I4, ETA, GEN
from rows import site_rows
from recode import two, S4
eta = np.array(ETA, float); ok = True
def link(R): return 2 * np.linalg.solve((R + I4).swapaxes(-1, -2), (R - I4).swapaxes(-1, -2)).swapaxes(-1, -2)
# ---- 1. классы адресов
class Rec:
    """Запись задана функциями; одна буква может быть сдвинута: ('e', узел, i, r), ('K', узел, r, образующая), ('y', узел, i)."""
    def __init__(s, h, X=None, dX=None): s.h, s.dX, s.p = h, dX or (lambda p: I4), None
    def e(s, n):
        E = np.array(s.dX(np.array(n) * s.h), float)
        if s.p and s.p[0] == 'e' and s.p[1] == n: E[s.p[2], s.p[3]] += s.d
        return E
    def R(s, n, r, g):
        if g < 0: m = tuple(np.array(n) - I4[r].astype(int)); return inv(s.R(m, r, 1))
        return rot(s.d * np.eye(6)[s.p[3]]) if s.p and s.p[0] == 'K' and s.p[1:3] == (n, r) else I4
    def y(s, n): return s.d * I4[s.p[2]] if s.p and s.p[0] == 'y' and s.p[1] == n else 0 * I4[0]
    def loop(s, n, r, t, g, u):
        mv = lambda n, r, g: tuple(np.array(n) + g * I4[r].astype(int)); D = lambda n, r, g: g * (s.e(n)[:, r] + s.R(n, r, g) @ s.e(mv(n, r, g))[:, r]) / 2
        a, c = mv(n, r, g), mv(n, t, u); R1, R3 = s.R(n, r, g), s.R(n, t, u); P, p = R1 @ s.R(a, t, u), D(n, r, g) + R1 @ D(a, t, u); Q, q = R3 @ s.R(c, r, g), D(n, t, u) + R3 @ D(c, r, g)
        H = P @ inv(Q); b = np.linalg.inv(s.e(n)); Z = b @ (H @ eta + np.outer(p - H @ q, s.y(n))) @ b.T; return g * u * np.linalg.det(s.e(n)) * (Z[r, t] - Z[t, r])
def change(rec, letter, d):
    o = {}; ns = [n for n in itertools.product(range(-1, 2), repeat=4) if sum(map(abs, n)) <= 2]
    for n in ns:
        for r, t in itertools.permutations(range(4), 2):
            for g, u in itertools.product((1, -1), repeat=2):
                nd = [np.array(n) + z for z in (0 * I4[0], g * I4[r], u * I4[t], g * I4[r] + u * I4[t])]
                if not any((q == 0).all() for q in nd): continue            # петля не касается места буквы
                rec.p = None; f0 = rec.loop(n, r, t, g, u); rec.p, rec.d = letter, d; o[n, r, t, g, u] = (f0, rec.loop(n, r, t, g, u) - f0)
    rec.p = None; return o
def classes(o, d):
    k = list(o); v = np.array([o[q][1] for q in k]) / d; f = np.array([o[q][0] for q in k]); grp = lambda key: max(abs(sum(v[i] for i in range(len(k)) if key(k[i]) == c)) for c in {key(q) for q in k})
    lev = np.unique(np.round(np.r_[f, f + v * d], 12)); hist = max(abs(((f + v * d) > z + 1e-13).sum() - (f > z + 1e-13).sum()) for z in lev)
    return abs(v).max(), grp(lambda q: q[0]), hist, grp(lambda q: frozenset(q[1:3])), abs(v.sum())
WV = np.array([[.5, 1, -.7, .4], [.8, -.3, .6, 1], [-.4, .9, .5, .7], [1, .6, -.8, .3]])
def curvi(p): return I4 + .2 * np.cos(WV @ p + np.arange(4) + .5)[:, None] * WV      # плоская область в кривых именах: X_i = p_i + .2 sin(w_i p + i + .5)
print('1. Отклик на смену одной буквы в единицах буквы, наибольший по классам; порог: сколько адресов сменили сторону')
print('   запись, буква            | адрес | место | порог | плоскость | всего')
o0 = (0, 0, 0, 0); res = {}
for name, dX in (('плоская, прямые имена', None), ('плоская, кривые имена', curvi)):
    for h in ((2.**-4,) if dX is None else (2.**-4, 2.**-6)):
        for letter in (('K', o0, 2, 1), ('K', o0, 1, 0), ('e', o0, 1, 2), ('y', o0, 1)):
            c = classes(change(Rec(h, dX=dX), letter, 1e-6), 1e-6); res[name, h, letter[0], letter[2]] = c; print('   %-22s h=2^%d %s%d | %.2f | %.2f | %3d | %.1e | %.1e' % (name, np.log2(h), letter[0], letter[2], *c))
flat = [v for k, v in res.items() if 'прямые' in k[0] and k[2] == 'K']; ok &= all(c[0] > .5 and c[2] > 0 and c[3] < 1e-6 and c[4] < 1e-6 for c in flat) and max(c[1] for c in flat) > .5
cv = {k[1:]: v for k, v in res.items() if 'кривые' in k[0]}; r1 = max(cv[2.**-6, 'K', i][3] / 2.**-6 for i in (1, 2)); r2 = [max(cv[h, 'K', i][4] / h for i in (1, 2)) for h in (2.**-4, 2.**-6)]
print('   кривые имена, строка связи, делённая на h: по плоскостям %.2f, всего %.4f и %.4f' % (r1, *r2)); ok &= r1 > .1 and r2[1] < r2[0] / 3 and r2[1] < 1e-2
# ---- 2. рост букв
B = I4 + .15 * np.random.default_rng(3).normal(size=(4, 4)); P0 = np.array([1, 1, 1, 1]) / 3
class G:
    """e(p), рамка f(p), phi, omega(p, r) в прямых именах; A есть замена шагов."""
    def __init__(s, h, A, e, f=None, phi=None, om=None): s.h, s.A, s.b, s.f, s.ph, s.om = h, A, e, f, phi, om
    def e(s, p): q = p @ s.A.T; E = s.b(q) @ s.A; return s.f(q) @ E if s.f else E
    def phi(s, p, a): return s.ph(p @ s.A.T) if s.ph else 0 * p[..., 0]
    def y(s, p, a):
        if not s.ph: return 0 * p
        q = p @ s.A.T; t = q[..., 0] - P0[0]; y = 0 * p; y[..., 0] = 4 * s.q / t; return y
    def K(s, p, r, a):
        n = I4[np.broadcast_to(r, p.shape[:-1])]
        if s.om: return s.om(p, r, s.h)
        if not s.f: return np.zeros(p.shape[:-1] + (4, 4))
        return link(s.f((p - n * s.h / 2) @ s.A.T) @ inv(s.f((p + n * s.h / 2) @ s.A.T)))
def diag1(a):
    def e(q): E = np.zeros(q.shape + (4,)); E[...] = B; E[..., :, 1] = B[:, 1] * a(q[..., 1] - 1 / 3)[..., None]; return E
    return e
def boost(size):
    def f(q): w = np.zeros(q.shape[:-1] + (6,)); n = np.rint(q * size[1]).astype(int).sum(-1) % 2; w[..., 0] = 2 * np.tanh(size[0] / 2) * n; return rot(w)
    return f
def kasner(p, q0):
    p = np.array(p)
    def e(q): t = q[..., 0] - P0[0]; E = np.zeros(q.shape + (4,)); E[..., 0, 0] = 1; [E.__setitem__((..., i + 1, i + 1), abs(t)**p[i]) for i in range(3)]; return E
    def om(x, r, h):
        t = x[..., 0] - P0[0]; K = np.zeros(x.shape[:-1] + (4, 4)); r = np.broadcast_to(r, x.shape[:-1])
        for i in range(3): v = (r == i + 1) * h * p[i] * abs(t)**(p[i] - 1) * np.sign(t); K[..., 0, i + 1] = K[..., i + 1, 0] = v
        return K
    return e, om
def measure(mk, h, L, side=False):
    c = np.floor(P0 / h); n = np.array([(a, b, 0, 0) for a in range(-1, 3) for b in range(-1, 3)], float)
    if side: n = np.array([(a, 0, 0, 0) for a in range(3, 7)], float)         # по одну сторону особого места, петли его не пересекают
    out = []
    for A in L: x = np.rint((c + n) @ np.linalg.inv(A).T) * h; q = site_rows(mk(h, A), x, h, eta); out.append(max(abs(v).max() * w for v, w in zip(q, (1, h, 1, h))))
    return out[0], max(out)
print('2. Наибольшая строка в мере контракта у особого места 1/3, свои имена и все переименования; рядом размер букв')
tests = {'сжатие имён a = 3x^2': (lambda h, A: G(h, A, diag1(lambda x: 3 * x * x)), lambda h: 'e^-1 %.0e' % (1 / (3 * (h / 3)**2)), S4),
         'сжатие имён a = |x|^1.5': (lambda h, A: G(h, A, diag1(lambda x: abs(x)**1.5)), lambda h: 'e^-1 %.0e' % (h / 3)**-1.5, S4),
         'растяжение a = |ln|x||^0.4': (lambda h, A: G(h, A, diag1(lambda x: abs(np.log(abs(x)))**.4)), lambda h: 'e %.1f' % abs(np.log(h / 3))**.4, S4),
         'рамка, буст растёт': (lambda h, A: G(h, A, lambda q: np.broadcast_to(B, q.shape + (4,)), boost((-.25 * np.log2(h) * np.log(2), 1 / h))), lambda h: 'e %.1f' % h**-.25, S4)}
val = {}
for name, (mk, size, L) in tests.items():
    for j in (4, 6, 8, 10):
        h = 2.**-j; v = measure(mk, h, L); val[name, j] = v; print('   %-27s шаг 2^-%-2d: %.0e, %.0e; %s' % (name, j, *v, size(h)))
for name, p, q0 in (('вакуум, -1/3, 2/3, 2/3', (-1 / 3, 2 / 3, 2 / 3), 0), ('время Риндлера, 1, 0, 0', (1, 0, 0), 0)):
    e, om = kasner(p, q0)
    for j in (4, 6, 8, 10): h = 2.**-j; v = measure(lambda h, A: G(h, A, e, om=om), h, [I4], True); val[name, j] = v; print('   %-27s шаг 2^-%-2d: %.0e' % (name, j, v[0]))
for k in tests: print('   ', k, 'проходит' if val[k, 10][1] < .3 * val[k, 4][1] or val[k, 10][1] < 1e-6 else 'НЕ проходит')
good = lambda k, i: val[k, 10][i] < .3 * val[k, 4][i] or val[k, 10][i] < 1e-6
ok &= all(good(k, 1) == (k[:4] != 'раст') for k in tests) and good('время Риндлера, 1, 0, 0', 0)
ok &= val['вакуум, -1/3, 2/3, 2/3', 10][0] > val['вакуум, -1/3, 2/3, 2/3', 4][0] > 1e-2
print('выполнено:', bool(ok)); sys.exit(not ok)
