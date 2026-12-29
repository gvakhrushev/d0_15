"""К B42. Волны всех букв, которые проходят линейные строки при всех выбранных названиях шагов.
Полусумма: 45 букв (e, Phi, y, K), строки 45. Ожидаемое ядро: 6 поворотов рамки. Полуразность: e дано, 29 букв, строки 29, ядро нулевое."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
def letters(A, k, rev=False):
    """Новые буквы через прежние на волне exp(ikx)."""
    T_ = np.zeros((45, 45), complex); T_[:16, :16] = np.kron(I4, A.T); T_[16:21, 16:21] = np.eye(5)
    for r in range(4):
        q = np.zeros(4)
        for a in (range(3, -1, -1) if rev else range(4)):
            for _ in range(abs(A[a, r])):
                s = int(np.sign(A[a, r])); u = I4[a]; T_[21+6*r:27+6*r, 21+6*a:27+6*a] += s*np.exp(1j*k@(q if s > 0 else q-u))*np.eye(6); q = q+s*u
    return T_
class Sys:
    """Набор L целых матриц; both: для каждого составного шага берутся два пути, прямой и обратный порядок осей."""
    def __init__(s, E, L, both=False):
        s.E, s.L, s.D = E, L, []
        for A in L:
            F = Full(E@A); s.D.append((A, F.X, F.M))
        s.both = both
    def gram(s, k):
        """k (n, 4): матрицы Грама 45 x 45 и 29 x 29."""
        n = len(k); G = np.zeros((n, 45, 45), complex); H = np.zeros((n, 29, 29), complex)
        for A, X, M in s.D:
            S_ = np.tensordot(np.exp(-1j*(k@A)@X.T), M, 1)
            for rev in ((False, True) if s.both and (abs(A).sum(0) > 1).any() else (False,)):
                R = S_@np.array([letters(A, q, rev) for q in k]); G += np.conj(np.swapaxes(R, 1, 2))@R; R = R[:, 16:, 16:]; H += np.conj(np.swapaxes(R, 1, 2))@R
        return G, H
    def low(s, k): G, H = s.gram(k); a = np.sqrt(np.maximum(np.linalg.eigvalsh(G), 0)); return a[:, 5], a[:, 6], np.sqrt(np.maximum(np.linalg.eigvalsh(H)[:, 0], 0))
def dist(k): return np.linalg.norm(np.sin(k), axis=1)   # расстояние до точек, где все k_r равны 0 или pi
def bases(d):
    I_ = np.eye(4, dtype=int); S1 = [I_+s*np.outer(I_[a], I_[b]) for a, b in itertools.permutations(range(d), 2) for s in (1, -1)]; o = {}
    for A in [I_]+S1+[a@b for a in S1 for b in S1]:
        if abs(A).sum() <= 7: o.setdefault(tuple(A.ravel()), A)
    return list(o.values())
if __name__ == '__main__':
    ok = True; n_ = int(os.environ.get('NPT', 100))
    for d, nm in ((3, 'три пространственные'),):   # четыре координаты в margin_near.py
        L = bases(d); rng = np.random.default_rng(7)
        if d == 4: L = [L[0]]+[L[i] for i in rng.permutation(np.arange(1, len(L)))[:60]]
        g = np.array(list(itertools.product(range(12), repeat=d)))*np.pi/6
        for sd in (3, 0):
            E = np.eye(4) if sd == 0 else I4+.2*np.random.default_rng(sd).normal(size=(4, 4)); E = np.roll(E, -1, axis=1) if d == 3 else E; S_ = Sys(E, L, True); ax = np.concatenate([t*np.eye(d) for t in (.3, np.pi/4, np.pi/3, np.pi/2, 2*np.pi/3, 2.8)]+[(np.pi*(np.arange(d) != a)+t*np.eye(d)[a])[None] for a in range(d) for t in (np.pi/3, np.pi/2)])
            k = np.concatenate([ax, g[rng.permutation(len(g))[:n_]], rng.uniform(-np.pi, np.pi, (n_, d))]); k = np.concatenate([k, np.zeros((len(k), 4-d))], 1); k = k[dist(k) > .5]; r = [np.concatenate(v) for v in zip(*[S_.low(k[i:i+50]) for i in range(0, len(k), 50)])]; D = dist(k); a = r[1]/D; b = r[2]/D
            x = np.concatenate([k[np.argsort(a)[:12]], k[np.argsort(b)[:12]]]); v = np.concatenate([np.sort(a)[:12], np.sort(b)[:12]]); st = .3
            for _ in range(25):   # спуск из худших точек: первые 12 по полусумме, остальные по полуразности
                y = x+np.pad(st*rng.normal(size=(24, d)), ((0, 0), (0, 4-d))); q = S_.low(y); dy = np.maximum(dist(y), 1e-9); w = np.where(np.arange(24) < 12, q[1], q[2])/dy; u = (w < v) & (dy > .5); x[u] = y[u]; v[u] = w[u]; st *= .87
            print(f'{nm}, репер {"обычные оси" if sd == 0 else sd}, названий {len(L)}, частот {len(k)}: полусумма, шесть поворотов до {r[0].max():.0e}, седьмое / |sin k| на выборке {a.min():.2f}, после спуска {v[:12].min():.2f} в {np.round(x[v[:12].argmin()][:d], 2)}; полуразность {b.min():.2f}, после спуска {v[12:].min():.2f} в {np.round(x[12+v[12:].argmin()][:d], 2)}', flush=True); ok &= v.min() > .02
    print('все ожидания выполнены:', bool(ok))
