"""К FRAME_FREE_RU.md. Плоская запись с постоянным репером, повёрнутая в каждом месте на негладкую матрицу Lam(x) группы Лоренца.
Буквы: e = Lam E, R(x, y) = Lam(x) Lam(y)^-1, K из R по Кэли, y = 0, Phi постоянны. Показатель гладкости Lam равен .3, активны все четыре координаты, есть поворот и буст.
Строки берутся из rows.site_rows (уже делены на h^2). Печатаются наибольшая строка, умноженная на h^2, хранение старого поворота и средний квадрат K/h.
Вторая запись: F = E + z f(x0) при K = 0 (негладкие имена); её же рамка s(g), построенная только по метрике.
Запуск: rough_frame.py"""
import sys
import numpy as np
from review_b9 import ETA, GEN
from rows import site_rows
from chain_gain import reper
eta = np.array(ETA, float); G = np.array(GEN); g0 = np.random.default_rng(3); E = reper(8); I = np.eye(4); AL = .3; N = 26
WV = g0.normal(size=(N, 3, 4)); WV /= np.linalg.norm(WV, axis=2)[..., None]; WV *= 2 * 2.**np.arange(N)[:, None, None]; PH = g0.uniform(0, 6.28, (N, 3)); AM = .12 * 2.**(-AL * np.arange(N))
B = np.tensordot(g0.normal(size=(3, 6)), G, 1)                              # три образующие, смешаны повороты и бусты
def cay(X): return np.linalg.solve(I - X / 2, I + X / 2)
def inv(L): return eta @ np.swapaxes(L, -1, -2) @ eta
def lam(p): return cay(np.einsum('...c,cab->...ab', np.einsum('n,...nc->...c', AM, np.cos(np.einsum('ncm,...m->...nc', WV, p) + PH)), B) * .3)
class Rec:
    def __init__(s, frame, base, h): s.f, s.b, s.h = frame, base, h
    def e(s, p): return s.f(p) @ s.b(p)
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); d = I[r] * s.h / 2; R = s.f(p - d) @ inv(s.f(p + d)); return 2 * np.linalg.solve(np.swapaxes(R + I, -1, -2), np.swapaxes(R - I, -1, -2)).swapaxes(-1, -2)
F0 = np.array([.1, -.06, .05, .08])
def names(p): f = np.einsum('n,...n->...', AM, np.cos(2 * 2.**np.arange(N) * p[..., :1] + PH[:, 0])); return E + f[..., None, None] * np.outer(F0, I[0])
def tri(p):
    """Рамка, заданная метрикой: Lam(p) переводит F(p) в репер вида s(g), вычисленный ортогонализацией столбцов с нулевого."""
    F = names(p); q = np.zeros_like(F); sg = np.zeros(F.shape[:-2] + (4,))
    for r in range(4):
        v = F[..., r].copy()
        for t in range(r): c = np.einsum('...a,ab,...b->...', q[..., t], eta, v) * sg[..., t]; v = v - c[..., None] * q[..., t]
        n = np.einsum('...a,ab,...b->...', v, eta, v); sg[..., r] = np.sign(n); q[..., r] = v / np.sqrt(abs(n))[..., None]
    i = [int(np.argmax(sg.reshape(-1, 4)[0]))]; i += [r for r in range(4) if r != i[0]]; Q = q[..., i]
    if np.linalg.det(Q.reshape(-1, 4, 4)[0]) < 0: Q[..., 3] *= -1
    if Q.reshape(-1, 4, 4)[0, 0, 0] < 0: Q[..., :2] *= -1
    return inv(Q)
ok = True; one = lambda p: np.broadcast_to(I, p.shape + (4,)); rng = np.random.default_rng(7)
for title, frame, base in (('поворот негладкой рамки', lam, lambda p: np.broadcast_to(E, p.shape + (4,))), ('негладкие имена, K = 0', one, names), ('те же имена в рамке s(g)', tri, names)):
    print(title); W = []
    for j in (4, 7, 10, 13):
        h = 2.**-j; x = np.rint(rng.uniform(-1, 1, (150, 4)) / h) * h; r = Rec(frame, base, h); m = max(abs(q).max() for q in site_rows(r, x, h, eta)) * h * h
        w = np.sqrt(np.mean([(r.K(x + I[q] * h / 2, q, 0)**2).sum((1, 2)) for q in range(4)])) / h; W.append(w); half = Rec(frame, base, h / 2)
        def R(rec, p, q, s): d = I[q] * s / 2; return frame(p - d) @ inv(frame(p + d))
        st = abs(R(r, x + I[0] * h / 2, 0, h) - R(half, x + I[0] * h / 4, 0, h / 2) @ R(half, x + I[0] * 3 * h / 4, 0, h / 2)).max(); e = r.e(x)
        print('  шаг 2^-%d: строки в единицах шага %.1e, хранение поворота %.0e, |K| до %.3f, средняя связь K/h = %.2f, det e от %.2f до %.2f' % (j, m, st, max(abs(r.K(x + I[q] * h / 2, q, 0)).max() for q in range(4)), w, np.linalg.det(e).min(), np.linalg.det(e).max())); ok &= m < 1e-12
    ok &= (W[0] > .1 and W[-1] > 20 * W[0]) if title != 'негладкие имена, K = 0' else W[-1] == 0
bad = Rec(lambda p: lam(p), lambda p: np.broadcast_to(E, p.shape + (4,)), h); K0 = bad.K; bad.K = lambda p, r, a: 0 * K0(p, r, a); m = max(abs(q).max() for q in site_rows(bad, x, h, eta)) * h * h; print('контроль: тот же репер при K = 0, строки в единицах шага %.1e' % m); ok &= m > 1e-3
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
