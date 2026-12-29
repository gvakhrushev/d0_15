"""К B46. 1: билинейность обхода точным рангом по простому модулю. 2: линейность строк связи и y по (u, Y) при постоянной theta. 3: одноуровневая запись с постоянным световым поворотом."""
import os, sys, itertools
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31', 'B41', 'B42')]; from lat import *
rng = np.random.default_rng(4); P_ = 2147483629
def rank_mod(M):
    M = M % P_; r = 0
    for c in range(M.shape[1]):
        p = np.nonzero(M[r:, c])[0]
        if not len(p): continue
        p = p[0]+r; M[[r, p]] = M[[p, r]]; M[r, c:] = M[r, c:]*pow(int(M[r, c]), -1, P_) % P_; z = np.nonzero(M[:, c])[0]; z = z[z > r]
        for i in range(0, len(z), 500): q = z[i:i+500]; M[q, c:] = (M[q, c:]-M[q, c][:, None]*M[r, c:] % P_) % P_
        r += 1
        if r == len(M): break
    return r
G5 = Torus((5,)*4); X5 = G5.X-2; C0 = np.where(~X5.any(1))[0][0]
if __name__ == '__main__':
    ok = True
    V = [np.array(v) for v in itertools.product((-1, 0, 1), repeat=4) if any(v) and next(c for c in v if c) > 0 and sum(map(abs, v)) <= 2]+[np.array([1, n, 0, 0]) for n in (-3, -2, 2, 3)]
    pr = {}
    for i, j in itertools.combinations(range(len(V)), 2):
        W = np.array([V[i], V[j]]); g = np.gcd.reduce([abs(round(np.linalg.det(W[:, list(c)]))) for c in itertools.combinations(range(4), 2)])
        if g == 1: pr[i, j] = len(pr)
    R = []; used = set(); L = list(itertools.combinations(range(len(V)), 4)); rng.shuffle(L)
    for q in L:
        d = round(np.linalg.det(np.array([V[i] for i in q], float).T))
        if abs(d) != 1: continue
        Bd = np.rint(np.linalg.inv(np.array([V[i] for i in q], float).T)).astype(np.int64)
        for a in range(4):
            r = np.zeros(4*len(pr), np.int64)
            for c in range(4):
                if c != a: k = (q[c], q[a]); s = 1 if k in pr else -1; k = k if s > 0 else k[::-1]; r[4*pr[k]:4*pr[k]+4] += s*Bd[c]; used.add(k)
            R.append(r)
    R = np.array(R); nul = R.shape[1]-rank_mod(R.copy()); print(f'1. векторов {len(V)}, пар {len(pr)}, в строках встречаются {len(used)}, строк {len(R)}: решений не больше {nul}, билинейных без следа 20', flush=True); ok &= nul == 20 and len(used) == len(pr)
    # 2. theta постоянна, K = 0: e = exp(-f) theta; строки связи и y при любых f и y
    th = random_e(rng, .4); N = G5.N; w0 = np.zeros((N, 4, 6))
    def rk(u, Y): f = -np.log(u)/2; g = G5.grad(np.exp(-f)[:, None, None]*th, f, np.exp(3*f)[:, None]*Y, w0); return g[4][C0], g[3][C0]
    u1, u2 = np.exp(rng.normal(size=(2, N))*.5); Y1, Y2 = rng.normal(size=(2, N, 4)); a = rk(u1, Y1); b = rk(u2, Y2); c = rk(u1+u2, Y1+Y2); m = abs(a[0]+b[0]-c[0]).max(); my = max(abs(a[1]).max(), abs(c[1]).max())
    ce = rk(np.ones(N), np.tile(Y1[0], (N, 1)))[0]; M = np.array([rk(np.ones(N), np.tile(v, (N, 1)))[0].ravel() for v in I4]); sv = np.linalg.svd(M, compute_uv=False)[-1]
    print(f'2. строка связи линейна по (u, Y): {m:.0e}; строка y равна нулю: {my:.0e}; при постоянных u, Y наименьшее число на Y {sv:.3f}', flush=True); ok &= m < 1e-10 and my < 1e-10 and sv > .01
    # 3. K_r = l_r N, N световой: e постоянный, y постоянное ищем
    e = I4; lh = np.array([1., 1, 0, 0]); mm = np.array([0, 0, 1., 0]); n3 = np.array([0, 0, 0, 1.]); NN = np.outer(lh, ETA@mm)-np.outer(mm, ETA@lh); el = .7*(ETA@lh)+.5*(ETA@n3); co = np.array([(NN*g).sum()/(g*g).sum() for g in GEN])
    def row(A, y, f3=el): ee = np.broadcast_to(e@A, (N, 4, 4)); w = np.tile(np.einsum('r,p->rp', f3@A, co), (N, 1, 1)); g = G5.grad(ee, np.zeros(N), np.tile(y, (N, 1)), w); return g[1][C0], g[2][C0], g[3][C0], g[4][C0]
    AS = []
    while len(AS) < 30:
        A = I4.astype(int)
        for _ in range(3): i, j = rng.choice(4, 2, replace=False); E = I4.astype(int); E[i, j] = rng.integers(-2, 3); A = A@E
        AS.append(A)
    y0 = [row(A, np.zeros(4)) for A in AS]; D = np.array([np.concatenate([(row(A, v)[3]-z[3]).ravel() for A, z in zip(AS, y0)]) for v in I4]).T; t = -np.concatenate([z[3].ravel() for z in y0]); y = np.linalg.lstsq(D, t, rcond=None)[0]; q = [row(A, y) for A in AS]
    m = [max(abs(v[i]).max() for v in q) for i in range(4)]; bad = max(abs(row(A, np.zeros(4), np.array([.7, .3, .4, .5]))[2]).max() for A in AS)
    print(f'3. световой поворот l_r N, y = {np.round(y, 3)}: строки e {m[0]:.0e}, Phi {m[1]:.0e}, y {m[2]:.0e}, связи {m[3]:.0e}; при другом l строка y {bad:.2f}'); ok &= m[2] < 1e-9
    print('все ожидания выполнены:', bool(ok))
