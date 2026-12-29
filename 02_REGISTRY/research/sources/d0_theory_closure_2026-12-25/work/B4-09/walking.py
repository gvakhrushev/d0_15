"""К BAD_SET_RU.md. Плоская запись e_r = E_r f(x_r), K = y = 0. Блок b: 4^b уровней, окно [0, 1] делится на 4^b равных частей, на каждом уровне дрожит одна часть с размахом 4^-b.
Добавка стоит только в новых местах уровня (дальше линейно). Печатается: сумма наибольших шагов по блокам, на всём окне и на [0.3, 0.4], наибольшая по местам сумма шагов, строки.
Запуск: walking.py"""
import sys
import numpy as np
from rows import site_rows
def bump(j, l, r, t):
    """Нуль на местах уровня j - 1, 1 в новых местах внутри [l, r]."""
    s = t * 2.**(j - 1); d = abs(s - np.round(s)) * 2; lo = np.ceil(l * 2.**(j - 1)) * 2.**(1 - j); hi = np.floor(r * 2.**(j - 1)) * 2.**(1 - j); return np.where((t >= lo) & (t <= hi), d, 0.)
plan = []; j = 8
for b in (1, 2):
    for i in range(4**b): plan.append((j, i / 4**b, (i + 1) / 4**b, 4.**-b)); j += 1
f = lambda t, J: 1 + sum(a * bump(m, l, r, t) for m, l, r, a in plan if m <= J)
g = np.random.default_rng(2); T = g.random(200000); T2 = .3 + .1 * g.random(200000); ok = True
for b in (1, 2):
    A = B = 0; C = np.zeros(len(T))
    for m, l, r, a in plan:
        if a != 4.**-b: continue
        h = 2.**-m; k = lambda t: abs(f(np.floor(t / h) * h + h, m) - f(np.floor(t / h) * h, m)); c = k(T); C += c; A += c.max(); B += k(T2).max()
    print('блок %d: уровней %d, размах %.4f, сумма наибольших шагов %.3f, на [0.3, 0.4] %.3f, наибольшая сумма в одном месте %.3f' % (b, 4**b, 4.**-b, A, B, C.max())); ok &= A > .9 and C.max() < 2 * (4.**-b + (4.**(1 - b) if b > 1 else 0))
ETA = np.diag([1., -1, -1, -1]); E = np.eye(4) + .2 * g.normal(size=(4, 4)); J = 16; h = 2.**-J
class F:
    def e(s, p): t = p * h; return E * np.stack([f(t[..., 0], J), f(t[..., 1], J), 0 * t[..., 0] + 1, 0 * t[..., 0] + 1], -1)[..., None, :]
    def K(s, p, r, a): return np.zeros(p.shape + (4,))
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
x = np.zeros((400, 4)); x[:, :2] = g.integers(1000, 60000, (400, 2)); R = max(abs(v).max() for v in site_rows(F(), x, 1., ETA)); old = max(abs(f(np.arange(2**m + 1) / 2.**m, m) - f(np.arange(2**m + 1) / 2.**m, J)).max() for m in range(7, 16)); print('строки %.0e, старые буквы %.0e' % (R, old)); ok &= R < 1e-12 and old == 0
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
