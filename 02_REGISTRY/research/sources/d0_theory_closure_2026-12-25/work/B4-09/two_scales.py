# -*- coding: utf-8 -*-
"""К LIMIT_L2_RU.md. diff: разность двух мерок, 29 чисел; full: одна мерка, 45 чисел, всё снято с петель rows.py; spikes: выбросы в новых узлах."""
import sys, itertools
from fractions import Fraction as Fr
import numpy as np
from rows import site_rows
from review_b9 import ETA, PR, GEN, symmetric_form

class Wave:
    """Постоянный репер плюс малая волна всех чисел, шаг 1. Места ребра берутся в середине."""
    def __init__(s, E, k, a, ph, w, y, d): s.E, s.k, s.a, s.ph, s.w, s.Y, s.d = E, k, a, ph, w, y, d
    def f(s, p): return np.exp(1j * (p @ s.k))
    def e(s, p): return s.E + s.d * (s.f(p)[..., None, None] * (s.E @ s.a)).real
    def phi(s, p, a): return s.d * (s.f(p) * s.ph).real
    def y(s, p, a): return s.d * (s.f(p)[..., None] * s.Y).real
    def K(s, p, r, a): return s.d * (s.f(p)[..., None, None] * s.w[np.broadcast_to(r, p.shape[:-1])]).real
def unpack(v): v = v.astype(complex); return v[:16].reshape(4, 4), v[16], np.einsum('rp,pab->rab', v[17:41].reshape(4, 6), GEN), v[41:]
def matrix(E, k, d=1e-5):
    """Линейные строки: репер (в столбцах E), мерка, связь, y."""
    M = np.zeros((45, 45), complex); x = np.zeros((1, 4))
    for j in range(45):
        v = np.zeros(45); v[j] = 1; out = []
        for ph in (1, -1j):
            r = [site_rows(Wave(E, k, *unpack(ph * v), t), x, 1., ETA) for t in (d, -d)]; ge, gK, gP, gy = [(a - b) / (2 * d) for a, b in zip(*r)]
            out.append(np.r_[(E.T @ ge[0]).ravel(), gP[0], [gK[0, 0, r][a, b] for r in range(4) for a, b in PR], gy[0, 0]])
        M[:, j] = out[0] + 1j * out[1]
    return M
def energy(E, k, v, d=1e-3):
    """Средняя по фазе строка репера второго порядка на волне v, все 16 чисел."""
    s = 0; x = np.zeros((1, 4))
    for ph in np.exp(2j * np.pi * np.arange(6) / 6):
        for t in (d, -d): s = s + site_rows(Wave(E, k, *unpack(ph * v), t), x, 1., ETA)[0][0]
    return s / 12 / d**2

def poly3(c0, c1, c2): return 8 * c0 * (1 - c1) * (4 + c0 + c2) + (4 + c1 + c2) * (15 * c1**2 - 2 * c1 - 1)
def border(p, k):
    C = np.cos(k / 2)**2; f = np.sin(k) * (C.sum() - C); N = symmetric_form(1 / p, k); return -np.linalg.det(np.block([[N, f[:, None]], [f[None], np.zeros((1, 1))]]))
def diff():
    rng = np.random.default_rng(0); I = [*range(16, 45)]; rat = []
    for t in range(6):
        g = rng.uniform(.5, 2, 4) * [1, -1, -1, -1]
        if t % 3 == 0: E = np.diag(np.sqrt(abs(g))); G0 = g
        k = rng.uniform(-3, 3, 4); M = matrix(E, k)[np.ix_(I, I)]; C = np.cos(k / 2); rat.append(abs(np.linalg.det(M) / (np.prod(C)**12 * border(1 / G0, k))))
    print('   |det 29| с петель / (произведение cos^12 * окаймлённый det N): на двух реперах по 3 частоты', ' '.join('%.8g' % v for v in rat), flush=True)
    a = np.array([.9, 1.7, -2.2, 0.]); r = []
    for eps in (1e-3, 1e-4, 1e-5):
        c = np.cos(a); k = a; D = lambda q: border(np.array([1, eps * q[0], eps * q[1], 1.]), k); u, v = D((1, 2)), D((2, 1)); r.append((2 * v - u) / (2 * u - v))
    lead = lambda c0, c1, c2: poly3(c0, c1, c2) * (1 + c1) / (1 - c1)
    print('   три дрожащих направления, ведущий член при p1 и при p2: отношение с формы', ' '.join('%.6f' % v for v in r), 'по формуле %.6f' % (lead(c[0], c[1], c[2]) / lead(c[0], c[2], c[1])))
    worst = {}
    for n in (3, 5, 7, 9, 15):
        m = 9.
        for j in itertools.product(range(n), repeat=3):
            if all(j): m = min(m, max(abs(poly3(*np.cos(2 * np.pi * np.array(q) / n))) for q in itertools.permutations(j)))
        worst[n] = round(float(m), 3)
    print('   три направления, наименьшее по частотам наибольшее значение многочлена (6 перестановок):', worst)
    m = 9.
    for t in range(3):
        E = np.eye(4) + .25 * rng.normal(size=(4, 4))
        for u in range(8):
            n = rng.choice([3, 5, 7]); j = rng.integers(0, n, 4); j = j if u % 2 else j[0] * rng.integers(-1, 2, 4)
            if (j % n).any(): m = min(m, np.linalg.svd(matrix(E, 2 * np.pi * j / n)[np.ix_(I, I)])[1][-1])
    print(f'   три косых репера, точки порядка 3, 5, 7, в том числе на линиях равных модулей: наименьшее сингулярное число 29 x 29 = {m:.1e}')

def full():
    rng = np.random.default_rng(1); dims = {}; en = 0; ctrl = 0
    for t in range(3):
        E = np.eye(4) + .25 * rng.normal(size=(4, 4))
        for u in range(5):
            n = rng.choice([3, 5, 7]); j = rng.integers(0, n, 4); j = j if u % 2 else rng.integers(1, n) * rng.integers(-1, 2, 4)
            if not (j % n).any(): continue
            eq = len({min(v % n, -v % n) for v in j if v % n}) == 1; k = 2 * np.pi * j / n; _, s, V = np.linalg.svd(matrix(E, k)); r = int((s < 1e-7 * s[0]).sum()); dims.setdefault('линия' if eq else 'вне линий', set()).add(r)
            for q in range(2): v = V[-r:].conj().T @ rng.normal(size=r); v /= np.linalg.norm(v); en = max(en, abs(energy(E, k, v)).max()); w = rng.normal(size=45); ctrl = max(ctrl, abs(energy(E, k, w / np.linalg.norm(w))).max())
    print('   размерности решений в точках нечётного порядка:', dims, '; наибольший вклад решения в строку репера %.1e, у случайной волны %.1e' % (en, ctrl))
    E = np.eye(4) + .25 * rng.normal(size=(4, 4)); print('   15 частот из 0 и pi: связь чисел (e, Phi) с y и друг с другом %.1e' % max(max(abs(M[:17, 41:]).max(), abs(M[:17, :17]).max()) for M in (matrix(E, np.pi * np.array(q)) for q in itertools.product((0, 1), repeat=4) if any(q))))

def spikes():
    """E = сумма выбросов высоты h_i в узлах, новых на уровне i. Производная предела нуль почти всюду. Точный счёт средних степеней разностей вдоль одной оси."""
    print('   уровень: среднее |dE|^p при p = 2, 3, 4, 5')
    for J in (2, 4, 6, 8, 12):
        n = 2**J; tot = {p: Fr(0) for p in (2, 3, 4, 5)}                            # ребро соединяет чётный узел (уровень i < J или J) и нечётный по этой оси
        cnt = {i: Fr(2**(4 * i) - (2**(4 * (i - 1)) if i else 0), 2**(4 * J)) for i in range(J + 1)}     # доля узлов каждого уровня
        # у узла уровня i < J оба соседа вдоль оси имеют уровень J; остальные рёбра соединяют узлы уровня J
        for p in tot:
            for i in range(J): tot[p] += 2 * cnt[i] * (Fr(2**(J - i)) - 1)**p
        print(f'   {J:2}:', ' '.join('%.4g' % float(v) for v in tot.values()))
if __name__ == '__main__': globals()[sys.argv[1]]()
