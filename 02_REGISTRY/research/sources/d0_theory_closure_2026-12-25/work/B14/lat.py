"""Точный счёт (Ск21-23) на торе и его градиент по всем буквам, шаг сетки 1 (сырые буквы K = h*omega, Y = h*y)."""
import itertools
import numpy as np
ETA = np.diag([1., -1, -1, -1]); I4 = np.eye(4); PAIRS = list(itertools.combinations(range(4), 2)); GEN = []
for a, b in PAIRS: m = np.zeros((4, 4)); m[a, b] = ETA[b, b]; m[b, a] = -ETA[a, a]; GEN.append(m)
GEN = np.array(GEN); LOOPS = [(r, s, t, u) for r in range(4) for t in range(4) if r != t for s in (1, -1) for u in (1, -1)]
T = lambda m: np.swapaxes(m, -1, -2)
mv = lambda m, v: np.einsum('...ab,...b->...a', m, v)
out = lambda a, b: a[..., :, None]*b[..., None, :]
class Torus:
    def __init__(s, shape, copies=1):
        s.shape = shape; X = np.array(list(itertools.product(*map(range, shape)))); s.X = X; s.N = len(X); mul = np.array([int(np.prod(shape[i+1:])) for i in range(4)])
        s.nb = {(r, g): ((X+g*np.eye(4, dtype=int)[r]) % shape)@mul for r in range(4) for g in (1, -1)}
        if copies > 1: s.nb = {k: (v[None]+s.N*np.arange(copies)[:, None]).ravel() for k, v in s.nb.items()}; s.N *= copies
    def grad(s, e, f, y, w):
        """e (N,4,4), f (N), y (N,4), w (N,4,6). Возвращает счёт и производные."""
        N = s.N; ty = np.result_type(e, f, y, w); K = np.einsum('nrp,pab->nrab', w, GEN); b = np.linalg.inv(e); d = np.linalg.det(e)
        ge, gf, gy, gK = np.zeros((N, 4, 4), ty), np.zeros(N, ty), np.zeros((N, 4), ty), np.zeros((N, 4, 4, 4), ty); L = 0; ed = {}
        for r in range(4):
            for g in (1, -1):
                z = s.nb[r, g]; site = np.arange(N) if g > 0 else z; k = K[site, r]; inv = np.linalg.inv(I4-g*k/2); R = inv@(I4+g*k/2); B = np.exp(f[z]-f)[:, None, None]*R
                ed[r, g] = [z, site, inv, R, B, g*(e[:, :, r]+mv(B, e[z][:, :, r]))/2, np.zeros((N, 4, 4), ty), np.zeros((N, 4), ty)]
        for r, g, t, u in LOOPS:
            E1, E2, E3, E4 = ed[r, g], ed[t, u], ed[t, u], ed[r, g]; a, c_ = E1[0], E3[0]
            B1, v1, B2, v2, B3, v3, B4, v4 = E1[4], E1[5], E2[4][a], E2[5][a], E3[4], E3[5], E4[4][c_], E4[5][c_]
            P, p, Q, q = B1@B2, v1+mv(B1, v2), B3@B4, v3+mv(B3, v4); Qi = np.linalg.inv(Q); A = P@Qi; wv = p-mv(A, q); c = g*u/32
            J = np.zeros((4, 4)); J[r, t] = 1; J[t, r] = -1; Om = T(b)@J@b; X = A@ETA+out(wv, y); cd = (c*d)[:, None, None]; W = cd*Om
            l = np.einsum('nab,nab->n', W, X); L = L+l.sum()
            np.add.at(ge, np.arange(N), l[:, None, None]*T(b)-(W@T(X)@T(b)+T(W)@X@T(b))); gy += mv(T(W), wv)
            pb = mv(W, y); Ab = W@ETA-out(pb, q); qb = -mv(T(A), pb); Pb = Ab@T(Qi); Qb = -T(A)@Ab@T(Qi)
            E1[6] += Pb@T(B2)+out(pb, v2); E1[7] += pb; np.add.at(E2[6], a, T(B1)@Pb); np.add.at(E2[7], a, mv(T(B1), pb))
            E3[6] += Qb@T(B4)+out(qb, v4); E3[7] += qb; np.add.at(E4[6], c_, T(B3)@Qb); np.add.at(E4[7], c_, mv(T(B3), qb))
        for (r, g), (z, site, inv, R, B, v, Bb, vb) in ed.items():
            Bb = Bb+g/2*out(vb, e[z][:, :, r]); ge[:, :, r] += g/2*vb; np.add.at(ge, (z, slice(None), r), g/2*mv(T(B), vb))
            fb = np.einsum('nab,nab->n', Bb, B); np.add.at(gf, z, fb); gf -= fb
            np.add.at(gK, (site, r), g/2*T(inv)@(np.exp(f[z]-f)[:, None, None]*Bb)@T(R+I4))
        return L, ge, gf, gy, np.einsum('nrab,pab->nrp', gK, GEN)
def random_e(rng, s=.3): return I4+s*rng.normal(size=(4, 4))
if __name__ == '__main__':
    rng = np.random.default_rng(1); G = Torus((2, 1, 3, 2)); N = G.N; z = [np.array([random_e(rng) for _ in range(N)]), .3*rng.normal(size=N), rng.normal(size=(N, 4)), .5*rng.normal(size=(N, 4, 6))]
    g = G.grad(*z); mx = 0
    for i in range(4):
        dz = rng.normal(size=z[i].shape); zz = [a+0j for a in z]; zz[i] = zz[i]+1j*1e-30*dz; num = G.grad(*zz)[0].imag/1e-30; mx = max(mx, abs(num-(g[i+1]*dz).sum())/abs(num))
    print('градиент против комплексного шага', mx)
    import os; ns = {'__name__': 'loops'}; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B4-03', 'check.py'), encoding='utf-8').read(), ns)
    ix = lambda X: int(np.ravel_multi_index(tuple(np.round(X).astype(int) % G.shape), G.shape)); K = np.einsum('nrp,pab->nrab', z[3], GEN)
    def om(X, r): x = np.array(X, float); x[r] -= .5; return K[ix(x), r]
    rec = ns['Rec'](1., lambda X: z[0][ix(X)], lambda X: z[1][ix(X)], lambda X: z[2][ix(X)], om); print('счёт против B4-03/check.py', abs(rec.L([tuple(int(v) for v in x) for x in G.X])-g[0]))
