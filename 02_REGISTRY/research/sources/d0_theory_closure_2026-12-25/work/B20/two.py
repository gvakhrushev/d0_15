"""Точные записи на двух уровнях: много стартов, для каждой строение."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
def rot(w): K = np.einsum('...p,pab->...ab', w, GEN); return np.linalg.solve(I4-K/2, I4+K/2), K
def rank(M, t=1e-6): return int((np.linalg.svd(M, compute_uv=False) > t).sum()) if M.size else 0
def algebra(vs):
    """размерность алгебры, порождённой матрицами"""
    B = [v/np.linalg.norm(v) for v in vs if np.linalg.norm(v) > 1e-6]
    if not B: return 0
    d = rank(np.array(B).reshape(len(B), -1), 1e-5)
    while True:
        _, s, V = np.linalg.svd(np.array(B).reshape(len(B), -1), full_matrices=False); b = V[s > 1e-5].reshape(-1, 4, 4)
        C = [x for x in b]+[p@q-q@p for i, p in enumerate(b) for q in b[:i]]; B = C; e = rank(np.array(C).reshape(len(C), -1), 1e-5)
        if e == d: return d
        d = e
def info(shape, y, w):
    G = Torus(shape); R, K = rot(w); n = G.nb; F = {}
    for r in range(4):
        for t in range(r+1, 4):
            H = R[:, r]@R[n[r, 1], t]@np.linalg.inv(R[:, t]@R[n[t, 1], r]); F[r, t] = abs(H-I4).max()
    act = [round(float(abs(w[:, r]).max()), 2) for r in range(4)]
    dep = [''.join(str(a) for a in range(4) if shape[a] > 1 and abs(w[:, r]-w[n[a, 1], r]).max() > 1e-5) for r in range(4)]
    return act, dep, algebra(list(K.reshape(-1, 4, 4))), round(float(max(F.values())), 3), {k: round(float(v), 2) for k, v in F.items() if v > 1e-5}
def go(a):
    shape, fr, c, seed = a; rng = np.random.default_rng([seed, fr, int(100*c), 20]); e = I4.copy() if fr == 0 else random_e(np.random.default_rng(100+fr), .25)
    s = Sys(shape, e, c, 2); amp = rng.uniform(.1, 1); v = np.concatenate([.05*rng.normal(size=4*s.N), amp*c*rng.normal(size=24*s.N)]); v, f = solve(s, v, 160); r = np.sqrt(f)
    y, w = v[:4*s.N].reshape(-1, 4), v[4*s.N:].reshape(-1, 4, 6); T1 = s.tor(shape, 1); sh, yc, wc = coarse(T1.X, T1.nb, shape, y[None], w[None])
    if r > 1e-7: return a, r, None, None, None, float(abs(y).max()), v
    nul = int((np.linalg.svd(s.jac(v), compute_uv=False) < 1e-6).sum()); return a, r, nul, info(shape, y, w), info(sh, yc[0], wc[0]), float(abs(y).max()), v
if __name__ == '__main__':
    J = [((1, 1, 4, 4), fr, c, sd) for sd in range(8) for fr in (1, 2, 3) for c in (.3, 1.)]; out = []; name = 'two_sol.npy'
    if len(sys.argv) > 1: J = [(tuple(map(int, sys.argv[1].split(','))), fr, c, sd) for sd in range(int(sys.argv[2])) for fr in (1, 2) for c in (.3, 1.)]; name = None
    with ProcessPoolExecutor(8) as ex:
        for a, r, nul, f, cinf, ym, v in ex.map(go, J):
            print(a[1:], f'{r:.1e}', '' if nul is None else f'ядро {nul} | мелкий: размах {f[0]} зависит {f[1]} алгебра {f[2]} кривизна {f[4]} | старший: {cinf[0]} {cinf[1]} алгебра {cinf[2]} кривизна {cinf[4]} | y {ym:.0e}', flush=True)
            if nul is not None: out.append((a, v))
    if name: np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), np.array([np.concatenate([[a[1], a[2], a[3]], v]) for a, v in out]))
