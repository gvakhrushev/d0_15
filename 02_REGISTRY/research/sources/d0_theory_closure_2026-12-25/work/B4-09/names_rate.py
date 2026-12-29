"""К ALL_LEVELS_RU.md. Точная линейная цепь невидимых волн (поля от трёх координат): волна k уровня 0 продолжена на L уровней, все строки всех уровней нулевые, старые буквы целы.
Минимизируется наибольший шаг букв (e и Phi) на последнем уровне. Печатается отношение к шагу уровня 0. Запуск: names_rate.py FILE L"""
import sys, itertools, time
import numpy as np, chain_gain as cg
from name_jitter import EVEN
IX = np.where(EVEN)[0]; LET = [i for i, q in enumerate(IX) if q < 41]; EP = [i for i, q in enumerate(IX) if q < 17]; NN = cg.NN
def null(M): u, s, v = np.linalg.svd(M); return v[(s > 1e-8).sum():].conj().T
class Chain:
    def __init__(s, C, k, L):
        s.L = L; ks = [k[None]]
        for _ in range(L): ks.append((ks[-1][:, None] / 2 + np.pi * NN).reshape(-1, 3))
        s.ks = ks; s.N = [[null(M) for M in cg.mat(q, C)[:, IX][:, :, IX]] for q in ks]; p = ks[L]; n = len(p); d = s.N[L][0].shape[1]; assert all(N.shape[1] == d for q in s.N for N in q); s.d = d
        Z = np.zeros((n, len(IX), n * d), complex)
        for i in range(n): Z[i, :, i * d:(i + 1) * d] = s.N[L][i]
        s.top = Z; con = []
        for l in range(L, 0, -1):                                       # собрать в уровень l - 1 и потребовать невидимости там
            q = ks[l]; R = np.ones((len(q), len(IX))); f = np.repeat(2 * np.cos(q / 2) * (-1.)**np.tile(NN, (len(q) // 8, 1)), 6, 1); full = np.ones((len(q), 45)); full[:, 17:35] = f; full[:, 35:41] = 2; R = full[:, IX]
            Z = (R[:, :, None] * Z).reshape(-1, 8, len(IX), n * d).sum(1); Z[:, [i for i in range(len(IX)) if i not in LET]] = 0
            for i in range(len(Z)): N = s.N[l - 1][i]; con.append(Z[i] - N @ (N.conj().T @ Z[i]))
        s.con = np.concatenate(con); s.low = s.N[0][0].conj().T @ Z[0]  # d x (n d): уровень 0 в базисе невидимых
        off = np.array(list(itertools.product(range(2**L), repeat=3))); B = []
        for r in range(3):
            ph = np.exp(1j * off @ p.T) * (np.exp(1j * p[:, r]) - 1)[None]; B.append(np.einsum('oi,iaj->oaj', ph, s.top[:, EP], optimize=True).reshape(-1, n * d))
        s.A = np.concatenate(B)
    def best(s, a, it=60):
        """a: состав волны уровня 0 в базисе невидимых."""
        W = np.vstack([s.con, s.low]); b = np.r_[np.zeros(len(s.con)), a]; u, S, v = np.linalg.svd(W, full_matrices=True); r = (S > 1e-9 * S[0]).sum(); x0 = v[:r].conj().T @ ((u[:, :r].conj().T @ b) / S[:r]); res = np.linalg.norm(W @ x0 - b); F = v[r:].conj().T
        A0, y0 = s.A @ F, s.A @ x0; g = np.zeros(F.shape[1], complex); w = np.ones(len(y0)); m = np.inf
        for _ in range(it):                                             # минимум наибольшего: веса по Лоусону
            sw = np.sqrt(w)[:, None]; g = -np.linalg.lstsq(sw * A0, sw[:, 0] * y0, rcond=1e-12)[0]; z = abs(A0 @ g + y0); m = min(m, z.max()); lo = np.sqrt((w * z**2).sum() / w.sum()); w = w * (z / z.max())**1 + 1e-14; w /= w.sum()
        return m, lo, res, F.shape[1]
if __name__ == '__main__':
    z = np.load(sys.argv[1]); C = z['C']; L = int(sys.argv[2]); rg = np.random.default_rng(0); t0 = time.time(); np.set_printoptions(precision=3)
    for k in rg.uniform(-2.5, 2.5, (int(sys.argv[3]), 3)):
        c = Chain(C, k, L); N = c.N[0][0]; ei = [i for i in range(len(EP)) if EP[i] < 16]; phi = [i for i in EP if IX[i] == 16][0]
        ec = list(IX).index(0); K = [i for i, q in enumerate(IX) if 17 <= q < 41]; u, S, v = np.linalg.svd(N[K + [phi]]); nm = v[-1].conj()                       # волна имён: K = Phi = 0
        rot = np.linalg.svd(N[[phi]])[2][1:].conj().T; Q = np.linalg.qr(np.c_[nm, rot])[0]; V = np.linalg.svd(np.eye(c.d) - Q[:, :c.d - 1] @ Q[:, :c.d - 1].conj().T)[0][:, 0]
        out = []
        for a in (nm, V):
            st = np.abs((np.exp(1j * k) - 1)[:, None] * (N[EP] @ a)[None]).max(); m, lo, res, free = c.best(a); out.append((m / st, lo / st))
        print(np.round(k, 2), 'имена: шаг не меньше %.3f, достигнут %.3f;' % out[0][::-1], 'V: %.3f, %.3f' % out[1][::-1], 'свободных', free, f'невязка {res:.0e} {time.time() - t0:.0f} с', flush=True)
