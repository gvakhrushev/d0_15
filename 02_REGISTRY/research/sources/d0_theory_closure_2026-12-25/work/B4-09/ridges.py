"""К RIGID_RU.md. K = y = 0, Phi = 0, активны оси 0 и 1, два других столбца репера постоянны.
symbol: линейные строки волны e = a * m * exp(ikx), a в активной плоскости репера (для a вдоль столбцов 2, 3 волна m = sin k проходит всегда): наименьшее сингулярное число по m = (m0, m1) против |s0 s1 (C0 - C1)|, s = sin k, C = cos k.
exact: сумма функций от x0, x1, x0 + x1, x0 - x1 (амплитуды не малы) и общие имена: все строки.
modul: дрожание с множителем ширины w на потенциале: наименьшая строка в единицах шага, делённая на размах / w.
Запуск: ridges.py"""
import sys
import numpy as np
from rows import site_rows
ETA = np.diag([1., -1, -1, -1]); g = np.random.default_rng(3)
class F:
    def __init__(s, f): s.f = f
    def e(s, p): return s.f(p)
    def K(s, p, r, a): return np.zeros(p.shape + (4,))
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
def rows(f, x): return np.concatenate([np.asarray(v).reshape(-1) for v in site_rows(F(f), x, 1., ETA)])
E0 = np.eye(4) + .2 * g.normal(size=(4, 4))
def put(e0, e1): E = np.broadcast_to(E0, e0.shape[:-1] + (4, 4)).copy(); E[..., :, 0] += e0; E[..., :, 1] += e1; return E
def symbol():
    x = np.zeros((1, 4)); r = []; A = E0[:, :2].T; B = lambda k: abs(np.sin(k[0]) * np.sin(k[1]) * (np.cos(k[0]) - np.cos(k[1])))
    def smin(k):
        cols = []
        for a in A:
            for m in ((1, 0), (0, 1)):
                c = 0
                for ph, u in ((0, 1), (-np.pi / 2, 1j)):
                    w = lambda p, t: t * np.cos(p[..., 0] * k[0] + p[..., 1] * k[1] + ph)[..., None] * a
                    c = c + u * (rows(lambda p: put(m[0] * w(p, 1e-4), m[1] * w(p, 1e-4)), x) - rows(lambda p: put(m[0] * w(p, -1e-4), m[1] * w(p, -1e-4)), x)) / 2e-4
                cols.append(c)
        return np.linalg.svd(np.array(cols).T, compute_uv=False)[-1]
    K = g.uniform(-np.pi, np.pi, (150, 2)); q = np.array([smin(k) / B(k) for k in K]); on = [smin(k) for t in g.uniform(.2, 2.9, 4) for k in ((0, t), (t, 0), (np.pi, t), (t, np.pi), (t, t), (t, -t))]
    free = 0
    for k in K[:20]:
        for a in E0[:, 2:].T:
            for ph in (0, -np.pi / 2):
                w = lambda p, t: t * np.cos(p[..., 0] * k[0] + p[..., 1] * k[1] + ph)[..., None] * a
                free = max(free, abs(rows(lambda p: put(w(p, np.sin(k[0])), w(p, np.sin(k[1]))), x)).max())
    print('symbol: волны имён вдоль столбцов 2, 3: строки не больше %.0e' % free)
    print('symbol: наименьшее число / |s0 s1 (C0 - C1)| от %.1e до %.1e; на линиях k0, k1 = 0, pi и k0 = +-k1 не больше %.0e' % (q.min(), q.max(), max(on))); return q.min() > 1e-3 and free < 1e-12 and max(on) < 1e-6
def exact():
    P = g.normal(size=(4, 4, 64)); at = lambda i, z: np.moveaxis(P[i][:, np.rint(z).astype(int) % 64], 0, -1); x = np.zeros((36, 4)); x[:, :2] = np.stack(np.meshgrid(range(6), range(6)), -1).reshape(-1, 2); out = []
    for t in (.1, .5): out.append(abs(rows(lambda p: put(t * (at(0, p[..., 0]) + at(2, p[..., 0] + p[..., 1]) + at(3, p[..., 0] - p[..., 1])), t * (at(1, p[..., 1]) + at(2, p[..., 0] + p[..., 1]) - at(3, p[..., 0] - p[..., 1]))), x)).max())
    X = g.normal(size=(4, 64, 64)); Y = lambda a, b: np.moveaxis(X[:, np.rint(a).astype(int) % 64, np.rint(b).astype(int) % 64], 0, -1); bad = abs(rows(lambda p: put(.05 * (Y(p[..., 0] + 1, p[..., 1]) - Y(p[..., 0] - 1, p[..., 1])), .05 * (Y(p[..., 0], p[..., 1] + 1) - Y(p[..., 0], p[..., 1] - 1))), x)).max()
    print('exact: строки суммы четырёх функций, размах 0.1 и 0.5: %.0e, %.0e; общие имена, центральная разность, размах 0.1: %.0e' % (*out, bad)); return max(out) < 1e-10 and bad > 1e-3
def modul():
    ok = True; k = 2 * np.pi / 5; a = E0[:, 0] + .5 * E0[:, 1]
    for th in (.02, .01):
        for w in (50., 200., 800.):
            x = np.zeros((40, 4)); x[:, 0] = np.arange(40) + .7 * w // 1; x[:, 1] = .6 * w // 1; X = lambda p, q: np.exp(-(p**2 + q**2) / w**2) * np.sin(k * p) / np.sin(k)
            r = abs(rows(lambda p: put(th / 2 * (X(p[..., 0] + 1, p[..., 1]) - X(p[..., 0] - 1, p[..., 1]))[..., None] * a, th / 2 * (X(p[..., 0], p[..., 1] + 1) - X(p[..., 0], p[..., 1] - 1))[..., None] * a), x)).max() * w / th
            print('modul: размах %g, ширина %g шагов: строка * ширина / размах = %.3f' % (th, w, r)); ok &= .01 < r < 20
    return ok
if __name__ == '__main__': r = [symbol(), exact(), modul()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
