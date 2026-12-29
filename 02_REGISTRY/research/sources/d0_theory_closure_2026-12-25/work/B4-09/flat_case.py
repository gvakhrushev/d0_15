"""К LARGE_STEP_RU.md, плоский случай. D(q) = T(x+q) - T(x-q), базис E взят за единичный. Строка y в одном месте для базиса (t, v1, v2, v3) решётки:
sum_i b^i.Z(v_i, t) = 0, Z(w, t) = 2 D(w) t - 2 D(t) w + D(w+t)(t - w) + D(w-t)(t + w). Считается размерность решений D на примитивных q в ящике |q| <= n
и их следа на |q| <= 1. Сравнение: линейные D(q) = sum q_i L_i, sum_i b^i L_i t = tr L_t для всех t, размерность 64 - 4 = 60."""
import sys, itertools
from math import gcd
import numpy as np; np.seterr(all='ignore')
def main(n, N, seed=1):
    rng = np.random.default_rng(seed); V = [q for q in itertools.product(range(-n, n + 1), repeat=4) if gcd(gcd(q[0], q[1]), gcd(q[2], q[3])) == 1]; idx = {}
    for q in V:
        if q not in idx: m = len(idx) // 2; idx[q] = (m, 1); idx[tuple(-a for a in q)] = (m, -1)
    M = len(V) // 2; H = np.zeros((16 * M, 16 * M)); rows = 0; seen = set(); W = np.array(V); buf = []
    while rows < N:
        A = np.eye(4, dtype=int)
        for _ in range(rng.integers(1, 9)):
            a, b = rng.permutation(4)[:2]; B = A.copy(); B[:, a] += rng.choice((-1, 1)) * B[:, b]
            if abs(B).max() <= n: A = B
        A = A[:, rng.permutation(4)]; t = A[:, 0]
        if max(abs(A[:, i] + s * t).max() for i in (1, 2, 3) for s in (1, -1)) > n or A.tobytes() in seen: continue
        seen.add(A.tobytes()); b = np.round(np.linalg.inv(A)); r = np.zeros(16 * M)
        for i in (1, 2, 3):
            w = A[:, i]
            for q, v in ((w, 2 * t), (t, -2 * w), (w + t, t - w), (w - t, t + w)): m, s = idx[tuple(int(c) for c in q)]; r[16 * m:16 * m + 16] += s * np.outer(b[i], v).ravel()
        buf.append(r); rows += 1
        if len(buf) == 2000 or rows == N: R = np.array(buf); H += R.T @ R; buf = []
    ev, U = np.linalg.eigh(H); k = int((ev < 1e-7 * ev[-1]).sum()); K = U[:, :k]; inner = [m for q, (m, s) in idx.items() if s > 0 and max(map(abs, q)) <= 1]; S = np.concatenate([K[16 * m:16 * m + 16] for m in inner]); sv = np.linalg.svd(S, compute_uv=False)
    # линейные решения: 64 параметра L[i], подстановка в ядро
    Lq = np.zeros((16 * M, 64))
    for q, (m, s) in idx.items():
        if s > 0:
            for i in range(4): Lq[16 * m:16 * m + 16, 16 * i:16 * i + 16] += q[i] * np.eye(16)
    lin = int((np.linalg.eigvalsh(Lq.T @ H @ Lq) < 1e-6 * ev[-1]).sum())
    print('ящик %d, неизвестных %d, базисов %d: решений %d, след на |q| <= 1: %d, из них линейных %d; щель %.1e | %.1e' % (n, 16 * M, rows, k, int((sv > 1e-6).sum()), lin, ev[k - 1] / ev[-1], ev[k] / ev[-1]))
def y_only():
    """K = 0, постоянный репер: строки связи линейны по y. Ранг на ячейке 2x2x2x2 (все волны чётности) при заменах S1."""
    from large_step import Cell, S1, I4
    e = I4 + .2 * np.random.default_rng(3).normal(size=(4, 4)); C = Cell((2, 2, 2, 2)); n = 4 * C.N; y = np.eye(n).reshape(n, C.N, 4); w = np.zeros((n, C.N, 4, 6)); f = lambda L: np.linalg.svd(np.concatenate([C.rows(e, y, w, A)[0].reshape(n, -1) for A in L], 1), compute_uv=False)
    a, b = f(S1[:1]), f(S1); print('K = 0, y на ячейке 2x2x2x2: нулей на своей сетке %d из %d, при заменах %d, наименьшее число %.2f' % ((a < 1e-9 * a[0]).sum(), n, (b < 1e-9 * b[0]).sum(), b[-1]))
if __name__ == '__main__':
    y_only()
    n, N = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (2, 40000); main(n, N)
