"""Все строки уравнений одного места записи по (Ск21-23), (Ск35) для любого N. Производные точные (сопряжённый проход), без разностей."""
import itertools
import numpy as np
np.seterr(all='ignore')                                                # ложные предупреждения матричного умножения на macOS; конечность проверяется в check.py

def frame(ix_pairs):
    """Форма на именах: B(E_ab, E_cd) = [a = d][b = c]."""
    n = len(ix_pairs); return np.array([[float(p == (q[1], q[0])) for q in ix_pairs] for p in ix_pairs])

def cayley(K, s):
    I = np.eye(K.shape[-1]); X = s[..., None, None] * K / 2; A = np.linalg.inv(I - X); return A @ (I + X), A

def site_rows(F, x, h, eta, scales=(0,)):
    """F.e(p), F.K(p, r, a) (p середина ребра), F.phi(p, a), F.y(p, a); x есть массив мест (m, N). Возвращает строки e, K, Phi, y в единицах h^4."""
    N = eta.shape[0]; m = len(x); ei = np.linalg.inv(eta); w = [(r, s, t, u) for r, t in itertools.permutations(range(N), 2) for s in (1, -1) for u in (1, -1)]
    r, s, t, u = (np.array(v) for v in zip(*w)); L = len(r); I = np.eye(N); sr = s[:, None] * I[r]; ut = u[:, None] * I[t]
    ge = np.zeros((m, N, N)); gK = np.zeros((len(scales), m, N, N, N)); gP = np.zeros((len(scales), m)); gy = np.zeros((len(scales), m, N)); ar = np.arange(L)
    for ia, a in enumerate(scales):
        for c in range(4):                                          # каким углом петли служит место x
            off = (0 * sr, sr, sr + ut, ut)[c]; P0 = x[:, None] - h * off[None]; P1 = P0 + h * sr; P3 = P0 + h * ut; P2 = P1 + h * ut
            def edge(p, q, d, g):
                K = F.K((p + q) / 2, d, a); R, A = cayley(K, g); rho = np.exp(F.phi(q, a) - F.phi(p, a)); B = rho[..., None, None] * R
                ep = F.e(p)[:, ar, :, d].swapaxes(0, 1); eq = F.e(q)[:, ar, :, d].swapaxes(0, 1); k = g[None, :, None] * h / 2
                G = np.zeros((m, L, N + 1, N + 1)); G[..., :N, :N] = B; G[..., :N, N] = k * (ep + (B @ eq[..., None])[..., 0]); G[..., N, N] = 1
                return G, (B, R, A, rho, eq, k, g, d)
            S = (np.broadcast_to(s, (L,)), np.broadcast_to(u, (L,)))
            E = [edge(P0, P1, r, S[0]), edge(P1, P2, t, S[1]), edge(P0, P3, t, S[1]), edge(P3, P2, r, S[0])]
            G1, G2, G3, G4 = (v[0] for v in E); M = np.linalg.inv(G3 @ G4); H = G1 @ G2 @ M
            e = F.e(P0); b = np.linalg.inv(e); D = np.linalg.det(e); y = F.y(P0, a); br = b[:, ar, r]; bt = b[:, ar, t]
            Z = lambda v: np.concatenate([v @ eta.T, (v * y).sum(-1, keepdims=True)], -1); wt = (s * u)[None] * D
            P = np.zeros_like(G1); P[..., :N, :] = wt[..., None, None] * (br[..., :, None] * Z(bt)[..., None, :] - bt[..., :, None] * Z(br)[..., None, :])
            T = lambda A: A.swapaxes(-1, -2)
            if c == 0:                                              # буквы начала: e и y в самом месте x
                H1, H2 = H[..., :N, :N], H[..., :N, N]; f = (P * H).sum((-1, -2)); db = np.zeros((m, L, N, N))
                for p, q, sg in ((r, t, 1), (t, r, -1)):
                    bp, bq = b[:, ar, p], b[:, ar, q]; V = (H1 @ (bq @ eta.T)[..., None])[..., 0] + H2 * (bq * y).sum(-1, keepdims=True); hp = (bp * H2).sum(-1, keepdims=True)
                    db[:, ar, p] += sg * wt[..., None] * V; db[:, ar, q] += sg * wt[..., None] * ((T(H1) @ bp[..., None])[..., 0] @ eta + hp * y)
                    gy[ia] += (sg * wt[..., None] * hp * bq).sum(1)
                ge += (f[..., None, None] * T(b) - T(b) @ db @ T(b)).sum(1)
            adj = [P @ T(G2 @ M), T(G1) @ P @ T(M), -T(H) @ P @ T(G4 @ M), -T(H @ G3) @ P @ T(M)]
            ends = [(0, 1), (1, 2), (0, 3), (3, 2)]
            for A4, (_, dat), (i, j) in zip(adj, E, ends):
                if c not in (i, j): continue
                B, R, Ai, rho, eq, k, g, d = dat; aB, at = A4[..., :N, :N], A4[..., :N, N]; full = aB + (k * at)[..., :, None] * eq[..., None, :]
                fphi = (full * B).sum((-1, -2)); gP[ia] += (fphi if c == j else -fphi).sum(1)
                vec = k * (at if c == i else (T(B) @ at[..., None])[..., 0]); 
                for q in range(N): ge[:, :, q] += vec[:, d == q].sum(1)
                here = (g == 1) if c == i else (g == -1)           # ребро x -> x + d
                if here.any():
                    X = (g / 2)[None, :, None, None] * (T(Ai) @ (rho[..., None, None] * full) @ T(R + np.eye(N))); X = ei.T @ X; X = X - T(X)
                    for q in range(N): gK[ia][:, q] += X[:, here & (d == q)].sum(1)
    c = 1 / (32 * h * h); return ge * c, gK * c, gP * c, gy * c

class Waves:
    """Волны B4-08e в осях имён: g = sum dx_a^2 + sum (2 du dv + H du^2), u вдоль (a, b), v вдоль (b, a), H = sum_c coef[ab][c] x_c^2 * f(u). S выбирает набор.
    boost: рамка повёрнута в каждом месте по-своему, растяжение exp(+-theta) вдоль (a, b) и (b, a), theta зависит от всех координат."""
    def __init__(s, S, coef, h, w=None, yc=0., f=lambda u: 1 + np.sin(u), boost=0.):
        s.h, s.boost = h, boost
        s.names = [(a, b) for a in S for b in S]; s.N = len(s.names); s.eta = frame(s.names); s.S = S; s.f = f; s.w = w or {}; s.yc = yc
        s.at = {p: i for i, p in enumerate(s.names)}; s.pairs = [(a, b) for a in S for b in S if a < b]; s.coef = coef
    def H(s, p, ab):
        u = p[..., s.at[ab]]; X = {a: p[..., s.at[(a, a)]] for a in s.S}; f = s.f(u) if ab not in s.w else 1 + 0 * u
        return sum(s.coef[ab][a] * X[a]**2 for a in s.S) * f, {a: 2 * s.coef[ab][a] * X[a] * f for a in s.S}
    def theta(s, p, ab):
        k = np.array([.3 + .17 * ((3 * a + 5 * b + 7 * ab[0] + 2 * ab[1]) % 5) for a, b in s.names]); z = p @ k
        return s.boost * np.sin(z), s.boost * np.cos(z)[..., None] * k
    def e(s, p):
        E = np.broadcast_to(np.eye(s.N), p.shape + (s.N,)).copy()
        for a, b in s.pairs: E[..., s.at[(b, a)], s.at[(a, b)]] += s.H(p, (a, b))[0] / 2
        for a, b in s.pairs: x = np.exp(s.theta(p, (a, b))[0])[..., None]; E[..., s.at[(a, b)], :] *= x; E[..., s.at[(b, a)], :] /= x
        return E
    def vhat(s, p):                                                 # e g^{-1} dPhi = eta e^{-T} dPhi
        d = np.zeros(p.shape)
        for ab, w in s.w.items():
            if ab in s.at: d[..., s.at[ab]] = w
        return (s.eta @ np.linalg.inv(s.e(p)).swapaxes(-1, -2) @ d[..., None])[..., 0]
    def omega(s, p, r):
        W = np.zeros(p.shape + (s.N,)); r = np.broadcast_to(r, p.shape[:-1])
        for ab in s.pairs:
            i = s.at[ab]; j = s.at[ab[::-1]]; on = (r == i) * 1.; dH = s.H(p, ab)[1]
            for a in s.S: k = s.at[(a, a)]; W[..., j, k] += on * dH[a] / 2; W[..., k, i] -= on * dH[a] / 2
        if s.boost:
            for ab in s.pairs:
                i = s.at[ab]; j = s.at[ab[::-1]]; th, dth = s.theta(p, ab); x = np.exp(th)[..., None]
                W[..., i, :] *= x; W[..., :, i] /= x; W[..., j, :] /= x; W[..., :, j] *= x
                g = np.take_along_axis(dth, r[..., None], -1)[..., 0]; W[..., i, i] -= g; W[..., j, j] += g
        if s.w:
            v = s.vhat(p); er = np.take_along_axis(s.e(p), r[..., None, None] * np.ones(p.shape + (1,), int), -1)[..., 0]
            W -= (v[..., :, None] * er[..., None, :] - er[..., :, None] * v[..., None, :]) @ s.eta
        return W
    def K(s, p, r, a): return s.h * s.omega(p, r)
    def phi(s, p, a): return sum((w * p[..., s.at[ab]] for ab, w in s.w.items() if ab in s.at), 0 * p[..., 0])
    def y(s, p, a): return s.yc * s.vhat(p) if s.w else 0 * p

class Kasner:
    """Пара имён несёт g = dt^2 - sum t^(2p) dx^2, остальные направления плоские. Оси t, z, x_a, x_b и далее."""
    def __init__(s, N, h, p=(-1/3, 2/3, 2/3)): s.N, s.h = N, h; s.p = np.array(p); s.eta = np.diag([1.] + [-1.] * 3 + ([1.] * ((N - 4) // 2) + [-1.] * (N - 4 - (N - 4) // 2)))
    def e(s, p):
        E = np.broadcast_to(np.eye(s.N), p.shape + (s.N,)).copy()
        for i in (1, 2, 3): E[..., i, i] = p[..., 0]**s.p[i - 1]
        return E
    def K(s, p, r, a):
        W = np.zeros(p.shape + (s.N,)); r = np.broadcast_to(r, p.shape[:-1])
        for i in (1, 2, 3): v = (r == i) * s.p[i - 1] * p[..., 0]**(s.p[i - 1] - 1); W[..., i, 0] = v; W[..., 0, i] = v
        return s.h * W
    def phi(s, p, a): return 0 * p[..., 0]
    def y(s, p, a): return 0 * p
