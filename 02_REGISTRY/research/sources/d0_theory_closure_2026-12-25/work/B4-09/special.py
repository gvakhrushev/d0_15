"""К SPECIAL_JITTER_RU.md. Поля зависят от одной фазы q.x mod n. Волны имён и волны V (имена вместе с Phi) имеют вещественные размахи a (чётный сектор).
Невязка третьего порядка есть градиент однородной S(a) четвёртой степени. Точка S' = 0 с a не нуль есть критическая точка S на сфере со значением S = 0. Следим за критическими значениями при изменении репера и ищем смену знака."""
import sys, time, itertools
import numpy as np
from cyclic import Cyc, IX
from review_b9 import PR
D = np.ones(45)
for r in range(4):
    for p, (a, b) in enumerate(PR): D[17 + 6 * r + p] = -1 if a == 0 else 1
D = D[IX]
class Red:
    """Приведённое действие при данном репере."""
    def __init__(s, E, q, n, fit=True):
        s.C = Cyc(E, q, n); s.h = n // 2; s.n = n; B = [s.C.basis(m) for m in range(1, s.h + 1)]; s.B = np.zeros((2 * s.h, n, len(IX)), complex)
        for m in range(1, s.h + 1):
            for i in (0, 1): s.B[i * s.h + m - 1, m] = B[m - 1][i]; s.B[i * s.h + m - 1, -m] = B[m - 1][i].conj()
        s.herm = max(abs(D[:, None] * M - (D[:, None] * M).conj().T).max() for M in s.C.M); N = s.N = 2 * s.h; s.mon = np.array(list(itertools.combinations_with_replacement(range(N), 3)))
        if not fit: return
        a = np.random.default_rng(5).normal(size=(len(s.mon) + 12, N)); a /= np.linalg.norm(a, axis=1)[:, None]; g = (s.grad(a) - s.grad(-a)) / 2; X = a[:, s.mon].prod(-1); s.co = np.linalg.lstsq(X, g, rcond=None)[0]; s.err = abs(X @ s.co - g).max() / abs(g).max()
        s.T = np.zeros((N, N, N, N))
        for c, m in zip(s.co, s.mon):
            P = set(itertools.permutations(m))
            for i in P: s.T[i] = c / len(P)
        s.asym = abs(s.T - s.T.transpose(3, 1, 2, 0)).max() / abs(s.T).max()
    def solve(s, a, t=2e-4, it=5): return s.C.solve(t * np.tensordot(a, s.B, 1), it)
    def grad(s, a, t=2e-4): return np.einsum('jmi,i,ami->aj', s.B.conj(), D, s.solve(a, t)[1]).real / t**3
    def g(s, a): return np.einsum('ijkl,i,j,k->l', s.T, a, a, a)
    def H(s, a): return 3 * np.einsum('ijkl,i,j->kl', s.T, a, a)
    def newton(s, a, it=40):
        """Критическая точка S на сфере: g = lam a."""
        lam = a @ s.g(a)
        for _ in range(it):
            F = np.r_[s.g(a) - lam * a, (a @ a - 1) / 2]; J = np.block([[s.H(a).T - lam * np.eye(s.N), -a[:, None]], [a[None], np.zeros((1, 1))]]); d = np.linalg.lstsq(J, -F, rcond=1e-12)[0]; d *= min(1, .3 / np.linalg.norm(d[:-1])); a = a + d[:-1]; lam += d[-1]
            if np.linalg.norm(d) < 1e-13: break
        return a / np.linalg.norm(a), lam, np.linalg.norm(s.g(a) - lam * a) / abs(s.T).max()
    def visible(s, a, t=2e-4): return s.C.invariants(s.solve(a, t)[0])[:2] / t**2
def exact(E0, d, u, a, q, n, t, it=8, log=print):
    """Доводка при конечном размахе t: неизвестные a (длина 1) и u, репер E0 + u d. Все строки с k не нуль становятся нулевыми, остаётся средняя строка k = 0."""
    R = Red(E0 + u * d, q, n); du = 1e-3; R2 = Red(E0 + (u + du) * d, q, n); gu = (R2.g(a) - R.g(a)) / du; J = np.block([[R.H(a).T, gu[:, None]], [a[None], np.zeros((1, 1))]]); Ji = np.linalg.inv(J); hist = []
    for k in range(it):
        X = Red(E0 + u * d, q, n, False)
        c, r = X.C.solve(t * np.tensordot(a[None], X.B, 1), 12); g = np.einsum('jmi,i,ami->aj', X.B.conj(), D, r).real[0] / t**3; hist.append(abs(r[:, 1:]).max())
        if abs(r[:, 1:]).max() < 3e-16: break
        s = -Ji @ np.r_[g, (a @ a - 1) / 2]; a = a + s[:-1]; u += s[-1]
    return a, u, c, r, X, hist
if __name__ == '__main__':
    from chain_gain import reper
    np.set_printoptions(precision=4, suppress=True, linewidth=160); d = np.zeros((4, 4)); d[0, 1] = 1; a0 = np.array([-.4109, -.3681, -.0294, -.1657, .0753, -.8134]); ok = True; lam = []
    for u in (-.25, -.2):                                               # смена знака критического значения между двумя реперами
        R = Red(reper(8) + u * d, (1, 2, 3), 7); a, l, e = R.newton(a0); lam.append(l); print(f'сдвиг репера {u}: критическое значение 4S = {l:.4f}, точность точки {e:.0e}, многочлен {R.err:.0e}, градиентность {R.asym:.0e}', flush=True)
    ok &= lam[0] * lam[1] < 0; M = []
    for t in (.0005, .001):
        a, u, c, r, X, h = exact(reper(8), d, -.2273, a0 / np.linalg.norm(a0), (1, 2, 3), 7, t, 7); I = X.C.invariants(c).ravel(); full = np.zeros(45); full[IX] = r[0, 0].real; m = full[:9 + 7].reshape(4, 4) / t**4; M.append(m); ok &= h[-1] < 1e-15 and I[0] / t**2 > 1
        print(f'размах {t}: сдвиг репера {u:.5f}, наибольшая строка с k не нуль {h[-1]:.0e}, |H - 1| / t^2 = {I[0] / t**2:.2f}, |y| / t^2 = {I[1] / t**2:.2f}, размах Phi / t = {I[2] / t:.2f}\nсредняя строка e / t^4, след {np.trace(m):.4f}:\n{m}', flush=True)
    ok &= abs(M[0] - M[1]).max() < .02 and abs(M[1]).max() > .1; print('все ожидания выполнены:', bool(ok)); sys.exit(not ok)
