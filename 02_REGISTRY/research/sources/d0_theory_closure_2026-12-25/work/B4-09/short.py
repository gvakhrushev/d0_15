# -*- coding: utf-8 -*-
"""К SHORT_NONLINEAR_RU.md. blocks: векторный и тензорный блоки в именах; ratio: доли Phi у четырёх частей; axis: рост Phi около оси;
phi: оценка Phi без границы на имена; light: волна h2 - h3 на световом конусе через несколько уровней."""
import itertools, sys
import numpy as np
from two_scales import matrix
from review_b9 import ETA, PR
from levels import MS, build, sector, plane, frame
from closed import closed
class Form:
    def __init__(s, G): s.G = np.array(G); s.idx = sector(1)
    def __call__(s, k): return closed(s.G, k)
def blocks():
    rng = np.random.default_rng(3); w = [0, 0]
    for E in (plane(-1, 0, -1), plane(-1.3, -.35, -.8), plane(-1, .4, -2)):
        Z = E[1:3, :2]; D = np.linalg.det(Z); G = Z.T @ Z
        for _ in range(3):
            k = rng.uniform(-np.pi, np.pi, 2); A = matrix(E, np.r_[k, 0, 0]); s, c = np.sin(k), np.cos(k / 2); ph = np.exp(-.5j * k)
            B = [2, 6, 8, 9] + [17 + 6 * r + PR.index((0, a)) for r in (0, 1) for a in (1, 2)] + [17 + 12 + PR.index((1, 2)), 17 + 18 + PR.index((0, 3)), 41]; T = np.eye(11); T[4:6, 4:6] = T[6:8, 6:8] = Z; L = T.T @ A[np.ix_(B, B)] @ T / D
            for r in (0, 1): L[4 + 2 * r:6 + 2 * r] *= ph[r]
            F = np.zeros((11, 11), complex)  # t0 t1 b0 b1 P0^0 P0^1 P1^0 P1^1 Q kappa y
            F[0, [5, 7, 9, 10]] = 1j * s[1] * c[0] / 2, -1j * s[0] * c[1] / 2, -1j * s[0] / 2, -1j * s[0] / 4; F[1, [4, 6, 9, 10]] = -1j * s[1] * c[0] / 2, 1j * s[0] * c[1] / 2, -1j * s[1] / 2, -1j * s[1] / 4
            F[4, [1, 7, 9, 10]] = -1j * s[1] * c[0] / 2, c[0] * c[1] / 2, c[0] / 2, c[0] / 4; F[5, [0, 6]] = 1j * s[1] * c[0] / 2, -c[0] * c[1] / 2; F[6, [1, 5]] = 1j * s[0] * c[1] / 2, -c[0] * c[1] / 2; F[7, [0, 4, 9, 10]] = -1j * s[0] * c[1] / 2, c[0] * c[1] / 2, c[1] / 2, c[1] / 4
            F[9, [0, 1, 4, 7, 10]] = -1j * s[0] / 2, -1j * s[1] / 2, c[0] / 2, c[1] / 2, .25; F[10, [0, 1, 4, 7, 9]] = 1j * s[0] / 4, 1j * s[1] / 4, -c[0] / 4, -c[1] / 4, -.25
            R = [0, 1, 4, 5, 6, 7, 9, 10]; C = [i for i in range(11) if i != 8]; w[0] = max(w[0], abs(L[np.ix_(R, C)] - F[np.ix_(R, C)]).max(), abs(abs(L[[2, 3], 8]) - abs(s[::-1]) / 2 / D).max())
            H = [11, 14] + [17 + PR.index((0, 3)), 23 + PR.index((0, 3))] + [29 + PR.index((a, 3)) for a in (1, 2)] + [35 + PR.index((0, a)) for a in (1, 2)]; T = np.eye(8); T[4:6, 4:6] = T[6:8, 6:8] = Z; N = T.T @ A[np.ix_(H, H)] @ T / D
            q = N[4:6] - N[6:8]; g = N[4:6] + N[6:8]; v = max(abs(q[:, 2:4]).max(), abs(abs(q[:, 4:6]) - abs(G) / 2).max(), abs(abs(q[:, 6:8]) - abs(G) / 2).max(), abs(abs(N[0, 4:6]) - abs(s) / 2).max(), abs(abs(N[1, 6:8]) - abs(s) / 2).max(), abs(q[:, 0] + q[:, 1] * np.sign((q[0, 0] / -q[0, 1]).real) * 1).max()); w[1] = max(w[1], v)
    print(f'blocks: векторный блок: строки без Q не зависят от метрики, расхождение {w[0]:.1e}; тензорный блок: {w[1]:.1e}'); return max(w) < 1e-6
rho = lambda x, y: (.8 * (x + y) + 2 * x * y - 4) / (8 * x * y)
def ratio():
    x, y = np.meshgrid(np.linspace(.005, 1, 400), np.linspace(.005, 1, 400)); r = [rho(a * x, b * y) for a in (1, -1) for b in (1, -1)]; S = sum(q**2 for q in r); print(f'ratio: сумма долей отличается от 1 на {abs(sum(r) - 1).max():.0e}; наименьшая наибольшая доля {np.max(np.abs(r), axis=0).min():.3f}; наименьшая сумма квадратов {S.min():.3f} (нужно больше 0,25)'); return S.min() > .3
def axis():
    m = []
    for x in np.linspace(.02, np.pi - .02, 400):
        u2, v2, c = np.sin(x / 4)**2, np.cos(x / 4)**2, np.cos(x / 2); A = np.array([[3, 3, 2, 2], [3, -3, -2, 2], [-u2, v2, -v2, u2]]); b = np.array([12 * c * c, 12 * c, -4 * c * np.sin(x / 2)**2]) / (4 * c * np.sin(x / 2)**2); W = np.array([u2, v2, v2, u2]); q = np.linalg.pinv(A / W) @ b; m.append(q @ q)
    print(f'axis: одно соотношение потеряно; наименьшая сумма квадратов долей Phi {min(m):.3f} (нужно больше 0,25)'); return min(m) > .26
def solve(M, k, L, rows, last, big):
    T, R = build(M, k, L); d = np.full(T.shape[1], 1e-11)
    if last: d[6::15] = 1 / big
    U, s, V = np.linalg.svd(np.vstack(R + [np.diag(d)]), full_matrices=False); return np.linalg.norm(rows @ (T @ (V.conj().T / s)), 2)
def phi():
    e = np.zeros((1, 15)); e[0, 6] = 1; ok = True
    for nm, G in (('пространство', [[1.3, .35], [.35, .8]]), ('время и пространство', [[-1.2, .3], [.3, .7]])):
        M = Form(G); b, w = [], []
        for f in (lambda d: (1.3, -.6 + d), lambda d: (1.3, 1.3 + d), lambda d: (1.3, d), lambda d: (2.0944, 2.0944 + d), lambda d: (.7, d)):
            for d in (.1, .01, .001): k = np.array(f(d)); w.append(solve(M, k, 2, e, 1, 1.)); b.append(solve(M, k, 2, e, 1, 1e4) / 1e4)
        print(f'phi: {nm}: Phi на уровне 0 не больше {max(w):.1f} при всех числах не больше 1; множитель при Phi через два уровня не больше {max(b):.3f} (нужно меньше 4)'); ok &= max(b) < 1
    return ok
def light():
    e = np.zeros((1, 15)); e[0, 4], e[0, 5] = 1, -1; ok = True; out = []
    for nm, G in (('общая', [[-1., .2], [.2, 2.]]), ('близкая к особой', [[-1.2, .3], [.3, .7]]), ('особая', [[-1., -.35], [-.35, .3]])):
        G = np.array(G); gi = np.linalg.inv(G); M = Form(G); r = {0: [], 1: [], 2: []}; S = np.roots([gi[1, 1], 2 * gi[0, 1], gi[0, 0]]).real
        for m in S:
            for x in np.linspace(.35, .95, 7) * min(1, 1 / abs(m)):
                for z in (0, 1e-3):
                    for t in (0, 1): k = np.arcsin([x, np.clip(m * x, -1, 1)]); k = np.array([k[0], np.pi - k[1] if t else k[1]]) + [0, z]; [r[L].append(solve(M, k, L, e, 0, 1)) for L in r]
        out.append(max(r[2])); print(f'light: {nm} метрика, наклоны светового конуса {S[0]:.3f} и {S[1]:.3f}: наибольшая h2 - h3 через 1, 2, 3 уровня: ' + ' '.join('%.3g' % max(r[L]) for L in r))
    return out[0] < 1e5 and out[2] > 1e9
if __name__ == '__main__':
    r = [blocks(), ratio(), axis(), phi(), light()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
