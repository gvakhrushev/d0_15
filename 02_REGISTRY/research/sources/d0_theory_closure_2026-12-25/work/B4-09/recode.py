"""К RECODE_RU.md. Те же узлы и те же буквы, но шагами сетки названы другие векторы решётки: столбцы целой матрицы A с det = +-1.
При K = y = 0 новые буквы e'(p) = e(A p) A. symbol: строки связи и y на волне имён w exp(ikx) при K = y = 0; наименьшее число по w для одной сетки и для набора переименований.
records: складка, плоская гладкая запись, запись со своей рамкой в каждом узле, запись с дрожащими именами; строки до и после переименования.
Запуск: recode.py"""
import sys, itertools
import numpy as np
from review_b9 import ETA, GEN
from rows import site_rows
from chain_gain import reper
from fold import Fold
from record_conditions import turn, names, inv
eta = np.array(ETA, float); I = np.eye(4); B = I + .15 * np.random.default_rng(3).normal(size=(4, 4))
def two(a): A = np.eye(4); A[:2, :2] = a; return A
S2 = [two(a) for a in ([[1, 0], [0, 1]], [[1, 1], [0, 1]], [[1, -1], [0, 1]], [[1, 0], [1, 1]], [[2, 1], [1, 1]], [[1, 1], [1, 2]])]
S4 = [I] + [I + s * np.outer(I[a], I[b]) for a, b in itertools.permutations(range(4), 2) for s in (1, -1)]
S4 += [A @ C for A, C in itertools.product(S4[1:], S4[1:]) if abs(A @ C).sum() <= 6 and abs(A @ C - I).max() > 0]
class Wave:
    """32 варианта волны w = E_ab cos или sin, вариант выбирается далёким сдвигом вдоль 0."""
    def __init__(s, E, k, d): s.E, s.k, s.d = E, k, d
    def e(s, p):
        n = np.floor((p[..., 0] + 500) / 1000).astype(int); q = p.copy(); q[..., 0] -= 1000. * n; t = q @ s.k; f = np.where(n % 2 == 0, np.cos(t), np.sin(t)); m = n // 2; W = np.zeros(p.shape + (4,)); np.put_along_axis(W.reshape(p.shape[:-1] + (16,)), m[..., None], (s.d * f)[..., None], -1); return s.E + W
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a): return np.zeros(p.shape[:-1] + (4, 4))
x32 = np.zeros((32, 4)); x32[:, 0] = 1000 * np.arange(32)
def sym(E, k):
    d = 1e-4; r = []
    for s in (d, -d): q = site_rows(Wave(E, k, s), x32, 1., eta); r.append(np.concatenate([32 * q[1].reshape(32, -1), 32 * q[3].reshape(32, -1)], 1))
    M = (r[0] - r[1]) / 2 / d; return (M[::2] + 1j * M[1::2]).T
def stack(E, k, L):
    out = []
    for A in L: M = sym(E @ A, A.T @ k); T = np.kron(I, A.T); out.append(M @ T)      # w' = w A, строками
    return np.concatenate(out)
def low(E, k, L): s = np.linalg.svd(stack(E, k, L), compute_uv=False); return s[-1]
class Re:
    """Запись R в новых именах; K берётся из рамки, если она есть."""
    def __init__(s, e, A, h, f=None): s.b, s.A, s.h, s.f = e, A, h, f
    def e(s, p): q = p @ s.A.T; return (s.f(q) if s.f else I) @ s.b(q) @ s.A
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
    def K(s, p, r, a):
        if not s.f: return np.zeros(p.shape[:-1] + (4, 4))
        d = I[np.broadcast_to(r, p.shape[:-1])] * s.h / 2; R = s.f((p - d) @ s.A.T) @ inv(s.f((p + d) @ s.A.T)); return 2 * np.linalg.solve(np.swapaxes(R + I, -1, -2), np.swapaxes(R - I, -1, -2)).swapaxes(-1, -2)
def smooth(p):
    D = np.zeros(p.shape + (4,)); D[...] = B; D[..., 1, 0] += .2 * np.cos(p[..., 0] + 2 * p[..., 1]); D[..., 1, 1] += .4 * np.cos(p[..., 0] + 2 * p[..., 1]); D[..., 2, 1] += .3 * np.sin(p[..., 1]); return D
if __name__ == '__main__':
    rng = np.random.default_rng(4); ok = True; E = B
    # миноры W = e^a ^ e^b: строка связи при K = y = 0 есть sum_cyc s(u) W(v, t) = 0, s(u) = sin(k.u), u, v, t столбцы A
    P = list(itertools.combinations(range(4), 2)); T3 = list(itertools.combinations(range(4), 3)); vals = np.arange(12) * np.pi / 6; ks = np.array(list(itertools.product(vals, repeat=4))); par = (np.arange(12) % 6 == 0); isp = np.array([all(q) for q in itertools.product(par, repeat=4)])
    def form(L):
        G = np.zeros((len(ks), 6, 6))
        for A in L:
            s = np.sin(ks @ A); M = np.zeros((len(ks), 4, 6))
            for n, tr in enumerate(T3):
                for c in range(3):
                    u, v, t = tr[c], tr[(c + 1) % 3], tr[(c + 2) % 3]
                    for m, (a, b) in enumerate(P): M[:, n, m] += s[:, u] * (A[a, v] * A[b, t] - A[b, v] * A[a, t])
            G += np.swapaxes(M, -1, -2) @ M
        return np.sqrt(np.maximum(np.linalg.eigvalsh(G)[:, 0], 0))
    a, b = form(S4[:1]), form(S4); i = int(np.argmin(np.where(isp, 9, b))); print('наименьшее при 6k/pi =', ks[i] * 6 / np.pi, end='; '); print('четыре координаты, %d волн с шагом pi/6: одна сетка, наименьшее число %.1e; %d переименований: вне точек чётности %.3f, в них %.1e' % (len(ks), a[~isp].max(), len(S4), b[~isp].min(), b[isp].max())); ok &= b[~isp].min() > .1
    w = 0.
    for _ in range(6):                                                  # формула строки против петель: e случаен, K = y = 0, коэффициент один на все места
        k = rng.uniform(-3, 3, 4); s0 = sym(B, k)[:96]; W = np.zeros((36, 16)); z = np.sin(k); R = np.zeros((16, 6, 4), complex)
        for m, (a_, b_) in enumerate(P):
            for q in range(16):
                d = np.zeros((4, 4)); d[q // 4, q % 4] = 1; R[q, m] = [sum(z[tr[c]] * ((d[a_, tr[(c + 1) % 3]] * B[b_, tr[(c + 2) % 3]] + B[a_, tr[(c + 1) % 3]] * d[b_, tr[(c + 2) % 3]]) - (d[b_, tr[(c + 1) % 3]] * B[a_, tr[(c + 2) % 3]] + B[b_, tr[(c + 1) % 3]] * d[a_, tr[(c + 2) % 3]])) for c in range(3)) for tr in T3]
        F = R.reshape(16, 24).T; N = lambda M: np.linalg.svd(M)[2][np.linalg.matrix_rank(M, 1e-6):]; full = sym(B, k); K = full[:64]; w = max(w, abs(K @ N(F).conj().T).max()); w = max(w, abs(F @ N(K).conj().T).max())
    print('ядра строки связи с петель и формулы через миноры совпадают до %.0e' % w); ok &= w < 1e-5
    fo0 = Fold(I); d = np.array([3.3, 1.2, 0, 0]); c0 = np.r_[1 / 3, 1 / 5, 0, 0]; print('листы: e(d) + e(-d) в плоскости %.0e' % abs((fo0.e(c0 + d) + fo0.e(c0 - d))[1:3, :2]).max(), end='; ')
    run = lambda z: next(n for n in range(1, 99) if abs(fo0.e(c0 + z + n * I[0]) - fo0.e(c0 + z)).max() > .1); print('шагов +x0 до смены буквы: от -d', run(-d), 'от d', run(d) if d[0] < 0 else 'нет до 98' if all(abs(fo0.e(c0 + d + n * I[0]) - fo0.e(c0 + d)).max() < .1 for n in range(1, 99)) else run(d))
    fo = Fold(B)
    for name, e, f in (('складка', fo.e, None), ('гладкая плоская', smooth, None), ('рамка в каждом узле', lambda p: np.broadcast_to(reper(8), p.shape + (4,)), turn), ('дрожащие имена', names, None)):
        for j in (6, 10):
            h = 2.**-j; n = np.array([(a, b, 0, 0) for a in range(-3, 4) for b in range(-3, 4)], float); c = np.rint(np.array([1 / 3, 1 / 5, 0, 0]) / h); out = []
            for A in S2: x = np.rint((c + n) @ np.linalg.inv(A).T) * h; q = site_rows(Re(e, A, h, f), x, h, eta); out.append(max(abs(v).max() * w for v, w in zip(q, (1, h, 1, h))))
            print('%-20s шаг 2^-%-2d: строки в мере контракта, прежние имена %.0e, переименования: %s' % (name, j, out[0], ' '.join('%.0e' % v for v in out[1:])))
        ok &= {'складка': out[0] < 1e-6 and max(out) > 1, 'гладкая плоская': max(out) < 1e-2, 'рамка в каждом узле': max(out) < 1e-6, 'дрожащие имена': out[0] < 1e-6 and max(out) > 1}[name]
    print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
