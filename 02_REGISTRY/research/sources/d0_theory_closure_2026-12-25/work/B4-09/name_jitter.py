"""К NAME_JITTER_RU.md. Ячейка n x n x n (поля от трёх координат), постоянный косой репер плюс невидимая линейно волна имён размаха t. Остальные буквы подбираются так,
чтобы обнулить все строки, кроме тех их частей, которые линейно ничем не достать. Остаток тогда есть условие на само дрожание. Запуск: name_jitter.py FILE (FILE из chain_gain.py make)."""
import sys, itertools, time
import numpy as np
from rows import site_rows
from review_b9 import ETA, GEN, PR
from chain_gain import mat
np.seterr(all='ignore'); G = np.array(GEN); EVEN = np.array([(i // 4 == 3) == (i % 4 == 3) for i in range(16)] + [True] + [3 not in p if r < 3 else 3 in p for r in range(4) for p in PR] + [True] * 3 + [False])
class Cell:
    """v: массив (n0, n1, n2, 45), K хранится у начала ребра."""
    def __init__(s, E, n): s.E, s.n = E, np.array(n)
    def at(s, p): q = np.rint(p[..., :3]).astype(int) % s.n; return s.v[q[..., 0], q[..., 1], q[..., 2]]
    def e(s, p): a = s.at(p)[..., :16]; return s.E + s.E @ a.reshape(a.shape[:-1] + (4, 4))
    def phi(s, p, a): return s.at(p)[..., 16]
    def y(s, p, a): return s.at(p)[..., 41:]
    def K(s, p, r, a):
        r = np.broadcast_to(r, p.shape[:-1]); w = s.at(p - np.eye(4)[r] / 2)[..., 17:41]; w = w.reshape(w.shape[:-1] + (4, 6)); return np.einsum('...p,pab->...ab', np.take_along_axis(w, r[..., None, None], -2)[..., 0, :], G)
class Solver:
    def __init__(s, E, C, n):
        s.F, s.n, s.E, s.q = Cell(E, n), tuple(n), E, int(np.prod(n)); s.k = np.array(list(itertools.product(*[2 * np.pi * np.fft.fftfreq(m) for m in n]))); s.X = np.c_[np.array(list(itertools.product(*map(range, n))), float), np.zeros(s.q)]
        s.M = mat(s.k, C)[:, EVEN][:, :, EVEN]; U, S, V = np.linalg.svd(s.M); s.S = S; tol = 1e-7; s.P = (V.conj().swapaxes(1, 2) * np.where(S > tol, 1 / np.maximum(S, tol), 0)[:, None]) @ U.conj().swapaxes(1, 2)
        s.N = [v[q < tol].conj().T for v, q in zip(V, S)]; s.L = [u[:, q < tol] for u, q in zip(U, S)]; s.ph = np.ones((s.q, 45), complex); s.ph[:, 17:41] = np.repeat(np.exp(.5j * np.c_[s.k, 0 * s.k[:, 0]]), 6, 1); s.ph = s.ph[:, EVEN]
    def field(s, c):                                                    # c: амплитуды (частота, число), K в серединах
        v = np.zeros((s.q, 45)); v[:, EVEN] = np.fft.ifftn((c * s.ph).reshape(s.n + (-1,)), axes=(0, 1, 2)).real.reshape(s.q, -1) * s.q; return v
    def rows(s, c):
        s.F.v = s.field(c).reshape(s.n + (45,)); ge, gK, gP, gy = site_rows(s.F, s.X, 1., ETA); R = np.concatenate([(s.E.T @ ge).reshape(-1, 16), gP[0][:, None], np.stack([gK[0][:, r, a, b] for r in range(4) for a, b in PR], 1), gy[0]], 1)[:, EVEN]
        return np.fft.fftn(R.reshape(s.n + (-1,)), axes=(0, 1, 2)).reshape(s.q, -1) / s.q
    def solve(s, c0, it=12):
        c = c0.copy()
        for _ in range(it): R = s.rows(c); c = c - np.einsum('kij,kj->ki', s.P, R)
        R = s.rows(c); return c, R, np.array([np.linalg.norm(l.conj().T @ r) for l, r in zip(s.L, R)]), np.linalg.norm(R)
def shear(s, rg):                                                        # случайная волна имён с K = 0, Phi = 0, y = 0 на каждой частоте, k = 0 исключено
    f = np.fft.fftn(rg.normal(size=s.n + (9,)), axes=(0, 1, 2)).reshape(s.q, 9); c = np.zeros((s.q, s.M.shape[2]), complex); ec = [4 * m + r for m in range(3) for r in range(3)]; ix = [list(np.where(EVEN)[0]).index(i) for i in ec]; dim = []
    for i, k in enumerate(s.k):
        if np.linalg.norm(k) < 1e-9: continue
        u, S, v = np.linalg.svd(s.M[i][:, ix]); N = v[(S > 1e-9).sum():].conj().T; dim.append(N.shape[1]); c[i, ix] = N @ (N.conj().T @ f[i])
    return c / abs(s.field(c)).max(), sorted(set(dim))
if __name__ == '__main__':
    z = np.load(sys.argv[1]); G2 = {}
    for n in ((5, 5, 1), (5, 5, 5), (7, 5, 5)):
        s = Solver(z['E'], z['C'], n); c, dim = shear(s, np.random.default_rng(2)); print(n, 'волн имён на частоту', dim, flush=True)
        for t in (.0005, .001, .002):
            R0 = s.rows(t * c); q, R, l, tot = s.solve(t * c, 4); v = s.field(q - t * c); top = abs(s.field(R0 / s.ph)).max()
            print(f'   размах {t}: строки до подбора / t^2 {top / t**2:.1e}, видимый след / t^2 {abs(v).max() / t**2:.1e}, из него K / t^2 {abs(v[:, 17:41]).max() / t**2:.1e}, неустранимый остаток / t^3 {np.linalg.norm(l) / t**3:.1e}, без k = 0 {np.linalg.norm(l[1:]) / t**3:.1e}', flush=True)
