# -*- coding: utf-8 -*-
"""Сверка теоремы 14 при четырёх именах: линейные условия на вторые производные волны при случайных допустимых A.
Неизвестные Q^a (симметричные, a - имя), s = Phi'^2, r = Phi''. Доказательство в тексте этим расчётом не пользуется."""
import itertools
import numpy as np
q, N = 4, 16; U = list(itertools.combinations(range(q), 2)); n = 6; SETS = [t for m in (2, 3, 4) for t in itertools.combinations(range(q), m)]
ins = lambda t: [i for i, u in enumerate(U) if set(u) <= set(t)]
def block(rng):
    """A с правилом для y: сумма столбца по S равна (N_S - 2)/(N - 2)."""
    A = rng.normal(size=(n, n)) * .5
    for c in range(n):
        T = [t for t in SETS if c in ins(t)]; R = np.array([np.isin(range(n), ins(t)) * 1. for t in T]); A[:, c] += np.linalg.pinv(R) @ (np.array([(len(t)**2 - 2) / (N - 2) for t in T]) - R @ A[:, c])
    return A
def system(A):
    iu = [(i, j) for i in range(n) for j in range(i, n)]; m = len(iu); Ai = np.linalg.inv(A).T; rows = []; B = np.zeros((m, n, n))
    for z, (i, j) in enumerate(iu): B[z, i, j] = B[z, j, i] = 1
    for t in SETS:
        I = ins(t); k = len(t)**2 - 2; Pi = np.zeros((n, n)); Pi[I, I] = 1; X = (A.T @ Pi @ Ai @ B)[:, I][:, :, I]; R = np.zeros((len(I)**2, q * m + 2)); R[:, -2] = -k * k; R[:, -1] = k
        for a in t: R[:, a * m:(a + 1) * m] = ((X + X.swapaxes(1, 2)) / 2).reshape(m, -1).T
        rows.append(R)
        for a in t: R = np.zeros((len(I)**2, q * m + 2)); R[:, a * m:(a + 1) * m] = (X - X.swapaxes(1, 2)).reshape(m, -1).T; rows.append(R)
    return np.concatenate(rows)
if __name__ == '__main__':
    rng = np.random.default_rng(0); worst = 0; ker = set(); used = 0
    while used < 200:
        A = block(rng)
        if min(abs(np.linalg.det(A[np.ix_(ins(t), ins(t))])) for t in SETS) < 1e-4: continue
        _, sv, V = np.linalg.svd(system(A)); d = (sv > 1e-9 * sv[0]).sum(); used += 1; ker.add(V.shape[0] - d); worst = max(worst, abs(V[d:, -2]).max(initial=0))
    print(f'   блоков A: {used}; размерности ядра {sorted(ker)}; наибольшая |Phi\'^2| в ядре {worst:.1e}')
