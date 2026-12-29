"""К B37. Чистые узоры имён: один уровень и два соседних уровня с хранением.
w: чистая волна e, Phi (строки первого порядка нулевые при K = y = 0). b(w): её незамкнутость, строки y и связи второго порядка. z = -M^+ b: вызванные ею поправки.
Один уровень: узор проходит третий порядок, если S'(w) = 0. Два уровня: то же на обоих, и старые буквы второго порядка совпадают."""
import os, sys
H = os.environ.get('B37_ROOT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path[:0] = [os.path.join(H, d) for d in ('B14', 'B31', 'B34')]
from source_check import *
import scipy.sparse as sp
from scipy.optimize import least_squares
def local_q(E, act):
    """Квадратичные строки y, связи: тройки (строка, место1, буква1, место2, буква2, число) в узле 0, поляризацией."""
    n = 7; sh = (n,)*act+(1,)*(4-act); G = Torus(sh); X = (G.X+n//2) % n-n//2*(np.array(sh) > 1); X = np.where(np.array(sh) > 1, (G.X+n//2) % n-n//2, 0)
    near = [i for i in range(G.N) if abs(X[i]).max() <= 2 and abs(X[i]).sum() <= 4]; L = [(i, p) for i in near for p in range(17)]; t = 1e-3; N = G.N
    def ev(V):   # V: список пар букв
        m = len(V); T_ = Torus(sh, m); z = np.zeros((m, N, 17))
        for q, c in enumerate(V):
            for i, p in c: z[q, i, p] += 1
        z = z.reshape(-1, 17); o = 0
        for s in (1, -1): r = T_.grad(E+s*t*z[:, :16].reshape(-1, 4, 4), s*t*z[:, 16], np.zeros((m*N, 4)), np.zeros((m*N, 4, 6))); o = o+np.concatenate([r[3], r[4].reshape(-1, 24)], 1)
        return (o/2/t**2).reshape(m, N, 28)
    o0 = int(np.where(~X.any(1))[0][0]); d = np.array([ev([[x]])[0] for x in [(o0, p) for p in range(17)]]); mul = {tuple(x): i for i, x in enumerate(X)}; wr = lambda v: tuple(np.where(np.array(sh) > 1, (np.array(v)+n//2) % n-n//2, 0))
    out_ = []; pairs = [((o0, p), x) for p in range(17) for x in L]; val = np.concatenate([ev(pairs[i:i+200]) for i in range(0, len(pairs), 200)])
    for ((_, p), (i, q)), v in zip(pairs, val):
        sh_ = np.array([d[q][mul[wr(X[k]-X[i])]] for k in range(N)]); b = (v-d[p]-sh_)/2
        for k, r in zip(*np.where(abs(b) > 1e-7)): out_.append((r, wr(-X[k]), p, wr(X[i]-X[k]), q, b[k, r]))
    return out_
class Lev:
    def __init__(s, E, n, act, Q):
        R = s.R = Per(E, n, act); N = s.N = R.G.N; X = R.G.X; sh = np.array(R.sh); mul = {tuple(x): i for i, x in enumerate(X)}; F = np.exp(1j*(X@np.array(R.ks).T)); ix = np.array([[mul[tuple((x-y) % sh)] for y in X] for x in X])
        dense = lambda A: (np.einsum('kab,dk->dab', A, F, optimize=True).real/N)[ix].transpose(0, 2, 1, 3).reshape(N*45, N*45)
        s.M = dense(R.M); s.inv = dense(R.inv); s.ker = np.linalg.matrix_rank(s.M, 1e-9)
        W = []; Kz = []
        for i in range(N):
            for V, L_ in ((np.vstack([R.P[i], np.zeros((28, R.P[i].shape[1]))]) if R.P[i] is not None else np.zeros((45, 0)), W), (ns(R.M[i]), Kz)):
                for v in V.T:
                    c = F[:, i][:, None]*v; L_ += [c.real.ravel(), c.imag.ravel()]
        orth = lambda A: (lambda u, sv, _: u[:, sv > 1e-9*sv[0]])(*np.linalg.svd(np.array(A).T, full_matrices=False)); s.W = orth(W); s.K = orth(Kz)
        r, a, p, b, q, v = [], [], [], [], [], []
        site = {}
        for (ro, x, p_, y, q_, c) in Q:
            for S_ in (x, y):
                if S_ not in site: site[S_] = np.array([mul[tuple((z+np.array(S_)) % sh)] for z in X])
            r.append(np.arange(N)*45+17+ro); a.append(site[x]*45+p_); b.append(site[y]*45+q_); v.append(np.full(N, c))
        s.r, s.a, s.b, s.v = map(np.concatenate, (r, a, b, v))
    def A(s, w): return sp.csr_matrix((s.v*w[s.a], (s.r, s.b)), shape=(s.N*45,)*2)
    def HQ(s, z): m = sp.csr_matrix((s.v*z[s.r], (s.a, s.b)), shape=(s.N*45,)*2); return (m+m.T)/2
class Pair:
    def __init__(s, E, n, act, two=True):
        Q = local_q(E, act); s.f = Lev(E, 2*n if two else n, act, Q); s.two = two; f = s.f
        if not two: s.B = f.W; return
        c = s.c = Lev(E, n, act, Q); X = f.R.G.X; sh = np.array(f.R.sh); mul = {tuple(x): i for i, x in enumerate(X)}; D = np.zeros((c.N*45, f.N*45))
        for i, x in enumerate(c.R.G.X):
            y = 2*x % sh; j = mul[tuple(y)]
            for p in range(17): D[i*45+p, j*45+p] = 1
            for p in range(17, 21): D[i*45+p, j*45+p] = 2
            for r in range(4):
                e = np.zeros(4, int); e[r] = 1; j2 = mul[tuple((y+e) % sh)]
                for p in range(6): D[i*45+21+6*r+p, j*45+21+6*r+p] += 1; D[i*45+21+6*r+p, j2*45+21+6*r+p] += 1
        s.D = D; MD = c.M@D; u, sv, V = np.linalg.svd(MD@f.W); s.B = f.W@V[(sv > 1e-9*sv[0]).sum():].T; C = MD@f.K; u, sv, _ = np.linalg.svd(C, full_matrices=False); s.free = int((sv > 1e-9*sv[0]).sum()); u = u[:, :s.free]; P = np.eye(c.N*45)-u@u.T; s.DB = D@s.B; s.P = P; s.G = P@MD@f.inv
    def parts(s, w, jac=True):
        o = []; J = []; b_ = []; L = [(s.f, np.eye(1), w, s.B)]+([(s.c, None, s.D@w, s.D@s.B)] if s.two else []); keep = []
        for l, _, v, B in L:
            A = l.A(v); b = A@v; z = -l.inv@b; g = l.W.T@(2*(A.T@z)); o.append(g); b_.append(b); db = 2*(A@B); keep.append(db)
            if jac: J.append(l.W.T@(2*(l.HQ(z)@B)*1.+2*(A.T@(-l.inv@db))))
        if s.two: o.append(s.P@b_[1]-s.G@b_[0]); J.append(s.P@keep[1]-s.G@keep[0]) if jac else None
        return o, J, b_
def solve(P, rng, it=400, lev=-1):
    """Незамкнутость на уровне lev (0 мелкий, -1 последний) закреплена равной своему значению у случайного узла, размах свободен. Возвращает узор с |w| = 1."""
    a = rng.normal(size=P.B.shape[1]); a /= np.linalg.norm(a); o, _, b = P.parts(P.B@a, False); sc = [1/max(np.linalg.norm(x), 1e-12) if np.linalg.norm(x) > 1e-10 else 0. for x in o]; b0 = b[lev]@b[lev]; l = P.c if P.two and lev else P.f; D = P.D if l is not P.f else None
    def f(a): o, _, b = P.parts(P.B@a, False); return np.concatenate([k*x for k, x in zip(sc, o)]+[[b[lev]@b[lev]/b0-1]])
    def J(a):
        w = P.B@a; o, j, b = P.parts(w); v, B = (w, P.B) if D is None else (D@w, P.DB); return np.concatenate([k*x for k, x in zip(sc, j)]+[(4*b[lev]@(l.A(v)@B)/b0)[None]])
    r = least_squares(f, a, J, method='trf', xtol=1e-15, ftol=1e-15, gtol=1e-15, max_nfev=it); a = r.x; m = np.linalg.norm(a); return a/m, np.linalg.norm(r.fun), m
