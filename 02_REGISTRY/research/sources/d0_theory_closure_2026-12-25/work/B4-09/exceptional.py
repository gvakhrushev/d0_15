"""Световая волна трёх имён с непостоянными мерками на исключительных реперах (RESULT_RU.md, теорема 10)."""
import sys, itertools
import numpy as np
from rows import site_rows, frame
np.seterr(all='ignore')

NAMES = [(a, b) for a in range(3) for b in range(3)]; AT = {p: i for i, p in enumerate(NAMES)}; ETA = frame(NAMES); N = 9
UP = [AT[p] for p in ((0, 1), (1, 2), (0, 2))]; LO = [AT[p[::-1]] for p in ((0, 1), (1, 2), (0, 2))]
PAIRS = [[AT[p] for p in NAMES if set(p) <= set(s)] for s in itertools.combinations(range(3), 2)]
k = np.zeros(N); k[UP] = 1                                                     # u есть сумма трёх координат E_ab, a < b

def rate(z):                                                                   # (ln b0)'/(ln b1)' из условия на связь, z = b0/b1
    x = 2 / (2 + z); return (13 / 21 - 2 * x) / (4 / 3 - 2 * x)

def rhs(v):                                                                    # v = ln b0, ln b1, r = (ln b1)', U
    b0, b1 = np.exp(v[0]), np.exp(v[1]); r, U = v[2], v[3]; q = rate(b0 / b1) * r; x = 2 * b1 / (b0 + 2 * b1); D = 2 / 7 * (b0 + 2 * b1) / 3
    F = 3.5 * D / U; dF = 3.5 * (D * ((1 - x) * q + x * r) / U - D * D / U**2)
    return np.array([q, r, (-r * r + 2 * q * r - dF - F * F + q * F) / 2, D])

class Wave:
    """Решение на |u| <= 2.2 таблицей с шагом 1e-3 и местным рядом RK4."""
    def __init__(s, S=None, h=.1, bad=0., v0=(np.log(4.), 0., .3, 2.)):
        s.S = list(range(N)) if S is None else S; s.h, s.bad = h, bad; s.d = 1e-3; m = 2200; s.m = m; T = [np.array(v0)]; B = [np.array(v0)]
        for _ in range(m): T.append(s.rk(T[-1], s.d)); B.append(s.rk(B[-1], -s.d))
        s.tab = np.array(B[:0:-1] + T).T
    @staticmethod
    def rk(v, d): a = rhs(v); b = rhs(v + d / 2 * a); c = rhs(v + d / 2 * b); e = rhs(v + d * c); return v + d / 6 * (a + 2 * b + 2 * c + e)
    def state(s, u): j = np.rint(u / s.d).astype(int); return s.rk(s.tab[:, j + s.m], u - j * s.d)
    def u(s, p): return p @ k[s.S]
    def fields(s, u):
        """Полный репер e, след. буквы: Phi, Phi', P = e^{-T} dPhi / Phi', и связь по каждому столбцу."""
        v = s.state(u); dv = rhs(v); b0, b1 = np.exp(v[0]), np.exp(v[1]); db0, db1 = b0 * dv[0], b1 * dv[1]; ph = -.5 * np.log(v[3]); dph = -.5 * dv[3] / v[3]
        J, I3 = np.ones((3, 3)), np.eye(3); A = -I3 / 14 + 5 / 14 * J; sh = u.shape
        E = np.broadcast_to(np.eye(N), sh + (N, N)).copy(); dE = np.zeros_like(E)
        E[..., np.ix_(UP, UP)[0], np.ix_(UP, UP)[1]] = A; L = np.ix_(LO, LO)
        E[(...,) + L] = b1[..., None, None] * I3 + ((b0 - b1) / 3)[..., None, None] * J; dE[(...,) + L] = db1[..., None, None] * I3 + ((db0 - db1) / 3)[..., None, None] * J
        M = ETA @ dE @ np.linalg.inv(E); sy, an = (M + M.swapaxes(-1, -2)) / 2, (M - M.swapaxes(-1, -2)) / 2; kap = k      # для E = e^Phi e: E^T k = k
        sE = sy @ E; w = np.einsum('b,...ar->...rab', kap, sE) - np.einsum('a,...br->...rab', kap, sE) - np.einsum('...ab,r->...rab', an, k)
        return E * np.exp(-ph)[..., None, None], ph, dph, np.exp(ph)[..., None] * kap, np.einsum('ab,...rbc->...rac', ETA, w)
    def cut(s, X): return X[(...,) + np.ix_(s.S, s.S)]
    def e(s, p): return s.cut(s.fields(s.u(p))[0])
    def phi(s, p, a): return s.fields(s.u(p))[1]
    def y(s, p, a): f = s.fields(s.u(p)); return ((1 + s.bad) * 2 * (N - 2) * f[2][..., None] * (f[3] @ ETA))[..., s.S]
    def K(s, p, r, a):
        W = s.fields(s.u(p))[4]; c = np.asarray(s.S)[np.broadcast_to(r, p.shape[:-1])]
        return s.h * s.cut(np.take_along_axis(W, c[..., None, None, None], -3)[..., 0, :, :])

def limit_check(us):
    """Независимо от вывода: Риччи конечными разностями по u, кручение и правило для y."""
    w = Wave(); out = np.zeros(4); d = 2e-3
    for u in us:
        es = [w.fields(np.array(u + j * d))[0] for j in (-2, -1, 0, 1, 2)]; e0, ph, dph, P, om = w.fields(np.array(u)); D1 = lambda f: (f[0] - 8 * f[1] + 8 * f[3] - f[4]) / (12 * d); D2 = lambda f: (-f[0] + 16 * f[1] - 30 * f[2] + 16 * f[3] - f[4]) / (12 * d * d)
        for S, ndim in [(list(range(N)), N)] + [(S, 4) for S in PAIRS]:
            I = np.ix_(S, S); kk = k[S]; et = ETA[I]; g = [e[I].T @ et @ e[I] for e in es]; g0, h, h2 = g[2], D1(g), D2(g); G = np.linalg.inv(g0); dG = -G @ h @ G
            Gm = lambda G, h: .5 * (np.einsum('m,ln->lmn', kk, G @ h) + np.einsum('n,lm->lmn', kk, G @ h) - np.einsum('l,mn->lmn', G @ kk, h))
            C = Gm(G, h); dC = Gm(G, h2) + Gm(dG, h); tr = np.einsum('llm->m', C); dtr = np.einsum('llm->m', dC)
            R = np.einsum('l,lmn->mn', kk, dC) - np.outer(dtr, kk) + np.einsum('s,smn->mn', tr, C) - np.einsum('lns,slm->mn', C, C); b = np.linalg.inv(e0[I]); c = (ndim - 1) * (ndim - 2) * dph**2
            out[0] = max(out[0], abs(b.T @ (R - c * np.outer(kk, kk)) @ b).max() / dph**2)
            de = D1([e[I] for e in es]); o = om[S][:, S][:, :, S]; Tor = np.einsum('r,at->art', kk, de) + np.einsum('rab,bt->art', o, e0[I]) + dph * np.einsum('r,at->art', kk, e0[I]); out[1] = max(out[1], abs(Tor - Tor.swapaxes(1, 2)).max())
            out[2] = max(out[2], abs((ndim - 2) * b.T @ kk - (N - 2) * (P[S])).max()); out[3] = max(out[3], abs(kk @ G @ kk))
    return out

if __name__ == '__main__':
    rng = np.random.default_rng(5); w = Wave(); us = np.linspace(-1.5, 1.5, 13)
    if sys.argv[1] == 'limit':
        r = limit_check(us); print('предельные уравнения, 13 значений u, полный набор и три пары:'); print('  Риччи %.1e  связь %.1e  правило y %.1e  |dPhi|^2 %.1e' % tuple(r))
        f = [w.fields(np.array(u)) for u in us]; print('  Phi от %.3f до %.3f, Phi\' от %.3f до %.3f' % (f[0][1], f[-1][1], f[0][2], f[-1][2])); print('  наименьшие det: пары %.3f, полный %.4f' % (min(np.linalg.det(x[0][np.ix_(S, S)]) for x in f for S in PAIRS), min(np.linalg.det(x[0]) for x in f)))
        def rank(e): return np.linalg.matrix_rank(np.concatenate([(N - 2) * np.eye(N)[S] - 2 * np.linalg.solve(e[np.ix_(S, S)].T, e[:, S].T) for S in PAIRS]), tol=1e-9)
        print('  ранг системы теоремы 6 на этих реперах:', sorted({int(rank(x[0])) for x in f}), 'из', N)
    if sys.argv[1] in ('pair', 'triple'):
        sets = PAIRS if sys.argv[1] == 'pair' else [list(range(N))]; m = 60 if sys.argv[1] == 'pair' else 8
        for n in ((8, 16, 32, 64) if sys.argv[1] == 'pair' else (8, 16, 32)):
            for bad in (0., .5):
                mx = np.zeros(4)
                for S in sets:
                    F = Wave(S, 1 / n, bad); x = np.rint(rng.uniform(-.4, .4, (m, len(S))) * n) / n; g = site_rows(F, x, 1 / n, ETA[np.ix_(S, S)]); assert all(np.isfinite(v).all() for v in g); mx = np.maximum(mx, [abs(v).max() for v in g])
                print(f'  {sys.argv[1]} n={n:3d} y*{1 + bad}: e %.2e  K %.2e  Phi %.2e  y %.2e' % tuple(mx), flush=True)
