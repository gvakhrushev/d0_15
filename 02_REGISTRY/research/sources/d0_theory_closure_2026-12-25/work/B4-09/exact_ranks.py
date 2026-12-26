# -*- coding: utf-8 -*-
"""Точные ранги для теоремы 12: арифметика по простому модулю. Ранг по модулю не больше ранга над рациональными числами в общем положении."""
import itertools, sys
import numpy as np
P = 2**31 - 1
def mm(a, b): r = np.zeros((a.shape[0], b.shape[1]), np.int64); [np.copyto(r, (r + a[:, i:i + 1] * b[i:i + 1] % P) % P) for i in range(a.shape[1])]; return r
def echelon(A):
    """Приведённый ступенчатый вид по модулю P, список ведущих столбцов."""
    A = A.copy() % P; r = 0; piv = []
    for c in range(A.shape[1]):
        nz = np.flatnonzero(A[r:, c])
        if not len(nz): continue
        i = r + nz[0]; A[[r, i]] = A[[i, r]]; A[r] = A[r] * pow(int(A[r, c]), P - 2, P) % P; j = np.flatnonzero(A[:, c]); j = j[j != r]; A[j] = (A[j] - A[j, c][:, None] * A[r][None] % P) % P; piv.append(c); r += 1
        if r == len(A): break
    return A, piv
def rank(A): return len(echelon(A)[1])
def setup(q, sizes):
    names = [(a, b) for a in range(q) for b in range(q)]; sets = [[i for i, p in enumerate(names) if set(p) <= set(s)] for m in sizes for s in itertools.combinations(range(q), m)]; tw = [names.index(p[::-1]) for p in names]; return names, sets, tw
def frame_mod(kap, k, sets, rng):
    """Случайный репер по модулю P с правилом для y: в столбце m суммы kap_A e_Am по S равны (|S| - 2)/(N - 2) k_m."""
    N = len(k); e = rng.integers(1, P, (N, N)); half = pow(N - 2, P - 2, P)
    for m in range(N):
        R = [np.r_[kap, k[m]]] + [np.r_[np.where(np.isin(range(N), S), kap, 0), (len(S) - 2) * half % P * k[m] % P] for S in sets if m in S]; E, piv = echelon(np.array(R)); assert N not in piv
        for r, c in enumerate(piv): e[c, m] = (int(E[r, N]) - sum(int(E[r, j]) * int(e[j, m]) for j in range(N) if j != c and E[r, j])) % P
    return e
def system(e, kap, sets, tw):
    """Строки: условия на связь и производная правила для y; столбцы: X_ab, где e' = X e."""
    N = len(kap); half = (P + 1) // 2; rows = []; var = lambda a, b: a * N + b
    s = lambda a, c: ((var(tw[a], c), half), (var(tw[c], a), half)); an = lambda a, c: ((var(tw[a], c), half), (var(tw[c], a), P - half))      # M = eta X: опустить индекс a значит взять tw[a]
    k = np.array([sum(int(e[a, m]) * int(kap[a]) for a in range(N)) % P for m in range(N)])
    for S in sets:
        O = [i for i in range(N) if i not in S]; bo = [sum(int(kap[o]) * int(e[o, m]) for o in O) % P for m in range(N)]; kS = [int(k[m]) for m in range(N)]
        t2 = np.zeros((N, N, N * N), np.int64)                                          # sum_o s_oc e_cm e_on
        so = np.zeros((N, N * N), np.int64)
        So = {}
        for o in O:
            L = np.zeros((N, N * N), np.int64)                                         # s_o.theta_m
            for c in S + O:
                if c in S:
                    for v, w in s(o, c): L[:, v] = (L[:, v] + w * e[c] % P) % P
            for c in O:
                for v, w in s(o, c): L[:, v] = (L[:, v] + w * e[c] % P) % P
            So[o] = L
        for A in S:
            LA = np.zeros((N, N * N), np.int64); TA = np.zeros((N, N * N), np.int64)
            for c in range(N):
                for v, w in s(A, c): LA[:, v] = (LA[:, v] + w * e[c] % P) % P
            for o in O:
                for v, w in an(A, o): TA[:, v] = (TA[:, v] + w * e[o] % P) % P
            for m, n in itertools.combinations(S, 2):
                f = lambda m, n: (LA[m] * bo[n] - int(kap[A]) * (sum(So[o][m] * int(e[o, n]) % P for o in O) % P) % P - TA[n] * kS[m]) % P
                rows.append((f(m, n) - f(n, m)) % P)
        for m in S:                                                                    # (e_SS^T kap_S)' = 0
            r = np.zeros(N * N, np.int64)
            for a in S:
                for b in range(N): r[var(a, b)] = (r[var(a, b)] + int(kap[a]) * int(e[b, m])) % P; r[var(b, a)] = (r[var(b, a)] - int(e[a, m]) * int(kap[b])) % P
            rows.append(r)
    return np.array(rows)
def known(kap, k, sets, tw, names):
    """Растяжения пар и сдвиги v kap^T с v_S.kap_S = (|S|-2)/(N-2) v.kap там, где k_S не нуль."""
    N = len(kap); out = []
    for i, (a, b) in enumerate(names):
        if a < b: r = np.zeros(N * N, np.int64); r[i * N + i] = 1; r[tw[i] * N + tw[i]] = P - 1; out.append(r)
    C = np.array([[(int(kap[a]) * ((a in S) - (len(S) - 2) * pow(N - 2, P - 2, P))) % P for a in range(N)] for S in sets if any(k[m] for m in S)]); E, piv = echelon(C); free = [c for c in range(N) if c not in piv]
    for f in free:
        v = np.zeros(N, np.int64); v[f] = 1
        for r, c in enumerate(piv): v[c] = -E[r, f] % P
        out.append((v[:, None] * kap[None] % P).ravel())
    return np.array(out)
if __name__ == '__main__':
    rng = np.random.default_rng(1)
    for q, sizes in ((3, (2,)), (4, (2, 3))):
        names, sets, tw = setup(q, sizes); N = q * q; up = np.array([a < b for a, b in names])
        for mode in ('произвольный dPhi', 'световой dPhi'):
            kap = rng.integers(1, P, N); k = rng.integers(1, P, N)
            if mode[0] == 'с': kap = kap * up; k = k * up
            e = frame_mod(kap, k, sets, rng); M = system(e, kap, sets, tw); W = known(kap, k, sets, tw, names); r = rank(M); z = mm(M, W.T); print(f'   имён {q}, {mode}: неизвестных {N*N}, ранг {r}, ядро {N*N - r}; известных движений {rank(W)}, M*W = 0: {not z.any()}', flush=True)
