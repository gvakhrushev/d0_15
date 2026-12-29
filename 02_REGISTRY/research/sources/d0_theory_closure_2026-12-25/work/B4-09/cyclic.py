"""К SPECIAL_JITTER_RU.md. Поля зависят от одной фазы j = q.x mod n (q целые, три координаты). Много записей считаются одним вызовом: номер записи закодирован в x3 (поля от x3 не зависят)."""
import numpy as np
from review_b9 import ETA, GEN, PR
from rows import site_rows
from name_jitter import EVEN
G = np.array(GEN); IX = np.where(EVEN)[0]; BIG = 1000
class Many:
    def __init__(s, E, q, n, v): s.E, s.q, s.n, s.v = E, np.array(q), n, v                      # v (записей, n, 45), K в начале ребра
    def at(s, p): return s.v[np.rint(p[..., 3] / BIG).astype(int), np.rint(p[..., :3] @ s.q).astype(int) % s.n]
    def e(s, p): a = s.at(p)[..., :16]; return s.E + s.E @ a.reshape(a.shape[:-1] + (4, 4))
    def phi(s, p, a): return s.at(p)[..., 16]
    def y(s, p, a): return s.at(p)[..., 41:]
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); w = s.at(p - np.eye(4)[r] / 2)[..., 17:41]; w = w.reshape(w.shape[:-1] + (4, 6)); return np.einsum('...p,pab->...ab', np.take_along_axis(w, r[..., None, None], -2)[..., 0, :], G)
def rows(E, q, n, v):
    """Строки (записей, n, 45) в тех же обозначениях, что chain_gain."""
    N = len(v); q = np.array(q); X = np.zeros((N * n, 4)); base = np.array([next(np.array([a, b, c]) for a in range(n) for b in range(n) for c in range(n) if (np.array([a, b, c]) @ q) % n == j) for j in range(n)])
    X[:, :3] = np.tile(base, (N, 1)); X[:, 3] = np.repeat(np.arange(N), n) * BIG; ge, gK, gP, gy = site_rows(Many(E, q, n, v), X, 1., ETA)
    return np.concatenate([(E.T @ ge).reshape(-1, 16), gP[0][:, None], np.stack([gK[0][:, r, a, b] for r in range(4) for a, b in PR], 1), gy[0]], 1).reshape(N, n, 45)
class Cyc:
    def __init__(s, E, q, n, d=1e-3):
        s.E, s.q, s.n = E, q, n; W = np.zeros((90, n, 45)); W[np.arange(45), 0, np.arange(45)] = 1; W[45 + np.arange(45), 0, np.arange(45)] = -1; Js = []
        for g in (4 * d, 2 * d, d): R = rows(E, q, n, g * W); Js.append((R[:45] - R[45:]) / 2 / g)
        a, b, c = Js; b2, c2 = (4 * b - a) / 3, (4 * c - b) / 3; s.J = ((16 * c2 - b2) / 15)[IX]      # отклик на букву в фазе 0
        s.M = np.fft.fft(s.J, axis=1).transpose(1, 2, 0)[:, IX]                                 # частота, строка, буква; амплитуды K в начале ребра
        s.P, s.N, s.L = [], [], []
        for m in range(n):
            u, S, w = np.linalg.svd(s.M[m]); k = S > 1e-8 * S[0]; s.P.append((w.conj().T[:, k] / S[k]) @ u.conj().T[k]); s.N.append(w[~k].conj().T); s.L.append(u[:, ~k])
        s.P = np.array(s.P)
    def rows(s, c):                                                                            # c (записей, частота, буква) комплексные амплитуды
        v = np.zeros((len(c), s.n, 45)); v[..., IX] = np.fft.ifft(c, axis=1).real * s.n; return np.fft.fft(rows(s.E, s.q, s.n, v)[..., IX], axis=1) / s.n
    def solve(s, c0, it=4):
        c = c0.copy(); P = s.P
        for _ in range(it): c = c - np.einsum('kij,akj->aki', P, s.rows(c))
        return c, s.rows(c)
    def basis(s, m):
        """Невидимые волны частоты m без поворотов рамки: имена (K = y = Phi = 0) и волна V, несущая Phi."""
        ec = [4 * a + r for a in range(3) for r in range(3)]; z = np.zeros(45, complex); w = np.linalg.svd(s.M[m][:, [list(IX).index(i) for i in ec]])[2]; z[ec] = w[-1].conj(); f = np.exp(2j * np.pi * m * np.array([*s.q, 0]) / s.n) - 1; rot = []
        for p in (0, 1, 3):
            v = np.zeros(45, complex); v[:16] = (np.linalg.inv(s.E) @ G[p] @ s.E).ravel()
            for r in range(4): v[17 + 6 * r + p] = -f[r]
            rot.append(v[IX]); assert np.linalg.norm(s.M[m] @ v[IX]) < 1e-7
        Q = np.linalg.qr(np.array([z[IX], *rot]).T)[0]; u, S, _ = np.linalg.svd(s.N[m] - Q @ (Q.conj().T @ s.N[m]), full_matrices=False); assert (S > .5).sum() == 1, S
        z = z / z[np.argmax(abs(z))]; V = u[:, 0]; V = V / V[list(IX).index(16)] * .3; return z[IX], V
    def invariants(s, c):
        """Наибольшие |H - 1|, |y|, |Phi - среднее| по местам для каждой записи."""
        from rows import cayley
        v = np.zeros((len(c), s.n, 45)); v[..., IX] = np.fft.ifft(c, axis=1).real * s.n; K = np.einsum('ajrp,pbc->ajrbc', v[..., 17:41].reshape(len(c), s.n, 4, 6), G); R = cayley(K, np.ones(K.shape[:-2]))[0]; H = 0
        for r in range(4):
            for t in range(r):
                sh = lambda A, d: np.roll(A, -([*s.q, 0][d]), 1); H = np.maximum(H, abs(R[:, :, r] @ sh(R[:, :, t], r) - R[:, :, t] @ sh(R[:, :, r], t)).max((1, 2, 3)))
        return np.array([H, abs(v[..., 41:]).max((1, 2)), abs(v[..., 16] - v[..., 16].mean(1, keepdims=True)).max(1)])
