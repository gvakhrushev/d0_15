import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import least_squares
from lat import *
np.seterr(all='ignore')
def setup(G, e0, free, frame=True):
    N = G.N; n = 28*N
    def unpack(v):
        e = e0+v[n:].reshape(4, 4) if free else e0
        return np.broadcast_to(e, (N, 4, 4)).astype(v.dtype), np.zeros(N, v.dtype), v[24*N:n].reshape(N, 4), v[:24*N].reshape(N, 4, 6)
    def F(v):
        L, ge, gf, gy, gK = G.grad(*unpack(v)); r = [gK.ravel(), gy.ravel()]
        return np.concatenate(r+([ge.ravel(), gf.ravel()] if frame else []))
    M = n+16*free; GG = Torus(G.shape, M)
    def J(v):
        V = v[None]+1j*1e-25*np.eye(M); e = e0+V[:, n:].reshape(M, 4, 4) if free else np.broadcast_to(e0+0j, (M, 4, 4))
        L, ge, gf, gy, gK = GG.grad(np.repeat(e, N, 0), np.zeros(M*N, complex), V[:, 24*N:n].reshape(M*N, 4), V[:, :24*N].reshape(M*N, 4, 6))
        r = [gK.reshape(M, -1), gy.reshape(M, -1)]+([ge.reshape(M, -1), gf.reshape(M, -1)] if frame else [])
        return np.concatenate(r, 1).T.imag/1e-25
    return F, J, unpack
def run(a):
    shape, seed, mode, amp = a; rng = np.random.default_rng(seed); G = Torus(shape); e0 = random_e(rng, .25)
    F, J, up = setup(G, e0, mode == 'free', mode != 'inner'); x = amp*rng.normal(size=28*G.N+(16 if mode == 'free' else 0))
    if mode == 'free': x[-16:] = 0
    try: bd = (np.r_[np.full(28*G.N, -np.inf), np.full(16, -.45)], np.r_[np.full(28*G.N, np.inf), np.full(16, .45)]) if mode == 'free' else (-np.inf, np.inf); s = least_squares(F, x, J, bounds=bd, method='trf', max_nfev=300, xtol=1e-15, ftol=1e-15, gtol=1e-15)
    except Exception: return None
    e, f, y, w = up(s.x); g = G.grad(e, f, y, w); return seed, np.sqrt(2*s.cost), abs(w).max(), abs(y).max(), max(abs(g[1]).max(), abs(g[2]).max()), np.linalg.cond(e[0]), g[0]
if __name__ == '__main__':
    shape = tuple(map(int, sys.argv[1].split(','))); mode = sys.argv[2]; n = int(sys.argv[3])
    with ProcessPoolExecutor(8) as p: R = [r for r in p.map(run, [(shape, i, mode, (.3, 1., 3.)[i % 3]) for i in range(n)]) if r]
    ok = [r for r in R if r[1] < 1e-9 and r[2] < 1e3 and r[5] < 30]; nz = [r for r in ok if max(r[2], r[3]) > 1e-3]
    print(shape, mode, 'запусков', len(R), 'сошлось', len(ok), 'ненулевых', len(nz))
    for r in sorted(nz, key=lambda r: r[4])[:12]: print('   зерно %d невязка %.0e max K %.3f max Y %.3f строки репера и мерки %.1e cond e %.1f счёт %.2e' % r)
