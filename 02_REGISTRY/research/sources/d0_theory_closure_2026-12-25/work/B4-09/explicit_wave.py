# -*- coding: utf-8 -*-
"""Явные волны трёх имён. symbolic: Phi = ln(u)/8, H = -(35/64)(x1^2+x2^2+x3^2)/u^2. free: Phi(u) произвольна. Символьно Риччи, связь и правило y; loops: строки на петлях."""
import sys, itertools
import numpy as np, sympy as sp
from rows import site_rows, frame
NAMES = [(a, b) for a in range(3) for b in range(3)]; AT = {p: i for i, p in enumerate(NAMES)}; ETA = frame(NAMES); N = 9
UP = [AT[p] for p in ((0, 1), (1, 2), (0, 2))]; LO = [AT[p[::-1]] for p in ((0, 1), (1, 2), (0, 2))]; DG = [AT[(a, a)] for a in range(3)]
SETS = [[AT[p] for p in NAMES if set(p) <= set(s)] for s in ((0, 1), (0, 2), (1, 2))] + [list(range(N))]

def christoffel(g, X):
    G = g.inv(); n = len(X); d = [[[sp.diff(g[i, j], x) for x in X] for j in range(n)] for i in range(n)]
    return [[[sp.together(sum(G[l, s] * (d[s][m][k] + d[s][k][m] - d[m][k][s]) for s in range(n)) / 2) for k in range(n)] for m in range(n)] for l in range(n)]

def torsion(e, w, X, R, C):
    """Кручение среза: d theta^A + sum_{B в C} w^A_B ^ theta^B на направлениях R, A в C."""
    return [sp.diff(e[A, n], X[m]) - sp.diff(e[A, m], X[n]) + sum(w[m][A, B] * e[B, n] - w[n][A, B] * e[B, m] for B in C) for A in C for m, n in itertools.combinations(R, 2)]

def symbolic(free=False):
    X = list(sp.symbols('z0:9')); u = sum(X[i] for i in UP); R = sp.Rational; eh = sp.zeros(N); one = sp.ones(3, 3); A = sp.Matrix(3, 3, lambda i, j: R(2, 7) if i == j else R(5, 14))
    ph = sp.Function('F')(u) if free else sp.log(u) / 8; s = sp.diff(ph, X[UP[0]])**2; r = sp.diff(ph, X[UP[0]], 2); H = sp.zeros(3)
    for a in range(3):                                                                 # A^T H^a = (c_9/3) 11^T + beta (v 1^T + 1 v^T), v = e_(пара без a) - 1/3
        v = sp.Matrix([int(a not in p) - R(1, 3) for p in ((0, 1), (1, 2), (0, 2))]); o = sp.ones(3, 1)
        H += X[DG[a]]**2 * A.T.inv() * (7 * (7 * s - r) / 3 * one - 7 * (8 * s + r) / 26 * (v * o.T + o * v.T))
    for i in DG: eh[i, i] = 1
    for i in range(3):
        eh[LO[i], LO[i]] = 1
        for j in range(3): eh[UP[i], UP[j]] = A[i, j]; eh[LO[i], UP[j]] = -sp.simplify(H[i, j]) / 2
    if not free: print('   H/2 на всех местах одинаково:', all(sp.simplify(eh[LO[i], UP[j]] + R(35, 128) * sum(X[a]**2 for a in DG) / u**2) == 0 for i in range(3) for j in range(3)))
    et = sp.Matrix(ETA.astype(int).tolist()); k = sp.Matrix([int(i in UP) for i in range(N)]); kap = (eh.T).solve(k); W = None
    for S in [SETS[3]] + SETS[:3]:
        n = len(S); xs = [X[i] for i in S]; e = eh.extract(S, S); h = (e.T * et.extract(S, S) * e).applyfunc(sp.expand); C = christoffel(h, xs)
        d = [sp.diff(ph, x) for x in xs]; hi = h.inv(); up = [sp.expand(sum(hi[l, t] * d[t] for t in range(n))) for l in range(n)]
        if W is None: ei = eh.inv(); W = [(eh * sp.Matrix(N, N, lambda l, t: C[l][m][t]) * ei - eh.diff(X[m]) * ei).applyfunc(sp.expand) for m in range(N)]      # связь полного репера
        tor = sum(sp.simplify(t) != 0 for t in torsion(eh, W, X, S, S))
        Cg = [[[C[l][m][q] - int(l == m) * d[q] - int(l == q) * d[m] + h[m, q] * up[l] for q in range(n)] for m in range(n)] for l in range(n)]; bad = 0
        for m in range(n):
            for q in range(m, n):
                ric = sum(sp.diff(Cg[l][m][q], xs[l]) - sp.diff(Cg[l][m][l], xs[q]) + sum(Cg[l][l][t] * Cg[t][m][q] - Cg[l][q][t] * Cg[t][m][l] for t in range(n)) for l in range(n))
                bad += sp.simplify(ric - (n - 1) * (n - 2) * d[m] * d[q]) != 0
        rule = sp.simplify((n - 2) * e.T.solve(k.extract(S, [0])) - (N - 2) * kap.extract(S, [0])) == sp.zeros(n, 1)
        print(f'   направлений {n}: ненулевых компонент R - c dPhi dPhi: {bad}; кручение среза: {tor}; правило y: {rule}; det e^ = {sp.factor(e.det())}; |dPhi|^2 = {sp.simplify(sum(a * b for a, b in zip(up, d)))}', flush=True)
def free(): symbolic(True)

def lc(e, de, eta):
    """Связь репера без кручения: de[..., A, m, n] = d_n e^A_m. Возвращает omega[..., r, A, B] (верхний, нижний)."""
    b = np.linalg.inv(e); F = de.swapaxes(-1, -2) - de; F = np.einsum('ac,...cmn,...mb,...nd->...abd', eta, F, b, b, optimize=True)      # F_A(e_B, e_C)
    w = .5 * (F + np.einsum('...bca->...abc', F) - np.einsum('...cab->...abc', F)); return np.einsum('ad,...dbc,...cr->...rab', np.linalg.inv(eta), w, e, optimize=True)

class Explicit:
    """Полная запись, S вырезает набор; координаты вне S закреплены в base."""
    def __init__(s, S, h, base, bad=0.): s.S, s.h, s.base, s.bad = S, h, np.array(base, float), bad
    def lift(s, p): q = np.broadcast_to(s.base, p.shape[:-1] + (N,)).copy(); q[..., s.S] = p; return q
    def hat(s, q):
        k = np.zeros(N); k[UP] = 1; u = q @ k; x = q[..., DG]; c = -35 / 64 * (1 + s.bad); H = c * (x**2).sum(-1) / u**2; E = np.zeros(q.shape + (N,)); dE = np.zeros(q.shape + (N, N)); dH = (-2 * H / u)[..., None] * k; dH[..., DG] += 2 * c * x / u[..., None]**2
        for i in DG: E[..., i, i] = 1
        for i in range(3):
            E[..., LO[i], LO[i]] = 1
            for j in range(3): E[..., UP[i], UP[j]] = 2 / 7 if i == j else 5 / 14; E[..., LO[i], UP[j]] = H / 2; dE[..., LO[i], UP[j], :] = dH / 2
        return u, k, E, dE
    def cut(s, X): return X[(...,) + np.ix_(s.S, s.S)]
    def e(s, p): u, k, E, _ = s.hat(s.lift(p)); return s.cut(E) * u[..., None, None]**-.125
    def phi(s, p, a): return np.log(s.lift(p)[..., UP].sum(-1)) / 8
    def y(s, p, a): u, k, E, _ = s.hat(s.lift(p)); P = np.einsum('...ba,b->...a', np.linalg.inv(E), k) * (u**.125 / (8 * u))[..., None]; return (2 * (N - 2) * P @ ETA)[..., s.S]
    def K(s, p, r, a):
        u, k, E, dE = s.hat(s.lift(p)); W = lc(E, dE, ETA); c = np.asarray(s.S)[np.broadcast_to(r, p.shape[:-1])]; return s.h * s.cut(np.take_along_axis(W, c[..., None, None, None], -3)[..., 0, :, :])

def loops():
    rng = np.random.default_rng(2)
    for S, m, ns in [(S, 40, (8, 16, 32)) for S in SETS[:3]] + [(SETS[3], 6, (8, 16, 32))]:
        for bad in (0., .5):
            for n in ns:
                b = rng.uniform(-.5, .5, N); b[UP] = 1 / 3 + rng.uniform(-.1, .1, 3); b = np.rint(b * n) / n; x = np.rint((rng.uniform(-.5, .5, (m, len(S))) * np.where(np.isin(S, UP), .2, 1) + np.where(np.isin(S, UP), 1 / 3, 0)) * n) / n
                g = site_rows(Explicit(S, 1 / n, b, bad), x, 1 / n, ETA[np.ix_(S, S)]); print(f'   направлений {len(S)}, n = {n:2}, H*{1 + bad}: e, K, Phi, y =', ' '.join('%.1e' % abs(v).max() for v in g), flush=True)
if __name__ == '__main__': globals()[sys.argv[1]]()
