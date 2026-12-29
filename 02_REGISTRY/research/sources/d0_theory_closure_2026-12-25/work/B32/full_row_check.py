"""Независимая проверка C6/FULL_ROW, формулы (1), (2), (3), символов у y и нижней частоты. Программы C6 не вызываются: слева градиент из ../B14/lat.py, справа своя запись правой части (1)."""
import os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', d) for d in ('B14', 'B31')]; from lat import *
from margin_check import Full
A6 = np.linalg.inv(np.array([[GEN[p][a, b] for p in range(6)] for a, b in PAIRS])); lett = lambda K: np.stack([K[..., a, b] for a, b in PAIRS], -1)@A6.T
tr = lambda A: np.trace(A, axis1=-2, axis2=-1)[..., None, None]
def LA(A, U): return (A@U@ETA+U@ETA@T(A)-tr(A)*U@ETA)@ETA
def left(G, e, f, Y, w, A):
    """Строки e, K, y на пробе (Ae, L_A K, (A - tr A) y), сырые буквы."""
    K = np.einsum('nrp,pab->nrab', w, GEN); g = G.grad(e, f, Y, w); dK = np.stack([LA(A, K[:, r]) for r in range(4)], 1); return [(g[1]*(A@e)).sum(), (g[4]*lett(dK)).sum(), (g[3]*mv(A-tr(A)*I4, Y)).sum()]
def right(G, e, f, Y, w, A):
    """Правая часть (1) в сырых буквах: множитель su/32, D без h (y h = Y)."""
    N = G.N; K = np.einsum('nrp,pab->nrab', w, GEN); b = np.linalg.inv(e); det = np.linalg.det(e); tot = 0.
    for r, s, t, u in LOOPS:
        v = np.arange(N); x = v; P = np.tile(I4, (N, 1, 1)); dP = np.zeros((N, 4, 4)); D = np.zeros((N, 4)); eps = 1e-30
        for d, g in ((r, s), (t, u), (r, -s), (t, -u)):
            z = G.nb[d, g][v]; site = v if g > 0 else z; k = K[site, d]; dk = LA(A[site], k); c = g*(k+1j*eps*dk); R = np.linalg.solve(I4-c/2, I4+c/2); R, dR = R.real, R.imag/eps
            for vv, last in ((v, 0), (z, 1)):
                if last: dP = dP@R+P@dR; P = P@R
                D += .5*g*np.exp(f[vv]-f[x])[:, None]*mv(dP+P@A[vv]-A[x]@P, e[vv][:, :, d])
            v = z
        B = det[:, None, None]*(out(b[:, r], b[:, t])-out(b[:, t], b[:, r])); X = (dP-LA(A, P-I4))@ETA+out(D, Y); tot += s*u/32*(B*X).sum()
    return tot
if __name__ == '__main__':
    rng = np.random.default_rng(3); G = Torus((3, 3, 3, 2)); N = G.N; e = np.array([random_e(rng) for _ in range(N)]); f = .4*rng.normal(size=N); Y = rng.normal(size=(N, 4)); w = .5*rng.normal(size=(N, 4, 6)); A = rng.normal(size=(N, 4, 4)); l = left(G, e, f, Y, w, A); r = right(G, e, f, Y, w, A)
    print('(1) строки e, K, y по отдельности', *('%.6f' % q for q in l), '| сумма %.12f, правая часть %.12f, разность %.0e' % (sum(l), r, sum(l)-r))
    print('(2) негладкий репер: случайная прибавка h^0,2 в каждом узле, |omega|, |y| порядка 1, проба гладкая. Всё делится на h^2 и число узлов')
    for h in (1e-1, 1e-2, 1e-3, 1e-4):
        G = Torus((6, 6, 6, 1)); N = G.N; e = random_e(np.random.default_rng(1), .2)+.1*h**.2*rng.normal(size=(N, 4, 4)); f = .1*h**.2*rng.normal(size=N); w = h*rng.normal(size=(N, 4, 6)); Y = h*rng.normal(size=(N, 4)); A = I4+rng.normal(size=(1, 4, 4))+h*np.einsum('ni,iab->nab', np.sin(G.X), rng.normal(size=(4, 4, 4))); l = left(G, e, f, Y, w, A); print(f'   h = {h:.0e}: строки e, K, y', *('%.2e' % (q/h**2/N) for q in l), '| сумма %.2e' % (sum(l)/h**2/N))
    print('(3) дивергенция по рёбрам строки связи при K = y = 0 и любых e, Phi'); G = Torus((3, 4, 3, 2)); N = G.N; g = G.grad(np.array([random_e(rng) for _ in range(N)]), rng.normal(size=N), np.zeros((N, 4)), np.zeros((N, 4, 6)))[4]; print('   строка %.2f, дивергенция %.0e' % (abs(g).max(), abs(sum(g[:, r]-g[G.nb[r, -1], r] for r in range(4))).max()))
    print('(4) символ у y в строке e и нижняя полоса, фон E общий'); m = rng.normal(size=(3, 3)); H = -(m@m.T+np.eye(3)); q = .3*rng.normal(size=3); g_ = np.zeros((4, 4)); g_[:3, :3] = H; g_[:3, 3] = g_[3, :3] = q; g_[3, 3] = 1.; w_, V = np.linalg.eigh(g_); o = np.argsort(-w_); E = np.diag(np.sqrt(abs(w_[o])))@V[:, o].T; assert abs(E.T@ETA@E-g_).max() < 1e-12; F = Full(E)
    def yy(k): return F(k)[:, 17:21]@E
    k = np.array([.7, -1.9, 2.4, 0]); s, C = np.sin(k), np.cos(k/2)**2; M = yy(k)[:16].reshape(4, 4, 4); M = np.einsum('ai,ajz->ijz', E, M); Z = np.einsum('i,j,jz->ijz', s, C, I4)-np.einsum('ij,i,z->ijz', I4, C, s)
    for nm, Q in (('строка (i, j)', M), ('строка (j, i)', M.transpose(1, 0, 2))): c = (Z*Q).sum()/(Z*Z).sum(); print('   ', nm, 'постоянная', np.round(c, 6), 'расхождение %.0e' % abs(Q-c*Z).max())
    def low(k):
        d = np.exp(1j*k)-1; R = yy(k); a = np.linalg.norm(d); K = R[21:45].reshape(4, 6, 4); return np.linalg.svd(np.concatenate([np.einsum('r,rpz->pz', d.conj(), K), R[16:17]])/a, compute_uv=0)[-1]
    n = rng.normal(size=(2000, 3)); n /= np.linalg.norm(n, axis=1)[:, None]
    for t in (.3, .03, .003): print(f'   |k| = {t}: наименьшее сингулярное число нижней системы для y по 2000 направлениям {min(low(np.r_[t*v, 0]) for v in n):.3f}')
    gi = np.linalg.inv(g_); v = n[0]; aa, bb, cc = gi[3, 3], v@gi[:3, 3], v@gi[:3, :3]@v; x = (-bb+np.sqrt(bb*bb-aa*cc))/aa; print('   то же, если ось времени активна, на световом направлении: %.0e при |k| = 0,003' % low(.003*np.r_[v, x]/np.linalg.norm(np.r_[v, x])))
