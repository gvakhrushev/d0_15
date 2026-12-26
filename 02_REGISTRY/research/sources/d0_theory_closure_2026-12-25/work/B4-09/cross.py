# -*- coding: utf-8 -*-
"""К NONLINEAR_RU.md. Две волны имён вдоль разных осей сетки при трёх координатах: источник второго порядка в строках
и какую его долю нельзя погасить поправкой, общей для уровней 0..L при сохранённых e, Phi, повороте старого ребра и y."""
import itertools, sys
import numpy as np
from rows import site_rows
from review_b9 import ETA, PR
from two_scales import matrix
from ripple import Two
def vec(E, r): ge, gK, gP, gy = r; return np.r_[(E.T @ ge[0]).ravel(), gP[0], [gK[0, 0, q][a, b] for q in range(4) for a, b in PR], gy[0, 0]]
def source(E, k1, a1, k2, a2, d=1e-2):
    x = np.zeros((1, 4)); S = 0; P = 2 * np.pi * np.arange(4) / 4
    for f1, f2 in itertools.product(P, P): S = S + vec(E, site_rows(Two(E, [(k1, a1, f1, d), (k2, a2, f2, d)]), x, 1., ETA)) * np.exp(-1j * (f1 + f2))
    return S / 8 / d**2
N8 = list(itertools.product((0, 1), repeat=3))
def link(m, q):
    C = np.zeros((45, 45)); C[range(17), range(17)] = 1; C[range(41, 45), range(41, 45)] = 2
    for r in range(4): C[range(17 + 6 * r, 23 + 6 * r), range(17 + 6 * r, 23 + 6 * r)] = 2 * np.cos(q[r] / 2) * ((-1)**m[r] if r < 3 else 1)
    return C
def rest(E, k, S0, S1):
    """S1: {частота ряби: источники}. Рябь самих двух волн имён входит с любыми весами, сумма весов равна 1."""
    M = matrix(E, k); s0 = np.linalg.norm(S0); one = np.linalg.norm(M @ (np.linalg.pinv(M, rcond=1e-8) @ S0) - S0) / s0
    n = 45 * 9; R = np.zeros((n + 46, n + 4), complex); b = np.zeros(n + 46, complex); R[:45, :45] = M; b[:45] = -S0; R[n:n + 45, :45] = -np.eye(45)
    for i, m in enumerate(N8): q = k / 2 + np.pi * np.r_[m, 0]; c = slice(45 * (i + 1), 45 * (i + 2)); R[c, c] = matrix(E, q); R[n:n + 45, c] = link(m, q)
    for j, (m, v) in enumerate(S1): i = N8.index(m); R[45 * (i + 1):45 * (i + 2), n + j] += v
    R[-1, n:] = 1e3; b[-1] = 1e3; out = []
    for fix in (True, False):
        A = R.copy()
        if fix: A[:-1, n + 1:] = 0; A[-1, n + 1:] = 0
        w = np.linalg.lstsq(A, b, rcond=1e-10)[0]; out.append(np.linalg.norm(A @ w - b) / s0)
    return [one] + out
def main():
    rng = np.random.default_rng(5); ok = True; print('оси волн | источник | непогашенная доля: один уровень | два уровня | два уровня, рябь самих волн любая')
    for l1, l2 in (((1, 0, 0), (0, 1, 0)), ((1, 0, 0), (0, 1, 1)), ((1, 1, 1), (1, 1, -1)), ((1, 1, 0), (0, 1, 1)), ((1, 1, 1), (1, -1, 0)), ((1, 1, 0), (1, 0, -1))):
        E = np.eye(4) + .2 * rng.normal(size=(4, 4)); a, b = (np.r_[l, 0].astype(float) for l in (l1, l2)); z1, z2 = rng.normal(size=(2, 4)); t1, t2 = 1.3, .8
        A1, A2 = np.outer(z1, a), np.outer(z2, b); S0 = source(E, t1 * a, A1, t2 * b, A2); s = np.linalg.norm(S0)
        if s < 1e-7: print(l1, l2, '| %.1e | источника нет' % s, flush=True); continue
        # cos(pi l.x) на узлах: сдвиг частоты вдоль оси на pi меняет знак sin, столбец a остаётся zeta (x) l
        S1 = [(tuple(int(v) % 2 for v in (i * a + j * b)[:3]), source(E, (t1 / 2 + np.pi * i) * a, A1, (t2 / 2 + np.pi * j) * b, A2)) for i in (0, 1) for j in (0, 1)]
        r = rest(E, t1 * a + t2 * b, S0, S1); print(l1, l2, '| %.2e | %.1e | %.1e | %.1e' % (s, *r), flush=True); ok &= r[0] < 1e-6 and r[2] > 1e-3
    return ok
if __name__ == '__main__': sys.exit(0 if main() else 1)
