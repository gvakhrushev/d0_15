"""К B50. 1: ранг таблицы ответов (прошлое, будущее) на стыке для Q8 и A4. 2: волна при трёх временах: рост малого возмущения начальных данных."""
import itertools
import numpy as np
def close(gens):
    G = [np.eye(len(gens[0]), dtype=complex)]
    for g in G:
        for s in gens:
            h = g@s
            if not any(abs(h-k).max() < 1e-9 for k in G): G.append(h)
    return G
def rank(G): return np.linalg.matrix_rank(np.array([[np.trace(g@h).real for h in G] for g in G]), tol=1e-8)
if __name__ == '__main__':
    q8 = close([np.array([[1j, 0], [0, -1j]]), np.array([[0, 1], [-1, 0]], complex)]); a4 = close([np.diag([1., -1, -1])+0j, np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], complex)]); s3 = close([np.array([[0, 1], [1, 0]], complex), np.array([[-.5, -3**.5/2], [3**.5/2, -.5]], complex)])
    r = [(n, len(G), rank(G)) for n, G in (('Q8', q8), ('S3', s3), ('A4', a4))]
    for v in r: print('группа %s: элементов %d, ранг таблицы ответов %d' % v)
    ok = [v[1:] for v in r] == [(8, 4), (6, 4), (12, 9)]
    # u_tt + u_ss = u_xx: s второе время, волна exp(i(n s + k x)), начальные данные размера exp(-sqrt n)
    for n in (25, 100, 400):
        lam = np.sqrt(n*n-(n/2)**2); a = np.exp(-np.sqrt(n)); print(f'n = {n}: возмущение при t = 0 {a:.0e}, при t = 1/2 {a*np.cosh(lam/2):.0e}; при одном времени {a:.0e}')
    ok &= a*np.cosh(lam/2) > 1e20
    print('все ожидания выполнены:', bool(ok))
