"""Независимая проверка C2/AXIS: усиление обхода в цепи уровней около частоты (2 pi/3, 0, 0[, 0]).
Строки берутся комплексным шагом из ../B14/lat.py. Основная ветвь любая, боковые волны имеют точно нулевые строки. Это оценка усиления снизу."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v, '1')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
import scipy.linalg
np.seterr(all="ignore"); TOL = 1e-10
class Full:
    """45 строк (e, Phi, y, K) по 45 буквам (e, Phi, y, K) при постоянном репере."""
    def __init__(s, e):
        G = Torus((5,)*4); N = G.N; X = (G.X+2) % 5-2; M = np.zeros((N, 45, 45)); s.e = e
        for c in range(45):
            z = [np.broadcast_to(e+0j, (N, 4, 4)).copy(), np.zeros(N, complex), np.zeros((N, 4), complex), np.zeros((N, 24), complex)]; d = 1e-30j
            if c < 16: z[0][0].reshape(-1)[c] += d
            elif c == 16: z[1][0] = d
            elif c < 21: z[2][0, c-17] = d
            else: z[3][0, c-21] = d
            g = G.grad(z[0], z[1], z[2], z[3].reshape(N, 4, 6)); M[:, :, c] = np.concatenate([g[1].reshape(N, 16), g[2][:, None], g[3], g[4].reshape(N, 24)], 1).imag/1e-30
        keep = abs(M).max((1, 2)) > 1e-14; s.X, s.M = X[keep], M[keep]
    def __call__(s, k): return np.einsum('n,nij->ij', np.exp(-1j*np.asarray(k)@s.X.T), s.M)
def down(q): return np.concatenate([np.ones(17), 2*np.ones(4), np.repeat(1+np.exp(1j*q), 6)])   # старая волна из новой: e, Phi, Y = hy, K
def svd(A, full=True):
    try: return np.linalg.svd(A, full_matrices=full)
    except np.linalg.LinAlgError: return scipy.linalg.svd(A, full_matrices=full, lapack_driver='gesvd')
def ker(A, tol=1e-10): u, s, V = svd(A); return V[int((s > tol*s[0]).sum()):].conj().T
def circuit(k):
    O = []
    for r, t in itertools.combinations(range(4), 2): B = np.zeros((6, 45), complex); B[:, 21+6*r:27+6*r] = (1-np.exp(1j*k[t]))*np.eye(6); B[:, 21+6*t:27+6*t] = -(1-np.exp(1j*k[r]))*np.eye(6); O.append(B)
    return np.concatenate(O)
def gain(F, k, L, act, wave=False):
    ks = [np.array(k, float)]; sh = [np.pi*np.array([n[act.index(a)] if a in act else 0 for a in range(4)]) for n in itertools.product((0, 1), repeat=len(act))]
    for _ in range(L): q = ks[-1]/2; q[0] += np.pi*(abs(abs((q[0]+np.pi) % (2*np.pi)-np.pi)-2*np.pi/3) > .3); ks.append((q+np.pi) % (2*np.pi)-np.pi)   # ветвь 2pi/3 -> -2pi/3 -> ...
    R = np.zeros((45*(L+1),)*2, complex); C = []
    for n in range(L+1): R[45*n:45*n+45, 45*n:45*n+45] = F(ks[n])
    for n in range(L):
        W = np.concatenate([down(q)[:, None]*ker(F(q)) for q in (ks[n]/2+d for d in sh) if abs(np.exp(1j*q)-np.exp(1j*ks[n+1])).max() > 1e-9], 1); u, s, _ = svd(W); P = u[:, int((s > TOL*s[0]).sum()):].conj().T; B = np.zeros((len(P), 45*(L+1)), complex); B[:, 45*n:45*n+45] = P; B[:, 45*n+45:45*n+90] = -P*down(ks[n+1]); C.append(B)
    Q = ker(np.concatenate(C)) if C and sum(len(b) for b in C) else np.eye(45*(L+1)); u, s, V = svd(R@Q, False); O = circuit(ks[0])@Q[:45]; good = s > 1e-13*s[0]
    if wave: Y = O@(V[good].conj().T/s[good]); a, b, c = np.linalg.svd(Y); x = V[good].conj().T@(c[0].conj()/s[good]); x = Q@x; return x, ks
    return np.linalg.norm(O@(V[good].conj().T/s[good]), 2), np.linalg.norm(O@V[~good].conj().T) if (~good).any() else 0., [sum(1 for _ in C) and len(b) for b in C]
def reper(seed): E = np.eye(4); E[:3, :3] += .15*np.random.default_rng(seed).normal(size=(3, 3)); return E
if __name__ == '__main__':
    for seed in (8, 5):
        E = reper(seed); g = E.T@ETA@E; F = Full(E); L_ = g@np.array([0, g[0, 2], -g[0, 1], 0]); print(f'репер {seed}: L = {np.round(L_, 6)}, L1 L2 (L1^2-L2^2) = {L_[1]*L_[2]*(L_[1]**2-L_[2]**2):.2e}')
        for nm, d in (('направление из g', L_[1:3]), ('случайное направление', np.linalg.norm(L_[1:3])*np.array([.6, .8]))):
            for lev in (0, 1, 2): print(f'   {nm}, уровней {lev+1}:', '; '.join('отклонение %.0e усиление %.1e (на ядре %.0e)' % ((dl,)+gain(F, (2*np.pi/3, dl*d[0], dl*d[1], 0.), lev, [0, 1, 2])[:2]) for dl in (1e-1, 1e-2, 1e-3)), flush=True)
