"""К FOLD_RU.md. Складка с полным углом 4 pi, записанная точно.
e = E0 + sum_l zeta_l sgn(l.(x - c)) (x) l, l = x0, x1, x0 + x1, x0 - x1; K = y = 0, Phi постоянны. Это dY, Y = sum zeta_l |l.(x - c)|.
Центр c = (1/3, 1/5): ни одна из четырёх линий не проходит через двоичные узлы. Буква в узле от уровня не зависит, хранение точное.
fold: строки во всех узлах около оси и далеко, определитель, число оборотов образа окружности, длина окружности к радиусу.
pairs: смещение, сложенное из букв, между близкими местами по разные стороны оси.
wind: какие числа оборотов возможны у Y = sum zeta_l |l.x| + L x при положительном определителе в каждом секторе (случайный поиск).
cone: обычный угол: обход одной клетки равен повороту на beta, строки репера.
Запуск: fold.py"""
import sys
import numpy as np
from review_b9 import ETA
from rows import site_rows
eta = np.array(ETA, float); I = np.eye(4); C = np.array([1 / 3, 1 / 5]); LS = np.array([(1, 0), (0, 1), (1, 1), (1, -1)], float); s2 = 2**-.5
Z = np.array([(1, 0), (-1, 0), (0, s2), (0, -s2)])                       # zeta_l в пространственной плоскости
class Fold:
    """T: постоянная матрица имён справа, чтобы метрика была общей; плоскость складки имеет внутренние номера 1, 2, время и ось 3 вдоль x2, x3."""
    def __init__(s, T): s.T = T
    def e(s, p):
        d = p[..., :2] - C; F = np.zeros(p.shape + (4,)); F[..., 0, 2] = F[..., 3, 3] = 1
        for l, z in zip(LS, Z): F[..., 1:3, :2] += np.sign(d @ l)[..., None, None] * np.outer(z, l)
        return s.T @ F
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
def Y(d): return abs(d @ LS.T) @ Z
def turns(v): a = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); return (a[-1] - a[0]) / 2 / np.pi
if __name__ == '__main__':
    ok = True; rng = np.random.default_rng(3); B = I + .15 * rng.normal(size=(4, 4))
    for name, T in (('простой репер', I), ('общая метрика', B)):
        r = Fold(T)
        for j in (3, 6, 9, 12):
            h = 2.**-j; c = np.zeros(4); c[:2] = np.rint(C / h) * h; n = np.array([(a, b, 0, 0) for a in range(-4, 5) for b in range(-4, 5)], float); x = np.concatenate([c + h * n, c + np.rint(rng.uniform(-.5, .5, (100, 4)) / h) * h])
            m = max(abs(q).max() for q in site_rows(r, x, h, eta)); d = np.linalg.det(r.e(x)); ok &= m * h * h < 1e-13 and abs(d).min() > .3 and (d > 0).all() | (d < 0).all()
            print('%s, шаг 2^-%-2d: строки в единицах шага %.0e (81 узел у оси и 100 вдали); |det e| от %.2f до %.2f, знак один: %s' % (name, j, m * h * h, abs(d).min(), abs(d).max(), (d > 0).all() | (d < 0).all()))
    t = np.linspace(0, 2 * np.pi, 80001); u = np.stack([np.cos(t), np.sin(t)], 1); v = Y(u); n = v / np.linalg.norm(v, axis=1)[:, None]; w = turns(v); full = np.linalg.norm(np.diff(n, axis=0), axis=1).sum(); print('образ окружности вокруг оси: оборотов %.3f, полный угол %.4f pi' % (w, full / np.pi)); ok &= abs(w - 2) < 1e-6 and abs(full - 4 * np.pi) < 1e-3
    for j in (4, 8, 12):
        h = 2.**-j; c = np.rint(C / h) * h; q = c + h * np.array([(a, b) for a in range(-6, 7) for b in range(-6, 7)]); v = Y(q - C); i, k = np.triu_indices(len(q), 1); ratio = np.linalg.norm(v[i] - v[k], axis=1) / np.linalg.norm(q[i] - q[k], axis=1); o = ratio.argmin(); print('шаг 2^-%d: наименьшее отношение смещения по буквам к расстоянию в именах %.3f, места в %.1f шагах друг от друга' % (j, ratio[o], np.linalg.norm(q[i[o]] - q[k[o]]) / h)); ok &= ratio.min() < .1
    R8 = np.array([(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0)], float); cnt = {}
    for _ in range(40):
        z = rng.normal(size=(50000, 4, 2)); L = rng.normal(size=(50000, 2, 2)) * rng.uniform(0, 2, (50000, 1, 1)); q = np.einsum('ml,nla->nma', abs(R8 @ LS.T), z) + np.einsum('mb,nab->nma', R8, L)
        cr = q[:, :-1, 0] * q[:, 1:, 1] - q[:, :-1, 1] * q[:, 1:, 0]; g = (cr > 0).all(1); q = q[g]; a = np.arctan2(cr[g], (q[:, :-1] * q[:, 1:]).sum(2)).sum(1); k, c = np.unique(np.rint(a / 2 / np.pi).astype(int), return_counts=True)
        for i, b in zip(k, c): cnt[int(i)] = cnt.get(int(i), 0) + int(b)
    print('два миллиона случайных наборов, определитель положителен во всех секторах, оборотов:', cnt); ok &= 2 in cnt
    class Cone(Fold):
        """Постоянный репер, рёбра направления 1 на луче x0 > 0, 0 < x1 < h несут поворот на beta: обход клетки у начала равен beta, остальных клеток единице."""
        def __init__(s, h, b): s.h = h; J = np.zeros((4, 4)); J[1, 2], J[2, 1] = -1, 1; s.k = 2 * np.tan(b / 2) * J
        def e(s, p): return np.broadcast_to(I[:, [1, 2, 0, 3]], p.shape + (4,))
        def K(s, p, r, a): r = np.broadcast_to(r, p.shape[:-1]); return ((r == 1) & (p[..., 0] > s.h / 2) & (abs(p[..., 1] - s.h / 2) < s.h / 4))[..., None, None] * s.k
    for b in (.01, .1, 1., 2.):
        h = 2.**-6; n = np.array([(a, c, 0, 0) for a in range(-2, 4) for c in range(-2, 4)], float) * h; ge = site_rows(Cone(h, b), n, h, eta)[0]; print('обычный угол, обход %.2f: строка репера в единицах шага %.2e, делённая на sin %.4f' % (b, abs(ge).max() * h * h, abs(ge).max() * h * h / np.sin(b))); ok &= abs(ge).max() * h * h > .001 * b / 2
    print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
