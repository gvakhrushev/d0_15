"""Модуль: все строки одного места записи по (Ск21-23), (Ск35), точный сопряжённый проход. Взят из work/B4-09/rows.py (PR 492) без изменений в счёте."""
import itertools
import numpy as np
np.seterr(all='ignore')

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
