"""К RECORD_CONDITIONS_RU.md. Какие условия на запись нарушаются при точных сравнениях и точном хранении.
turn: в каждом узле своя случайная матрица Лоренца Lam, e = Lam E, R = Lam(x) Lam(y)^-1. Репер разрывен всюду, K не стремится к нулю.
names: F = E + E_0 f(x_0) e^0, f случайна в каждом узле, K = y = 0. Разрывна сама метрика.
phi: контроль, та же случайная буква в Phi: строки не нулевые.
cone: репер e = dY, Y = z^2/|z|, K = 0: предельные формы замкнуты, но угол вокруг оси 4 pi. Строки у оси и вдали от неё.
Значение в узле есть функция его двоичного имени, поэтому старые буквы на новых уровнях те же точно. Активны четыре координаты.
Запуск: record_conditions.py"""
import sys
import numpy as np
from review_b9 import ETA, GEN
from rows import site_rows
from chain_gain import reper
eta = np.array(ETA, float); G = np.array(GEN); E = reper(8); I = np.eye(4); BIG = 2**20
def rnd(p, s, cols):
    """Псевдослучайные числа из [-1, 1], зависящие только от узла (координаты cols)."""
    q = np.rint(p[..., cols] * BIG).astype(np.int64); u = np.full(q.shape[:-1], s, np.uint64)
    for c in range(q.shape[-1]):
        u = (u ^ q[..., c].astype(np.uint64)) * np.uint64(0x9E3779B97F4A7C15); u ^= u >> np.uint64(29); u *= np.uint64(0xBF58476D1CE4E5B9); u ^= u >> np.uint64(32)
    return (u >> np.uint64(11)).astype(float) / 2**52 - 1
def cay(X): return np.linalg.solve(I - X / 2, I + X / 2)
def inv(L): return eta @ np.swapaxes(L, -1, -2) @ eta
def turn(p): return cay(.15 * sum(rnd(p, 11 + c, [0, 1, 2, 3])[..., None, None] * G[c] for c in range(6)))
class Rec:
    def __init__(s, h, frame=None, e=None, phi=None): s.h, s.f, s.b, s.p = h, frame, e or (lambda p: np.broadcast_to(E, p.shape + (4,))), phi
    def e(s, p): return s.f(p) @ s.b(p) if s.f else s.b(p)
    def phi(s, p, a): return s.p(p) if s.p else 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        if not s.f: return np.zeros(p.shape[:-1] + (4, 4))
        r = np.broadcast_to(r, p.shape[:-1]); d = I[r] * s.h / 2; R = s.f(p - d) @ inv(s.f(p + d)); return 2 * np.linalg.solve(np.swapaxes(R + I, -1, -2), np.swapaxes(R - I, -1, -2)).swapaxes(-1, -2)
def names(p): return E + .3 * rnd(p, 5, [0])[..., None, None] * np.outer(E[:, 0], I[0])
def cone(p):
    x, y = p[..., 0] - 1 / 3, p[..., 1] - 1 / 3; t = np.arctan2(y, x); D = np.zeros(p.shape + (4,)); D[..., 2, 2] = D[..., 3, 3] = 1
    # Y = r (cos 2t, sin 2t): dY = (cos 2t, sin 2t) dr + 2 (-sin 2t, cos 2t) r dt
    dr, dt = (np.cos(t), np.sin(t)), (-np.sin(t), np.cos(t))
    for c in range(2): D[..., 0, c] = np.cos(2 * t) * dr[c] - 2 * np.sin(2 * t) * dt[c]; D[..., 1, c] = np.sin(2 * t) * dr[c] + 2 * np.cos(2 * t) * dt[c]
    return D[..., [2, 0, 1, 3], :]                                             # плоскость (0, 1) пространственная, время идёт вдоль оси 2
if __name__ == '__main__':
    rng = np.random.default_rng(2); ok = True
    for title, kw in (('turn', dict(frame=turn)), ('names', dict(e=names)), ('phi', dict(phi=lambda p: .1 * rnd(p, 9, [0])))):
        for j in (4, 8, 12):
            h = 2.**-j; x = np.rint(rng.uniform(-1, 1, (200, 4)) / h) * h; r = Rec(h, **kw); m = max(abs(q).max() for q in site_rows(r, x, h, eta)) * h * h; e0, e1 = r.e(x), r.e(x + I[0] * h); g = lambda e: np.swapaxes(e, -1, -2) @ eta @ e
            k = max(abs(r.K(x + I[q] * h / 2, q, 0)).max() for q in range(4)); print('%-5s шаг 2^-%-2d: строки %.0e; |K| до %.2f; скачок репера за шаг до %.2f, метрики до %.2f; det e от %.2f' % (title, j, m, k, abs(e1 - e0).max(), abs(g(e1) - g(e0)).max(), abs(np.linalg.det(e0)).min()))
            w = m / h**2; print('      в мере контракта (плотность) %.1e' % w) if title == 'phi' else None; ok &= (w > .5) if title == 'phi' else (m < 1e-13 and abs(e1 - e0).max() > .1)
    for j in (5, 7, 9):
        h = 2.**-j; r = Rec(h, e=cone); c = np.rint(np.array([1 / 3, 1 / 3, 0, 0]) / h) * h; near = c + h * np.array([(a, b, 0, 0) for a in range(-1, 2) for b in range(-1, 2)]); far = c + np.round(np.array([(.25, .1, 0, 0), (-.2, .2, 0, 0)]) / h) * h
        R = [max(abs(q).max() * (h if i == 1 else 1) for i, q in enumerate(site_rows(r, z, h, eta))) for z in (near, far)]; d = np.linalg.det(cone(near)); print('cone  шаг 2^-%d: строки в мере контракта у оси %.1e, вдали %.1e; det e = %.2f..%.2f' % (j, R[0], R[1], d.min(), d.max())); ok &= R[0] > 1 and R[1] < 1
    print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
