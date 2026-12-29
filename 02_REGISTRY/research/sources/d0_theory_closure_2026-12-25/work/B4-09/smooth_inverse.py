"""К SMOOTH_RU.md. Есть ли около частоты c гладкая матрица B(k), для которой B(k) M(k) = O(k): M строки одного уровня, O видимые обходы (или y).
Проверяется разложение в ряд Тейлора до степени m: линейная система на коэффициенты B. Невязка нуль при всех m равносильна существованию аналитической B рядом с c.
Запуск: smooth_inverse.py ФАЙЛ_МАССИВА [наибольшая степень]."""
import sys, time, itertools
import numpy as np
PI = np.pi; S = np.array(list(itertools.product((-1, 0, 1), repeat=4)), float); SG = np.ones(45); SG[17:41] = np.tile([-1., -1, -1, 1, 1, 1], 4); HALF = np.zeros((45, 4)); HALF[17:41] = np.repeat(np.eye(4), 6, 0) / 2
def multi(m): return [a for a in itertools.product(range(m + 1), repeat=4) if sum(a) <= m]
def jets(J, c, m):
    """Коэффициенты Тейлора симметричной матрицы строк в точке c."""
    out = {a: np.zeros((45, 45), complex) for a in multi(m)}
    X = -S[:, None, None] + HALF[None, None] - HALF[None, :, None]; ph = np.exp(1j * X @ c) * J * SG[None, :, None]
    for a in out:
        w = np.ones(X.shape[:3], complex)
        for i, n in enumerate(a):
            for q in range(n): w = w * 1j * X[..., i] / (q + 1)
        out[a] = (w * ph).sum(0)
    return out
def visible(c, m, what):
    A = multi(m); f = lambda r: {n: (np.exp(.5j * c[r]) * (.5j)**n - np.exp(-.5j * c[r]) * (-.5j)**n) / np.prod(np.arange(1, n + 1)) for n in range(m + 1)}; F = [f(r) for r in range(4)]; one = lambda a, r: F[r][a[r]] if sum(a) == a[r] else 0
    out = {}
    for a in A:
        if what == 'y': O = np.zeros((4, 45), complex); O[range(4), range(41, 45)] = float(sum(a) == 0)
        else:
            O = np.zeros((36, 45), complex); i = 0
            for r in range(4):
                for u in range(r):
                    for p in range(6): O[i, 17 + 6 * u + p] = one(a, r); O[i, 17 + 6 * r + p] = -one(a, u); i += 1
        out[a] = O
    return out
def solve(J, c, m, what='H'):
    A = multi(m); M = jets(J, c, m); O = visible(c, m, what); n = len(A); T = np.zeros((45 * n, 45 * n), complex)
    for i, b in enumerate(A):
        for j, a in enumerate(A):
            d = tuple(x - y for x, y in zip(a, b))
            if min(d) >= 0: T[45 * i:45 * i + 45, 45 * j:45 * j + 45] = M[d]
    R = np.concatenate([O[a] for a in A], 1); u, s, w = np.linalg.svd(T, full_matrices=False); k = s > 1e-9 * s[0]; X = R @ w[k].conj().T; gap = s[k].min(); B = (X / s[k]) @ u[:, k].conj().T; return np.linalg.norm(R - X @ w[k], 2), np.linalg.norm(B[:, :45], 2), gap, s[~k].max() if (~k).any() else 0
if __name__ == '__main__':
    J = np.load(sys.argv[1])['J']; top = int(sys.argv[2]) if len(sys.argv) > 2 else 2; rg = np.random.default_rng(5); t0 = time.time(); bad = []; u = rg.uniform(.4, 2.7, 4) * rg.choice([-1, 1], 4)
    for c in itertools.product('0px', repeat=4):
        c = ''.join(c)
        if c == '0000': continue
        k = np.array([0 if q == '0' else PI if q == 'p' else u[i] for i, q in enumerate(c)]); r = [solve(J, k, m) for m in range(top + 1)]; f = max(x[0] for x in r) > 1e-6; bad += [c] if f else []
        print(c, 'невязка по степеням', ' '.join('%.0e' % x[0] for x in r), '|B(c)|', ' '.join('%.0f' % x[1] for x in r), 'зазор %.0e/%.0e' % (min(x[2] for x in r), max(x[3] for x in r)), 'НЕТ' if f else '', flush=True)
    print('множеств 80, гладкой B нет:', bad, '%.0f с' % (time.time() - t0))
