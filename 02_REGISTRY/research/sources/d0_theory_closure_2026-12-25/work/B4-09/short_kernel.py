"""К SHORT_KERNEL_RU.md. Формулы строк связи и y при K = y = 0 против петель; ядро строк связи и y одной мерки при заменах шагов v_i -> v_i + n_i u.
Обозначения: X_rt = 2i[s_r(1 + C_t) z_t - s_t(1 + C_r) z_r] - [4 C_r c_t K_t e_r - 2 s_r S_t K_t e_t - (r <-> t)], z = de + phi E, s = sin k, C = cos k, c = cos k/2, S = sin k/2;
строка y: sum_r b^r.X_rt; связка с y: (Y^t b^r - Y^r b^t).X_rt. Запуск: short_kernel.py"""
import sys, itertools
import numpy as np
from full_symbol import stencil, one, eta, G, I
def xform(E, k):
    """X[r, t, A] как матрица на (e 16, K 24, y 4, Phi 1)."""
    s, C, c, S = np.sin(k), np.cos(k), np.cos(k / 2), np.sin(k / 2); X = np.zeros((4, 4, 4, 45), complex)
    for r, t in itertools.permutations(range(4), 2):
        for A in range(4):
            X[r, t, A, 4 * A + t] += 2j * s[r] * (1 + C[t]); X[r, t, A, 4 * A + r] -= 2j * s[t] * (1 + C[r]); X[r, t, A, 44] += 2j * (s[r] * (1 + C[t]) * E[A, t] - s[t] * (1 + C[r]) * E[A, r])
        for g in range(6):
            X[r, t, :, 16 + 6 * t + g] -= 4 * C[r] * c[t] * G[g] @ E[:, r] - 2 * s[r] * S[t] * G[g] @ E[:, t]; X[r, t, :, 16 + 6 * r + g] += 4 * C[t] * c[r] * G[g] @ E[:, t] - 2 * s[t] * S[r] * G[g] @ E[:, r]
    return X
def yrow(E, k): b = np.linalg.inv(E); return np.einsum('rA,rtAn->tn', b, xform(E, k))                 # индекс t
def krow_y(E, k):
    """Строка связи на y: из билинейной формы y.X, по Y^r = b^r.y."""
    b = np.linalg.inv(E); X = xform(E, -k)[..., 16:40]; Q = np.einsum('rA,rtAn->tn', b, X); return Q                    # K x Y^t
# строка связи ребра x -> x + t в rows.py отнесена к x, ниже фаза перенесена в середину ребра
def fit(M, N):
    """Лучшее M = L N с постоянной матрицей L: остаток относительно M."""
    L = np.linalg.lstsq(N.T, M.T, rcond=None)[0].T; return abs(L @ N - M).max() / abs(M).max(), L
def path(A, k, order):
    P = np.zeros((4, 4), complex)
    for u in range(4):
        p = -A[:, u] / 2
        for r in (range(4) if order else reversed(range(4))):
            for _ in range(int(abs(A[r, u]))): s = np.sign(A[r, u]); P[u, r] += s * np.exp(1j * (p + s * I[r] / 2) @ k); p = p + s * I[r]
    return np.kron(P, np.eye(6))
def minors_row(E, k):
    """Строка связи на e: c_t sum_r s_r dB^{rt}, B^{rt} = det(E) b^r ^ b^t; через разности."""
    d = 1e-6; s, c = np.sin(k), np.cos(k / 2); out = np.zeros((24, 45), complex)
    def B(M): b = np.linalg.inv(M); return np.linalg.det(M) * np.einsum('rA,gAB,tB->rtg', b, G @ np.linalg.inv(eta), b)
    for A, m in itertools.product(range(4), range(4)):
        W = np.zeros((4, 4)); W[A, m] = d; dB = (B(E + W) - B(E - W)) / 2 / d; out[:, 4 * A + m] = np.einsum('t,r,rtg->tg', c, s, dB).ravel()
    return out
def six(M, N):
    """Постоянная матрица 6 x 6 по бивекторному номеру (выбор базиса записи строк), одна для всех t и столбцов."""
    m = M.reshape(4, 6, -1).transpose(1, 0, 2).reshape(6, -1); n = N.reshape(4, 6, -1).transpose(1, 0, 2).reshape(6, -1); L = np.linalg.lstsq(n.T, m.T, rcond=None)[0].T; return abs(L @ n - m).max() / abs(m).max(), L
def ker(E, k, L):
    """Шаг 1: только строки y, неизвестны (e, K, Phi). Шаг 2: строка связи при K = 0, de = -phi E, неизвестны (phi, y). Оба порядка пути."""
    H = np.zeros((41, 41), complex); J = np.zeros((5, 5), complex); keep = list(range(40)) + [44]
    for A in L:
        q = A.T @ k; e = E @ A; b = np.linalg.inv(e); y0 = yrow(e, q)[:, keep]
        for o in (0, 1):
            if o and abs(A).sum(0).max() == 1: continue
            D = np.zeros((41, 41), complex); D[:16, :16] = np.kron(I, A.T); D[16:40, 16:40] = path(A, k, o); D[40, 40] = 1; N = y0 @ D; H += N.conj().T @ N
        R = np.concatenate([32j * -(minors_row(e, q)[:, :16] @ e.ravel())[:, None], -4 * np.linalg.det(e) * np.einsum('tn,tA->nA', krow_y(e, q), b)], 1); J += R.conj().T @ R
    return H, J
if __name__ == '__main__':
    rng = np.random.default_rng(8); E1 = I + .15 * np.random.default_rng(3).normal(size=(4, 4)); ok = True; T = stencil(E1); Le = []
    for _ in range(4):
        k = rng.uniform(-3, 3, 4); M = one(T, k); M[16:40] *= np.exp(-.5j * np.repeat(k, 6))[:, None]; r1, L = fit(M[40:44], yrow(E1, k)); r2, L2 = six(M[16:40, :16], minors_row(E1, k)[:, :16]); f2 = np.einsum('tn,tA->nA', krow_y(E1, k), np.linalg.inv(E1)); r3, L3 = six(M[16:40, 40:44], f2); r4 = abs(M[16:40, 44]).max(); Le.append((L2, L3))
        print('петли против формул: строка y %.0e, строка связи на e %.0e, на y %.0e, на Phi %.0e' % (r1, r2, r3, r4)); ok &= max(r1, r2, r3, r4) < 1e-5
    print('матрицы 6 x 6 одни и те же при всех k: %.0e, %.0e' % (max(abs(a[0] - Le[0][0]).max() for a in Le), max(abs(a[1] - Le[0][1]).max() for a in Le)))
    if not ok: print(np.round(Le[0][0], 3), np.round(Le[0][1], 3)); sys.exit(1)
    D0 = np.diag(Le[0][0]) / 32j; m = max(max(abs(a[0] / 32j - np.diag(D0)).max(), abs(a[1] / (-4 * np.linalg.det(E1)) - np.diag(D0)).max()) for a in Le); print('множители 32i и -4 det e, общий знак строки по бивекторам %s, отклонение %.0e' % (np.round(D0.real).astype(int), m)); ok &= m < 1e-6
    # набор замен из доказательства: u = одна из осей, v_i -> v_i + n_i u и v_i -> v_i +- v_j, оба порядка пути
    base = [I] + [I + s * np.outer(I[a], I[b_]) for a, b_ in itertools.permutations(range(4), 2) for s in (1, -1)]; Lold = base + [X @ Y for X in base[1:] for Y in base[1:] if abs(X @ Y).sum() <= 7]
    # n = -2..3 для каждого v_i -> v_i + n u, поверх v_i -> v_i +- v_j
    Lset = [X @ (I + n * np.outer(I[u], I[i])) for X in base for u, i in itertools.permutations(range(4), 2) for n in range(-2, 4) if n]; Lset = list({tuple(A.ravel()): A for A in base + Lset}.values()); print('замен в наборе:', len(Lset), 'наибольшее число в матрице', int(max(abs(A).max() for A in Lset)))
    H, J = ker(E1, np.array([np.pi / 2, 0, 0, 0]), Lold); print('прежний набор без n = 3, %d замен, k = (pi/2, 0, 0, 0): восьмое число %.0e' % (len(Lold), np.sqrt(abs(np.linalg.eigvalsh(H)[7]))))
    c0 = [np.array(q) for q in ((np.pi / 2, 0, 0, 0), (np.pi, np.pi, np.pi / 2, 0), (2 * np.pi / 3,) * 4, (np.pi - .3, np.pi, 0, np.pi), (.3, 0, 0, 0), (1.1, -2.3, .4, 2.9))]; null = np.eye(4); null[:, 0] = (1, 1, 0, 0); null = null if abs(np.linalg.det(null)) > .1 else I
    ge = np.linalg.eigh(eta)[1]; tq = np.linalg.eigh(eta); ti = [i for i in range(4) if np.sign(tq[0][i]) == np.sign(np.linalg.det(eta)) * -1 * -1]; w0 = np.sign(tq[0]); lone = [i for i in range(4) if (w0 == w0[i]).sum() == 1][0]; oth = [i for i in range(4) if i != lone]; En = tq[1].copy(); En[:, 0], En[:, 1], En[:, 2], En[:, 3] = tq[1][:, lone] + tq[1][:, oth[0]], tq[1][:, lone] - .5 * tq[1][:, oth[1]], tq[1][:, oth[1]], tq[1][:, oth[2]]
    for name, E in (('общая', E1), ('шаг x0 световой', En), ('единичная', I)):
        g = E.T @ eta @ E; r = []
        for k in c0:
            H, J = ker(E, k, Lset); V = np.zeros((41, 7), complex)
            for q in range(6):
                V[:16, q] = (G[q] @ E).ravel()
                for t in range(4): V[16 + 6 * t + q, q] = np.exp(-.5j * k[t]) - np.exp(.5j * k[t])
            V[:16, 6] = -E.ravel(); V[40, 6] = 1; w = np.linalg.eigvalsh(H); r.append((np.sqrt(abs(w[6])), np.sqrt(max(w[7], 0)), abs(H @ V).max(), np.sqrt(np.linalg.eigvalsh(J)[0])))
        print('%-16s g00 = %+.2f: строки y ' % (name, g[0, 0]), ' '.join('%.0e|%.2f' % x[:2] for x in r), '; связь ', ' '.join('%.1f' % x[3] for x in r), '; рамка и масштаб в ядре до %.0e' % max(x[2] for x in r)); ok &= min(x[1] for x in r) > 1e-2 and max(x[0] for x in r) < 1e-4 and min(x[3] for x in r) > .1
    for rho in (.3, .1, .03): H, J = ker(E1, np.array([np.pi - rho, np.pi, 0, 0]), Lset); H0, J0 = ker(E1, np.array([rho, 0, 0, 0]), Lset); print('расстояние %.2f: до точки чётности %.1e, %.1e; до нуля %.1e, %.1e' % (rho, *(np.sqrt(abs(np.linalg.eigvalsh(x)[y])) for x, y in ((H, 7), (J, 0), (H0, 7), (J0, 0)))))
    print('шесть нулей рамки и один масштаба, затем восьмое число'); print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
