# -*- coding: utf-8 -*-
"""К JITTER_RU.md. shift: дрожание имён в одном направлении zeta вдоль всех 40 осей точно. pairs: у каких пар осей есть источник.
elliptic: оценка связи и y сверх поворота рамки строками одного уровня портится около линий ровно в одном направлении.
spiral: плоская метрика близка к постоянной, а рамка, в которой связи нет, поворачивается без границы; что видят строки сетки."""
import itertools, sys
import numpy as np
from rows import site_rows
from review_b9 import ETA, PR
from two_scales import matrix
from ripple import Two
from cross import source
from near_line import family
import near_line
near_line.SG = -1.
AX = [l for l in itertools.product((-1, 0, 1), repeat=4) if any(l) and next(v for v in l if v) > 0]
def shift():
    rng = np.random.default_rng(0); E = np.eye(4) + .2 * rng.normal(size=(4, 4)); x = rng.integers(-5, 6, (20, 4)).astype(float); z = rng.normal(size=4); r = []
    for par in (1, 0):
        W = [(rng.uniform(.3, 2.8) * np.array(l, float), np.outer(z if par else rng.normal(size=4), l), rng.uniform(0, 6), .01) for l in AX]
        r.append(max(abs(q).max() for q in site_rows(Two(E, W), x, 1., ETA)))
    print('shift: 40 осей, одно направление: наибольшая строка %.1e; разные направления: %.1e' % tuple(r)); return r[0] < 1e-13 and r[1] > 1e-4
def kinds(a, b): return len({(min((p, q), (-p, -q))) for p, q in zip(a, b) if p or q})
def pairs():
    rng = np.random.default_rng(1); E = np.eye(4) + .2 * rng.normal(size=(4, 4)); P = list(itertools.combinations(AX, 2)); free = sum(kinds(a, b) <= 2 for a, b in P); lo, hi = 9., 0.
    z = rng.normal(size=(2, 4))
    for i in rng.choice(len(P), 60, replace=False):
        a, b = P[i]; A, B = np.array(a, float), np.array(b, float); s = np.linalg.norm(source(E, 1.3 * A, np.outer(z[0], A), .8 * B, np.outer(z[1], B)))
        if kinds(a, b) <= 2: hi = max(hi, s)
        else: lo = min(lo, s)
    print(f'pairs: пар осей {len(P)}, без источника по правилу {free}; проверено 60 случайных, наибольший источник у них {hi:.1e}, наименьший у остальных {lo:.1e}'); return hi < 1e-9 and lo > 1e-4
def geo(E, k):
    """Два наибольших усиления: (связь, y) сверх поворота рамки на единицу невязки всех строк одного уровня."""
    M = matrix(E, k); U, s, V = np.linalg.svd(M); r = int((s > 1e-9).sum()); X = V[:r].conj().T / s[:r]; R = family(E, k)[17:, :6]
    R = np.linalg.qr(R)[0]; return np.linalg.svd((np.eye(28) - R @ R.conj().T) @ X[17:], compute_uv=False)[:2]
def elliptic():
    rng = np.random.default_rng(2); ok = True; perm = np.eye(4)[:, [1, 2, 0, 3]]
    print('elliptic: усиление невязки одного уровня, умноженное на вес; наибольшее по 24 частотам: худшее направление | второе направление')
    for nm, S in (('две пространственные, вес |s|^2', perm), ('время и пространство, вес |g^-1(s,s)|', np.eye(4))):
        E = (np.eye(4) + .08 * rng.normal(size=(4, 4))) @ S; gi = np.linalg.inv(E.T @ ETA @ E); v = []
        K = [np.r_[rng.uniform(-np.pi, np.pi, 2), 0, 0] for _ in range(20)] + [np.array([1.3, 1.3 + d, 0, 0]) for d in (.1, 1e-3)] + [np.array([d, .7 * d, 0, 0]) for d in (.3, .1)]
        for k in K: s = np.sin(k); v.append(geo(E, k) * (s @ s if S is perm else abs(s @ gi @ s)))
        v = np.array(v); print(f'   {nm}: {v[:, 0].max():.3g} | {v[:, 1].max():.3g}; около линии при d = 0,1 и 0,001: {v[20, 0]:.3g}, {v[21, 0]:.3g} | {v[20, 1]:.3g}, {v[21, 1]:.3g}')
        ok &= v[21, 0] > 50 * v[20, 0] and (S is not perm or v[:, 1].max() < 200)
    return ok
class Spiral:
    """X = z |z|^{i c} в плоскости двух пространственных имён 1, 2; центр между узлами."""
    def __init__(s, c, h): s.c, s.h = c, h
    def e(s, p):
        z = p[..., 1] - .5 * s.h + 1j * (p[..., 2] - .5 * s.h); w = np.exp(1j * s.c * np.log(abs(z))); fz = w * (1 + .5j * s.c); fb = w * .5j * s.c * z / z.conj()
        a, b = fz + fb, 1j * (fz - fb); O = np.zeros(p.shape + (4,)); O[..., 0, 0] = O[..., 3, 3] = 1; O[..., 1, 1], O[..., 2, 1], O[..., 1, 2], O[..., 2, 2] = a.real, a.imag, b.real, b.imag; return O
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
def spiral():
    ok = True
    for c in (.2, .05):
        F = Spiral(c, 1e-9); t = np.linspace(0, 6.28, 500); p = np.zeros((500, 4)); p[:, 1], p[:, 2] = np.cos(t), np.sin(t); e = F.e(p); g = np.swapaxes(e, 1, 2) @ ETA @ e; d = abs(g - ETA).max()
        out = []
        for n in (1, 4, 16, 64):
            x = np.zeros((1, 4)); x[0, 1] = n; r = site_rows(Spiral(c, 1.), x, 1., ETA); out.append(max(abs(q).max() for q in r) * n**2)
        print(f'spiral: c = {c}: метрика отличается от постоянной на {d:.3f}; поворот рамки от r = 1 до 1e-12: {c * np.log(1e12):.2f}; наибольшая строка, умноженная на r^2, при r = 1, 4, 16, 64 шагов: ' + ' '.join('%.1e' % v for v in out)); ok &= d < 1.5 * c and max(out) > 10 * out[-1]
    return ok
if __name__ == '__main__':
    r = [shift(), spiral(), elliptic(), pairs()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
