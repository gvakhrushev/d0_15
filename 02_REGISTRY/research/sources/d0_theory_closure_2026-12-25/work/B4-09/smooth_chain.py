"""К SMOOTH_RU.md. То же, что smooth_inverse.py, на двух уровнях: волна k есть сумма 16 волн k/2 + pi n, старые e, Phi и поворот старого ребра подставлены точно, y старого уровня свободно.
Запуск: smooth_chain.py ФАЙЛ_МАССИВА СТЕПЕНЬ НАБОР... ; буквы набора: 0, p = pi, h = pi/2, x и z общие числа."""
import sys, time, itertools, warnings
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import lsqr
from smooth_inverse import jets, visible, multi, PI
warnings.filterwarnings('ignore'); NN = np.array(list(itertools.product((0, 1), repeat=4)))
def bond(p, n, m):
    """Коэффициенты по k: старые 41 буква через буквы одной волны p = k/2 + pi n."""
    out = {a: np.zeros((45, 45), complex) for a in multi(m)}; z = (0, 0, 0, 0); out[z][range(17), range(17)] = 1
    for r in range(4):
        for q in range(m + 1): a = tuple(q if i == r else 0 for i in range(4)); v = (-1.)**n[r] * (np.exp(.5j * p[r]) * (.25j)**q + np.exp(-.5j * p[r]) * (-.25j)**q) / np.prod(np.arange(1, q + 1)); w = range(17 + 6 * r, 23 + 6 * r); out[a][w, w] = v
    return out
def mul(X, Y, m): return {a: sum(X[b] @ Y[tuple(x - y for x, y in zip(a, b))] for b in multi(m) if all(x >= y for x, y in zip(a, b))) for a in multi(m)}
def chain(J, c, m, what='H'):
    A = multi(m); M, O = jets(J, c, m), visible(c, m, what); z = (0, 0, 0, 0); row = {a: np.zeros((45 * 17, 45 * 16 + 4), complex) for a in A}; vis = {a: np.zeros((O[a].shape[0], 45 * 16 + 4), complex) for a in A}
    for i, n in enumerate(NN):
        p = c / 2 + PI * n; R = bond(p, n, m); w = slice(45 * i, 45 * i + 45); up, ov, dn = mul(M, R, m), mul(O, R, m), jets(J, p, m)
        for a in A: row[a][:45, w] = up[a]; vis[a][:, w] = ov[a]; row[a][45 + 45 * i:90 + 45 * i, w] = dn[a] / 2**sum(a)
    row[z][:45, -4:] = 0
    for a in A: row[a][:45, -4:] = M[a][:, 41:]; vis[a][:, -4:] = O[a][:, 41:]
    r, q = row[z].shape; T = np.zeros((r * len(A), q * len(A)), complex)
    for i, b in enumerate(A):
        for j, a in enumerate(A):
            d = tuple(x - y for x, y in zip(a, b))
            if min(d) >= 0: T[r * i:r * i + r, q * j:q * j + q] = row[d]
    R = np.concatenate([vis[a] for a in A], 1); g = np.random.default_rng(1); v = (g.normal(size=R.shape[0]) + 1j * g.normal(size=R.shape[0])) @ R; P = sp.csr_matrix(T.T); f = lsqr(P, v, atol=1e-9, btol=1e-9, iter_lim=30000, conlim=0)      # случайная смесь видимых, B T = O
    return np.linalg.norm(P @ f[0] - v) / np.linalg.norm(v), np.linalg.norm(f[0][:r]) / np.linalg.norm(v), f[2]
if __name__ == '__main__':
    J = np.load(sys.argv[1])['J']; m = int(sys.argv[2]); t0 = time.time()
    for t in sys.argv[3:]:
        c = np.array([{'0': 0, 'p': PI, 'h': PI / 2, 'x': 1.3, 'z': -2.1}[q] for q in t]); print(t, 'степень %d: невязка %.0e, |B| %.0f, шагов %d' % (m, *chain(J, c, m)), '%.0f с' % (time.time() - t0), flush=True)
