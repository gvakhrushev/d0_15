# -*- coding: utf-8 -*-
"""К SHORT_WAVES_RU.md. exact: при двух координатах записи с K = 0, Phi = 0, y = 0 и любыми волнами имён вдоль осей точны, при трёх уже нет.
grow: волны имён, несущие Phi, на каждом измельчении требуют всё большей ряби (только алгебра леммы 1 B10г)."""
import itertools, sys
import numpy as np
from rows import site_rows
from review_b9 import ETA, PR

class Two:
    def __init__(s, E, W): s.E, s.W = E, W                  # W: список (k, a, фаза, размах)
    def e(s, p): return s.E @ (np.eye(4) + sum(d * np.cos(p @ k + f)[..., None, None] * a for k, a, f, d in s.W))
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))

def exact():
    rng = np.random.default_rng(3); E = np.eye(4) + .2 * rng.normal(size=(4, 4)); x = rng.integers(-5, 6, (20, 4)).astype(float)
    big = lambda W: max(abs(q).max() for q in site_rows(Two(E, W), x, 1., ETA))
    line = lambda l: (rng.uniform(.3, 2.8) * np.array(l, float), np.outer(rng.normal(size=4), l), rng.uniform(0, 6), .05)
    two = [line(l) for l in ((1, 0, 0, 0), (0, 1, 0, 0), (1, 1, 0, 0), (1, -1, 0, 0))]
    three = [line(l) for l in ((1, 1, 0, 0), (0, 1, 1, 0), (1, 0, 1, 0))]
    bad = [(np.array([1.3, .7, 0, 0]), np.outer(rng.normal(size=4), [1, -.4, 0, 0]), 0., .05)]
    a, b, c = big(two), big(three), big(bad)
    print(f'exact: четыре волны имён, две координаты: наибольшая строка {a:.1e}; три волны, три координаты: {b:.1e}; случайная волна: {c:.1e}')
    return a < 1e-12 and b > 1e-5 and c > 1e-4

Q = [np.pi * np.array(n) for n in itertools.product((0, 1), repeat=2)]
def wave(k):
    """Единственная волна имён с zeta в плоскости двух координат вне линий: a^m_n = zeta^m s_n, phi = -sum s zeta."""
    s = np.sin(k); w = s * (2 + (np.cos(k / 2)**2).sum() - np.cos(k / 2)**2); z = np.array([w[1], -w[0]]); v = np.r_[np.outer(z, s).ravel(), -(s @ z)]
    return v / np.linalg.norm(v)
def ripple(k):
    V = np.array([wave(k / 2 + q) for q in Q]).T; v = wave(k); c = np.linalg.solve(V[[0, 1, 2, 4]], v[[0, 1, 2, 4]]); return c, abs(V @ c - v).max()
def need(k, L):
    if not L: return 1.
    c, r = ripple(k); assert r < 1e-6; return np.sqrt(sum(a * a * need(k / 2 + q, L - 1)**2 for a, q in zip(c, Q)))
def grow():
    rng = np.random.default_rng(1); K = rng.uniform(-np.pi, np.pi, (400, 2)); print('grow: измельчений | наименьшая и срединная рябь на единицу волны, 400 частот'); m = []
    for L in (1, 2, 3, 4): z = [need(k, L) for k in K]; m.append(min(z)); print(f'   {L} | {min(z):.3g} {np.median(z):.3g}')
    return m[0] > 1 and m[1] > 4 and m[2] > 2 * m[1] and m[3] > 2 * m[2]
if __name__ == '__main__':
    ok = all([exact(), grow()]); print('все ожидания выполнены:', ok); sys.exit(0 if ok else 1)
