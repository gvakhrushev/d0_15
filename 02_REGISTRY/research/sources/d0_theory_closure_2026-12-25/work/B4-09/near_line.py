# -*- coding: utf-8 -*-
"""К NONLINEAR_RU.md. growth: точная формула роста волн имён, несущих Phi. margin: оценка части волны сверх имён и поворотов
через невязку строк на нескольких уровнях, в том числе около линий |k0| = |k1| и k1 = 0. Строки с петель rows.py."""
import itertools, sys
import numpy as np
from review_b9 import GEN, ETA
from two_scales import matrix
from ripple import wave, Q
T = lambda p: (lambda x, y: (x + y) * (.8 * (x + y) + 2 * x * y - 4))(*np.cos(p))
def raw(k):
    s = np.sin(k); C = np.cos(k / 2)**2; z = np.array([s[1] * (2 + C[0]), -s[0] * (2 + C[1])]); return np.r_[np.outer(z, s).ravel(), -(s @ z)]
def growth():
    rng = np.random.default_rng(0); m = 0; g = []
    for k in rng.uniform(-np.pi, np.pi, (2000, 2)):
        m = max(m, abs(sum(T(k / 2 + q) * raw(k / 2 + q) for q in Q) - raw(k)).max()); p = k; c = 1.; n0 = np.linalg.norm(raw(k)); r = []
        for i in range(10): p = np.pi - abs(p) / 2; c *= abs(T(p)); r.append(c * np.linalg.norm(raw(p)) / n0)
        g.append([r[i] / 4.**(i + 1) for i in (0, 4, 9)])
    g = np.array(g).min(0); print(f'growth: ошибка формулы {m:.1e}; наименьшее (размах одной цепи)/4^L при L = 1, 5, 10: ' + ' '.join('%.2f' % v for v in g)); return m < 1e-12 and min(g) > .1

def family(E, k):
    """Повороты рамки и zeta (x) s при Phi = 0, столбцы ортонормированы."""
    B = []
    for i, G in enumerate(GEN):
        v = np.zeros(45, complex); v[:16] = (SG * np.linalg.inv(E) @ G @ E).ravel()
        for r in range(4): v[17 + 6 * r + i] = 2j * np.sin(k[r] / 2)
        B.append(v)
    for m in range(4): v = np.zeros(45, complex); a = np.zeros((4, 4)); a[m] = np.sin(k); v[:16] = a.ravel(); B.append(v)
    return np.array(B).T
SG = 1.
def margin(E, k, L, mu):
    idx = {}; n = 0
    for i in range(L + 1):
        for t in itertools.product(itertools.product((0, 1), repeat=2), repeat=i): idx[t] = n; n += 45
    R = []
    def freq(t):
        q = k.copy()
        for m in t: q = q / 2 + np.pi * np.r_[m, 0, 0]
        return q
    for t, j in idx.items():
        B = np.zeros((45, n), complex); B[:, j:j + 45] = matrix(E, freq(t)); R.append(B)
        if len(t) == L: B = np.zeros((45, n), complex); B[:, j:j + 45] = mu * np.eye(45); R.append(B); continue
        C = np.zeros((45, n), complex); C[:, j:j + 45] = -np.eye(45)
        for m in itertools.product((0, 1), repeat=2):
            c = idx[t + (m,)]; q = freq(t + (m,)); C[range(17), range(c, c + 17)] = 1; C[range(41, 45), range(c + 41, c + 45)] = 2
            for r in range(4): C[range(17 + 6 * r, 23 + 6 * r), range(c + 17 + 6 * r, c + 23 + 6 * r)] = 2 * np.cos(q[r] / 2) * ((-1)**m[r] if r < 2 else 1)
        R.append(1e3 * C)
    R = np.vstack(R); U, s, V = np.linalg.svd(R, full_matrices=False); N = np.linalg.qr(family(E, k))[0]; P = np.eye(45) - N @ N.conj().T
    X = (V.conj().T / s)[:45]; return np.linalg.norm(P @ X, 2), np.linalg.norm(X, 2)
def margins():
    global SG
    rng = np.random.default_rng(7); ok = True; E = np.eye(4) + .25 * rng.normal(size=(4, 4)); k = np.array([1.1, -.6, 0, 0]); best = []
    for SG in (1., -1.): best.append((abs(matrix(E, k) @ family(E, k)[:, :6]).max(), SG))
    e, SG = min(best); print(f'margin: повороты рамки решают строки с точностью {e:.1e}, множитель {SG}'); ok &= e < 1e-8
    print('частота | mu | наибольшая часть сверх имён и поворотов на единицу невязки | наибольшая вся волна')
    for nm, f in (('(1,3; 1,3 + d)', lambda d: [1.3, 1.3 + d, 0, 0]), ('(1,3; d)', lambda d: [1.3, d, 0, 0])):
        for d in (.3, .03, .003):
            for mu in (1e-2, 1e-4): a, b = margin(E, np.array(f(d)), 1, mu); print(f'{nm} d = {d} | {mu:.0e} | {a:.3g} | {b:.3g}', flush=True)
    return ok
if __name__ == '__main__': r = [growth(), margins()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
