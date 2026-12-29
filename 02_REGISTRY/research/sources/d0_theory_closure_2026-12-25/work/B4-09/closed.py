# -*- coding: utf-8 -*-
"""К CLOSED_RU.md. Матрица строк мешающего блока в замкнутом виде через метрику в именах; сверка с петлями; тождество для J;
волна на диагонали и на оси; прочие блоки; исключённые метрики."""
import sys, itertools
import numpy as np
import sympy as sp
from two_scales import matrix
from review_b9 import ETA, PR
from levels import Rows, sector, plane, gain, frame, SP
# порядок: a00 a01 a10 a11 h2 h3 phi | K0 K1 x2^0 x2^1 x3^0 x3^1 z0 z1. K делено на корень |det|, G = -g.
def closed(G, k, m=np):
    I = 1j if m is np else sp.I; s = [m.sin(q) for q in k]; co = [m.cos(q) for q in k]; c = [m.cos(q / 2) for q in k]; h = [m.sin(q / 2) for q in k]; C = [q**2 for q in c]
    M = np.zeros((15, 15), complex if m is np else object); X2, X3, Z = 9, 11, 13; J = {0: (1, -1), 1: (0, 1)}  # x^m и z^m сцеплены со столбцами a_{1-m, r}
    for q in (0, 1):
        n, sg = 1 - q, (1 if q == 0 else -1)
        for col, v, w in ((2 * n, s[1], C[0]), (2 * n + 1, -s[0], C[1])):
            M[X2 + q, col] = M[X3 + q, col] = I * sg * v / 2; M[col, X2 + q] = I * sg * v / 2; M[col, X3 + q] = -I * sg * v / 2
            M[Z + q, col] = I * sg * v * w / 4; M[col, Z + q] = -I * sg * v * w / 4
        M[X2 + q, 5] = M[X3 + q, 4] = -I * s[q] / 2; M[4, X3 + q] = I * s[q] / 2; M[5, X2 + q] = -I * s[q] / 2
        M[Z + q, 4] = M[Z + q, 5] = -I * s[q] / 4; M[4, Z + q] = M[5, Z + q] = I * s[q] / 4
        f = I * s[q] * (2 + C[1 - q]) / 4; M[Z + q, 6] = -f; M[6, Z + q] = f
        for p in (0, 1):
            M[X2 + q, X3 + p] = G[q][p] / 2; M[X3 + q, X2 + p] = -G[q][p] / 2; M[X2 + q, Z + p] = M[X3 + q, Z + p] = G[q][p] * co[p] / 4
            M[Z + q, X3 + p] = G[q][p] * co[q] / 4; M[Z + q, X2 + p] = -G[q][p] * co[q] / 4
        a, b = -c[0] * G[1][q] / 2, c[1] * G[0][q] / 2
        for x, t in ((X2, -1), (X3, 1)): M[x + q, 7], M[x + q, 8] = a, b; M[7, x + q], M[8, x + q] = t * a, t * b
        a, b = h[0] * s[1] * G[0][q] / 8 - c[0] * co[1] * G[1][q] / 4, c[1] * co[0] * G[0][q] / 4 - h[1] * s[0] * G[1][q] / 8
        M[Z + q, 7], M[Z + q, 8] = a, b; M[7, Z + q], M[8, Z + q] = a, b
    for r in (4, 5): M[r, 7], M[r, 8] = -I * s[1] * c[0] / 2, I * s[0] * c[1] / 2; M[7, r], M[8, r] = I * s[1] * c[0] / 2, -I * s[0] * c[1] / 2
    return M
def loops(E, space, k):
    """Тот же блок с петель, в именах."""
    M = Rows.block(type('o', (), {'idx': sector(space)})(), E, np.array(k)); f = [1, 2] if space else [0, 1]; Z = E[np.ix_(f, [0, 1])]; D = abs(np.linalg.det(Z)); T = np.eye(15)
    for i in (9, 11, 13): T[i:i + 2, i:i + 2] = Z
    T[7, 7] = T[8, 8] = D; L = np.ones(15); R = np.ones(15)
    if not space: L[[7, 8, 9, 11]] = -1; R[9:11] = -1  # знаки рамки: одно направление времени
    A = T.T @ (L[:, None] * M * R) @ T / D
    for r in (0, 1): A[7 + r] *= np.exp(-.5j * k[r])
    return A
def compare():
    rng = np.random.default_rng(0); w = 0
    for g in ((-1, 0, -1), (-1.3, -.35, -.8), (-1, .4, -2)):
        E = plane(*g); G = -np.array([[g[0], g[1]], [g[1], g[2]]])
        for _ in range(3): k = rng.uniform(-np.pi, np.pi, 2); w = max(w, abs(loops(E, 1, k) - closed(G, k)).max())
    v = 0
    for i in (1, 2, 5):
        E = frame(np.random.default_rng(i), 0); g = (E.T @ ETA @ E)[:2, :2]
        for _ in range(3): k = rng.uniform(-np.pi, np.pi, 2); v = max(v, abs(loops(E, 0, k) - closed(-g, k)).max())
    print(f'compare: наибольшее расхождение с петлями на 9 частотах и 3 метриках: пространство {w:.1e}, время и пространство {v:.1e}'); return w < 1e-7 and v < 1e-7
def identity():
    k0, k1, a, b, d = sp.symbols('k0 k1 G00 G01 G11', real=True); M = sp.Matrix(closed([[a, b], [b, d]], (k0, k1), sp)); s0, s1 = sp.sin(k0), sp.sin(k1); C0, C1 = sp.cos(k0 / 2)**2, sp.cos(k1 / 2)**2
    A = lambda q: (M.row(9 + q) + M.row(11 + q)) / 2; R = s0 * (C1 * A(1) - 2 * M.row(14)) - s1 * (C0 * A(0) - 2 * M.row(13)); J = sp.I * s0 * s1 * (C0 - C1) / 2
    ok = all(sp.simplify(R[j] - v) == 0 for j, v in enumerate((J, 0, 0, J))) and sp.simplify(R[6] - J) == 0; print('identity: в сочетании строк a и phi входят только через J = a00 + a11 + phi:', ok)
    x, B = sp.symbols('x beta', real=True); T = sp.tan(x / 2); out = []
    for nm, kk, z, C, h in (('диагональ', (x, x), (B, -B), sp.cos(x / 2)**2, sp.I * T * (a - d) / 8 * B), ('ось', (x, 0), (0, B), 1, sp.I * T * b / 4 * B)):
        N = M.subs({k0: kk[0], k1: kk[1]}, simultaneous=True); v = sp.zeros(15, 1); v[4] = v[5] = h
        for q in (0, 1): v[13 + q] = z[q]; v[11 + q] = -C * z[q] / 4; v[9 + q] = C * z[q] / 4
        r = N * v; out.append(all(sp.simplify(sp.expand_trig(r[i].rewrite(sp.cos).subs(x, 2 * sp.atan(sp.Symbol('t', positive=True))))) == 0 for i in range(9)))
        if nm == 'ось':
            val = sp.simplify((R.subs({k1: 0}) * v)[0] / sp.sin(x)); print('   ось: правая часть тождества, делённая на s0:', sp.simplify(val))
    print('   волна с растяжением i rho tg(k/2) beta решает девять строк без имён (диагональ, ось):', out); return ok and all(out)
def chain():
    u2, t, c, rho = sp.symbols('u2 t c rho'); v2 = 1 - u2; b0, b1 = t * (4 * v2 - 3), t * (3 - 4 * u2)
    e1 = sp.simplify((b0 + b1) / (4 * u2 * v2) - b0 / u2 - b1 / v2); e2 = sp.factor(sp.simplify(u2 * b0 - v2 * b1 - 4 * u2 * v2 / (v2 - u2) * (b0 + b1))); print('chain: ось: первое равенство', e1, '; второе требует нуля', e2); return e1 == 0 and sp.simplify(e2 + t * (8 * u2 * v2 + 3)) == 0
def others():
    """Остальные три блока по отдельности: ранг и наименьшее ненулевое сингулярное число."""
    rng = np.random.default_rng(4); ok = True
    for nm, E, space in (('пространство', plane(-1.3, -.35, -.8), 1), ('время и пространство', frame(np.random.default_rng(1), 0), 0)):
        gi = np.linalg.inv((E.T @ ETA @ E)[:2, :2]); m = np.roots([gi[1, 1], 2 * gi[0, 1], gi[0, 0]]) if not space else [0, 0]; I = sector(space); f = [1, 2] if space else [0, 1]; o = [i for i in range(4) if i not in f]
        B = [[4 * a + 2 + i for a in (0, 1)] + [4 * (2 + i) + r for r in (0, 1)] + [17 + 6 * r + PR.index(tuple(sorted((b, a)))) for r in (0, 1) for a in f] + [17 + 6 * (2 + i) + PR.index(tuple(f)), 17 + 6 * (3 - i) + PR.index(tuple(o)), 41 + b] for i, b in enumerate(o)]
        T = [j for j in range(45) if j not in I + B[0] + B[1]]; w = [[], [], [], []]
        for i in range(24):
            k = rng.uniform(-np.pi, np.pi, 2)
            if i % 4 == 1: k[1] = k[0] + 1e-3
            if i % 4 == 2: k[1] = 1e-3
            if i % 4 == 3 and not space: x = rng.uniform(.3, 1.) * min(1, 1 / abs(m[0])); k = np.arcsin([x, m[0].real * x])
            A = matrix(E, np.r_[k, 0, 0]); n = np.linalg.norm(np.sin(k)); n = min(n, n**2)
            for c, (S, r) in enumerate(((B[0], 8), (B[1], 8), (T, 7))): q = np.linalg.svd(A[np.ix_(S, S)], compute_uv=False); w[3].append(q[r]); w[c].append((q[r - 1] / n, i % 4))
        lo = [min(v for v, _ in w[c]) for c in range(3)]; print(f'others: {nm}: два векторных блока 11 x 11 ранга 8, блок 8 x 8 ранга 7; наименьшее ненулевое число / min(|s|, |s|^2): ' + ' '.join('%.1e' % v for v in lo) + f'; лишние не больше {max(w[3]):.0e}'); ok &= min(lo[:2]) > 1e-3 and max(w[3]) < 1e-8 and (not space or lo[2] > 1e-3)
    return ok
if __name__ == '__main__':
    r = [compare(), identity(), chain(), others()]; print('все ожидания выполнены:', all(r)); sys.exit(0 if all(r) else 1)
