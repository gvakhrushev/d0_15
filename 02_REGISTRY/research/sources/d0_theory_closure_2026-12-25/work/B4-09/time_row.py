"""К TIME_ROW_RU.md. Точное тождество (1) из C6 для времени и для четырёх активных координат; символы при y в строках e и K.
1. Полная вариация по (Ae, L_A K, (A - tr A) y): сумма строк rows.site_rows против петель, случайные большие буквы, репер с временем и сдвигом.
2. Репер постоянный, K = 0: строка e на волне y есть  s_i C_j z_j - delta_ij C_i s.z  (с множителем), z = e^-1 y. Наименьшее сингулярное число, делённое на |s|.
3. Та же волна в строке K: инъективность по z для полуразности.
4. Сколько уточнений нужно, чтобы каждая компонента y стала видна строкой e (раздел 2, шаг 5).
Запуск: time_row.py"""
import itertools, sys
import numpy as np
from rows import site_rows
from four_chain import REP
ETA = np.diag([1., -1, -1, -1]); I = np.eye(4); ok = True; T = lambda a: a.swapaxes(-1, -2)
def lift(A, U): return (A @ U @ ETA + U @ ETA @ T(A) - np.trace(A, axis1=-2, axis2=-1)[..., None, None] * U @ ETA) @ ETA
def identity(E, act, n, h=.31, seed=1):
    g = np.random.default_rng(seed); sh = [n if i in act else 1 for i in range(4)]; X = np.array(list(itertools.product(*map(range, sh)))); N = len(X); w = np.cumprod([1] + sh[::-1][:-1])[::-1]; ix = lambda q: (np.rint(q).astype(int) % sh) @ w
    e = E + .05 * g.normal(size=(N, 4, 4)); p = .2 * g.normal(size=(N, 2)); y = g.normal(size=(N, 2, 4)); k = .1 * g.normal(size=(N, 2, 4, 4, 4)); k = (k - T(k)) @ ETA; A = g.normal(size=(N, 4, 4)); dk = lift(A[:, None, None], k); dy = (A[:, None] @ y[..., None])[..., 0] - np.trace(A, axis1=1, axis2=2)[:, None, None] * y
    class G:
        e = lambda s, q: e[ix(q / h)]; phi = lambda s, q, a: p[ix(q / h), a]; y = lambda s, q, a: y[ix(q / h), a]; K = lambda s, q, r, a: k[ix(q / h - I[r] / 2), a, r]
    ge, gK, gP, gy = site_rows(G(), h * X, h, ETA, (0, 1)); raw = (ge * (A @ e)).sum() + (gy * dy.swapaxes(0, 1)).sum() + .5 * (gK * (ETA @ dk.swapaxes(0, 1))).sum(); b = np.linalg.inv(e); tot = 0
    for a, (r, t), s, u in itertools.product((0, 1), itertools.permutations(range(4), 2), (1, -1), (1, -1)):
        B = (s * u * np.linalg.det(e))[:, None, None] * (b[:, r, :, None] * b[:, t, None] - b[:, t, :, None] * b[:, r, None]); P = np.broadcast_to(I, (N, 4, 4)); dP = 0 * e; x = X; D = np.zeros((N, 4))
        for d, c in ((r, s), (t, u), (r, -s), (t, -u)):
            z = x + c * I[d]; j = ix(x if c > 0 else z); L = np.linalg.inv(I - c * k[j, a, d] / 2); R = L @ (I + c * k[j, a, d] / 2); dR = c / 2 * L @ dk[j, a, d] @ (I + R)
            for v, U, V in ((x, P, dP), (z, P @ R, dP @ R + P @ dR)): m = ix(v); D += (c * h / 2 * np.exp(p[m, a] - p[:, a]))[:, None] * ((V + U @ A[m] - A @ U) @ e[m][:, :, d, None])[..., 0]
            P, dP, x = P @ R, dP @ R + P @ dR, z
        tot += (B * ((dP - lift(A, P - I)) @ ETA + D[:, :, None] * y[:, a, None])).sum()
    return raw, tot / 32 / h / h
for nm, r, act, n in (('репер 1 со сдвигом, время и две координаты', 1, (0, 1, 2), 3), ('репер 1, четыре координаты', 1, (0, 1, 2, 3), 3), ('репер 0, четыре координаты', 0, (0, 1, 2, 3), 3)):
    a, b = identity(REP[r](), act, n); ok &= abs(a - b) < 1e-9 * (1 + abs(a)); print(nm + ': строки %.8f петли %.8f разность %.0e' % (a, b, abs(a - b)))
def symbol(E, k):
    """Строки e и K на волнах y = E z exp(ikx), K = 0, две мерки одинаковы; столбцы по z."""
    M, Q = [], []
    for j in range(4):
        v = 0
        for ph, c in ((0, 1), (np.pi / 2, 1j)):
            class G:
                e = lambda s, q: np.broadcast_to(E, q.shape[:-1] + (4, 4)); phi = lambda s, q, a: 0 * q[..., 0]; K = lambda s, q, r, a: np.zeros(q.shape[:-1] + (4, 4)); y = lambda s, q, a: np.cos(q @ k - ph)[..., None] * E[:, j]
            ge, gK, _, _ = site_rows(G(), np.zeros((1, 4)), 1., ETA); w = (E.T @ ge[0], gK[0, 0]); v = tuple(x + c * y for x, y in zip(v, w)) if v else tuple(c * x for x in w)
        M.append(v[0].ravel()); Q.append(v[1].ravel())
    return np.array(M).T, np.array(Q).T
g = np.random.default_rng(3); W = []; low = []; lowK = []
for r in (0, 1, 2):
    E = REP[r]()
    for t in range(60):
        k = g.uniform(-np.pi, np.pi, 4) if t < 40 else g.normal(size=4) * 10.**-g.uniform(0, 3); M, Q = symbol(E, k); s, C = np.sin(k), np.cos(k / 2)**2; F = np.array([[s[i] * C[j] * (j == m) - (i == j) * C[i] * s[m] for m in range(4)] for i in range(4) for j in range(4)])
        best = min(np.linalg.norm(M / np.linalg.norm(M) - q * X / np.linalg.norm(F)) for X in (F, F.reshape(4, 4, 4).swapaxes(0, 1).reshape(16, 4)) for q in (1, -1, 1j, -1j)); W.append(best); cm = C.min(); low.append(np.linalg.svd(M)[1][-1] / np.linalg.norm(s) / cm); lowK.append((np.linalg.svd(Q)[1][-1], cm))
print('символ строки e: отличие от формулы не больше %.0e; наименьшее сингулярное число / (|s| min C) не меньше %.3f' % (max(W), min(low))); ok &= max(W) < 1e-9 and min(low) > 0
lowK = np.array(lowK); print('строка K: наименьшее сингулярное число / min C не меньше %.3f' % (lowK[:, 0] / lowK[:, 1]).min()); ok &= (lowK[:, 0] > 0).all()
def seen(k, j):
    """z_j видно строкой e в окрестности k: C_j != 0 и (s_i != 0 при i != j, либо s_j != 0 и C_i != 0 при i != j). k в долях pi/8."""
    S = [x % 8 != 0 for x in k]; C = [x % 16 != 8 for x in k]; o = [i for i in range(4) if i != j]
    return C[j] and (any(S[i] for i in o) or (S[j] and any(C[i] for i in o)))
def depth(k, j, d=0):
    if seen(k, j): return d
    return 9 if d == 4 else max(depth(tuple(x / 2 + 8 * b for x, b in zip(k, B)), j, d + 1) for B in itertools.product((0, 1), repeat=4))
D = {n: max(depth(k + (0,) * (4 - n), j) for k in itertools.product(range(16), repeat=n) if any(k) for j in range(4)) for n in (3, 4)}
print('уточнений до видимости каждой компоненты y, три и четыре активные координаты:', D[3], D[4]); ok &= max(D.values()) <= 2
print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
