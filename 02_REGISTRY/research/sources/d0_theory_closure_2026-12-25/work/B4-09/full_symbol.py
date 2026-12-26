"""К RECODE_BOUND_RU.md. Полный линейный символ строк на (e, K0, y0, Phi0, K15, y15, Phi15) при K = y = 0 и его поведение при переименовании шагов.
Шаблон строк снимается с петель один раз на базис A. Новые буквы: e' = e A, y' = y (y есть внутренний вектор), перенос вдоль нового шага есть сумма прежних по пути. Остаётся рамка: 6 направлений.
Запуск: full_symbol.py 1 и full_symbol.py 2 (номер метрики). Добавка 1000 на рамке ограничивает печатаемые числа сверху величиной 31,6"""
import sys, itertools
import numpy as np
from review_b9 import ETA, GEN
from rows import site_rows
eta = np.array(ETA, float); G = np.array(GEN, float); I = np.eye(4)
NODES = np.array([v for v in itertools.product((-1, 0, 1), repeat=4) if np.abs(v).sum() <= 2], float)
EDGES = [(r, m) for r in range(4) for m in sorted({tuple(np.array(n) + .5 * I[r]) for n in NODES if np.abs(np.array(n) + I[r]).sum() <= 3})]
VN = [(n, c) for n in range(len(NODES)) for c in range(21)]; VE = [(m, g) for m in range(len(EDGES)) for g in range(6)]; NV = len(VN) + len(VE); GAP = 64.
class Delta:
    """Вариант номер n сидит около x0 = GAP n; одна буква в одном месте изменена на d."""
    def __init__(s, E, d): s.E, s.d = E, d
    def split(s, p): n = np.rint(p[..., 0] / GAP).astype(int); q = p.copy(); q[..., 0] -= GAP * n; return np.clip(n, 0, NV - 1), q
    def node(s, p):
        n, q = s.split(p); on = n < len(VN); i = np.minimum(n, len(VN) - 1); t = np.array(VN)[i]; hit = on & (np.abs(q - NODES[t[..., 0]]).max(-1) < .1); return hit, t[..., 1]
    def e(s, p): h, c = s.node(p); W = np.zeros(p.shape[:-1] + (16,)); np.put_along_axis(W, np.minimum(c, 15)[..., None], (s.d * (h & (c < 16)))[..., None], -1); return s.E + W.reshape(p.shape + (4,))
    def y(s, p, a): h, c = s.node(p); W = np.zeros(p.shape); np.put_along_axis(W, np.clip(c - 16, 0, 3)[..., None], (s.d * (h & (c >= 16) & (c < 20)))[..., None], -1); return W
    def phi(s, p, a): h, c = s.node(p); return s.d * (h & (c == 20))
    def K(s, p, r, a):
        n, q = s.split(p); i = np.clip(n - len(VN), 0, len(VE) - 1); t = np.array(VE)[i]; er = np.array([x[0] for x in EDGES])[t[..., 0]]; em = np.array([x[1] for x in EDGES])[t[..., 0]]
        return s.d * (((n >= len(VN)) & (np.broadcast_to(r, n.shape) == er) & (np.abs(q - em).max(-1) < .1))[..., None, None] * G[t[..., 1]])
def stencil(E):
    x = np.zeros((NV, 4)); x[:, 0] = GAP * np.arange(NV); d = 1e-4; R = []
    for s in (d, -d): ge, gK, gP, gy = (32 * q for q in site_rows(Delta(E, s), x, 1., eta)); R.append(np.concatenate([ge.reshape(NV, 16), np.einsum('gij,mqij->mqg', G @ np.linalg.inv(eta), gK[0]).reshape(NV, 24), gy[0], gP[0][:, None]], 1))
    return (R[0] - R[1]) / 2 / d                                          # NV x 45 строк: e, K, y, Phi
ND = NODES[np.array(VN)[:, 0]]; NC = np.array(VN)[:, 1]; EM = np.array([EDGES[m][1] for m, _ in VE]); ER = np.array([EDGES[m][0] for m, _ in VE]); EG = np.array(VE)[:, 1]
def one(T, k):
    """45 x 45: строки (e, K, y, Phi) одной мерки на (e, K, y, Phi)."""
    M = np.zeros((45, 45), complex); f = np.exp(1j * ND @ k); g = np.exp(1j * EM @ k); col = np.where(NC < 16, NC, NC + 24)
    np.add.at(M.T, col, f[:, None] * T[:len(VN)]); np.add.at(M.T, 16 + 6 * ER + EG, g[:, None] * T[len(VN):]); return M
def path(A, k):
    """K' (24) через K (24): фаза в середине нового ребра, K хранится в серединах прежних."""
    P = np.zeros((4, 4), complex)
    for u in range(4):
        p = -A[:, u] / 2
        for r in range(4):
            for _ in range(int(abs(A[r, u]))): s = np.sign(A[r, u]); P[u, r] += s * np.exp(1j * (p + s * I[r] / 2) @ k); p = p + s * I[r]
    return np.kron(P, np.eye(6))
def block(T, A, k):
    M = one(T, A.T @ k); C = np.zeros((45, 45), complex); C[:16, :16] = np.kron(I, A.T); C[16:40, 16:40] = path(A, k); C[40:44, 40:44] = I; C[44, 44] = 1; M = M @ C
    F = np.zeros((74, 74), complex); g = slice(16, 45)
    for a in (0, 1): o = 16 + 29 * a; F[:16, :16] += M[:16, :16]; F[:16, o:o + 29] = M[:16, g]; F[o:o + 29, :16] = M[g, :16]; F[o:o + 29, o:o + 29] = M[g, g]
    return F
def frame(E, k):
    V = np.zeros((74, 6), complex)
    for g in range(6):
        V[:16, g] = (G[g] @ E).ravel()
        for a in (0, 1):
            for r in range(4): V[16 + 29 * a + 6 * r + g, g] = np.exp(-.5j * k[r]) - np.exp(.5j * k[r])
    return np.linalg.qr(V)[0]
def bases(n):
    """I и произведения двух, трёх или четырёх простых сдвигов."""
    rng = np.random.default_rng(11); L = [I]; el = [I + s * np.outer(I[a], I[b]) for a, b in itertools.permutations(range(4), 2) for s in (1, -1)]
    while len(L) < n:
        A = np.eye(4)
        for q in rng.integers(0, len(el), rng.integers(2, 5)): A = A @ el[q]
        if abs(A).sum() <= 9 and all(abs(A - C).max() > 0 for C in L): L.append(A)
    return L
class Stack:
    def __init__(s, E, L): s.E, s.L = E, L; s.T = [stencil(E @ A) for A in L]
    def low(s, k, n=None):
        H = sum(F.conj().T @ F for F in (block(T, A, k) for T, A in list(zip(s.T, s.L))[:n])); V = frame(s.E, k); res = abs(H @ V).max(); H = H + V @ V.conj().T * 1e3; w = np.linalg.eigvalsh(H); return np.sqrt(max(w[0], 0)), res
if __name__ == '__main__':
    n = 25; rng = np.random.default_rng(6); which = sys.argv[1] if len(sys.argv) > 1 else '1'; E = I + (.15 * np.random.default_rng(3).normal(size=(4, 4)) if which == '1' else .4 * np.random.default_rng(12).normal(size=(4, 4))); S = Stack(E, bases(n)); g = E.T @ eta @ E
    ks = [np.array(q) * np.pi / 2 for q in itertools.product(range(4), repeat=4) if any(v % 2 for v in q)] + [np.array(q) * 2 * np.pi / 3 for q in itertools.product(range(3), repeat=4) if any(q)] + list(rng.uniform(-np.pi, np.pi, (60, 4)))
    one_ = max(S.low(k, 1)[0] for k in ks[::16]); b = [S.low(k) for k in ks]; v = np.array([x[0] for x in b]); i = int(v.argmin())
    print('метрика %s, собственные числа g: %s' % (which, np.linalg.eigvalsh(g).round(2))); print('  одна сетка: наибольшее из наименьших чисел %.1e; %d базисов, %d волн: наименьшее %.2f при k/pi = %s; рамка лежит в ядре до %.0e' % (one_, n, len(ks), v[i], (ks[i] / np.pi).round(2), max(x[1] for x in b)))
    print('  точки чётности:', ' '.join('%.0e' % S.low(np.pi * np.array(q))[0] for q in ((1, 0, 0, 0), (1, 1, 0, 0), (1, 1, 1, 1))))
    low = [min(S.low(r * u / np.linalg.norm(u))[0] for u in rng.normal(size=(40, 4))) for r in (1., .5, .25)]; print('  |k| = 1, 1/2, 1/4, по 40 направлений:', ' '.join('%.1e' % x for x in low))
    ok = v[i] > .1 and min(low) > 1e-3; print('  все ожидания выполнены:', bool(ok)); sys.exit(not ok)
