"""К HALF_RU.md. Случайные невидимые волны размаха t на всех частотах одной фазы q.x mod n, поля от трёх или четырёх координат, полная система 45 строк.
Остальные буквы подобраны до точности третьего порядка. Проверяется, что второй порядок невидимым строкам не мешает (остаток ~ t^3), а средняя строка репера ~ t^4."""
import sys, itertools, time
import numpy as np
from review_b9 import ETA, GEN, PR
from rows import site_rows
from cyclic import Many, BIG
from four_chain import REP
class M4(Many):
    def at(s, p): r = np.rint(p[..., 3] / BIG); x = p.copy(); x[..., 3] -= r * BIG; return s.v[r.astype(int), np.rint(x @ s.q).astype(int) % s.n]
def rows(E, q, n, v):
    N = len(v); q = np.array(q); inv = pow(int(q[0]), -1, n); X = np.zeros((N * n, 4)); X[:, 0] = np.tile((np.arange(n) * inv) % n, N); X[:, 3] = np.repeat(np.arange(N), n) * BIG; ge, gK, gP, gy = site_rows(M4(E, q, n, v), X, 1., ETA)
    return np.concatenate([(E.T @ ge).reshape(-1, 16), gP[0][:, None], np.stack([gK[0][:, r, a, b] for r in range(4) for a, b in PR], 1), gy[0]], 1).reshape(N, n, 45)
class C4:
    def __init__(s, E, q, n):
        s.E, s.q, s.n = E, q, n; Js = []
        for d in (4e-3, 2e-3, 1e-3):
            W = np.zeros((90, n, 45)); W[np.arange(45), 0, np.arange(45)] = d; W[45 + np.arange(45), 0, np.arange(45)] = -d; R = rows(E, q, n, W); Js.append((R[:45] - R[45:]) / 2 / d)
        a, b, c = Js; b2, c2 = (4 * b - a) / 3, (4 * c - b) / 3; s.M = np.fft.fft((16 * c2 - b2) / 15, axis=1).transpose(1, 2, 0); s.P, s.N, s.L = [], [], []
        for m in range(n): u, S, w = np.linalg.svd(s.M[m]); k = S > 1e-8 * S[0]; s.P.append((w.conj().T[:, k] / S[k]) @ u.conj().T[k]); s.N.append(w[~k].conj().T); s.L.append(u[:, ~k])
        s.P = np.array(s.P)
    def rows(s, c): return np.fft.fft(rows(s.E, s.q, s.n, np.fft.ifft(c, axis=1).real * s.n), axis=1) / s.n
    def solve(s, c, it=6):
        for _ in range(it): c = c - np.einsum('kij,akj->aki', s.P, s.rows(c))
        return c, s.rows(c)
if __name__ == '__main__':
    rg = np.random.default_rng(2); ok = True; t = np.array([1.25e-4, 2.5e-4, 5e-4]); t0 = time.time()
    for nm, r, q, n in (('три координаты', 0, (1, 2, 3, 0), 7), ('три, с y на частоте (pi, pi, pi)', 0, (1, 3, 5, 0), 14), ('четыре', 0, (1, 2, 3, 5), 11), ('четыре, репер со сдвигом', 1, (1, 2, 3, 5), 11), ('четыре, второй репер', 2, (1, 2, 4, 5), 11)):
        s = C4(REP[r](), q, n); a = np.zeros((1, n, 45), complex)
        for m in range(1, (n + 1) // 2): a[0, m] = s.N[m] @ (rg.normal(size=s.N[m].shape[1]) + 1j * rg.normal(size=s.N[m].shape[1])); a[0, -m] = a[0, m].conj()
        if n % 2 == 0: a[0, n // 2] = (s.N[n // 2] @ rg.normal(size=s.N[n // 2].shape[1])).real
        a /= abs(np.fft.ifft(a, axis=1).real * n).max(); c, R = s.solve(t[:, None, None] * a); h = np.array([np.sqrt(sum(np.linalg.norm(s.L[m].conj().T @ R[i, m])**2 for m in range(1, n))) for i in range(3)]); e0 = np.array([abs(R[i, 0, :16].real).max() for i in range(3)]); p3, p4 = np.log2(h[1:] / h[:-1]), np.log2(e0[1:] / e0[:-1])
        ok &= abs(p3[1] - 3) < .25 and p4[1] > 3.75; print(f'{nm}: ядро {sorted(set(N.shape[1] for N in s.N[1:]))}, остаток невидимых строк / t^3 = {h[2] / t[2]**3:.2g}, показатели {p3.round(2)}; средняя строка репера / t^4 = {e0[2] / t[2]**4:.2g}, показатели {p4.round(2)}; {time.time() - t0:.0f} с', flush=True)
    print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
