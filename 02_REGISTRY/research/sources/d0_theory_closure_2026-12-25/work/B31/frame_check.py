"""Независимая проверка C1/FRAME: местная рамка S(p) с негладким p. Счёт из ../B14/lat.py, программы C1 не используются."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B14')); from lat import *
A6 = np.linalg.inv(np.array([[GEN[p][a, b] for p in range(6)] for a, b in PAIRS]))
def cay(w): K = np.einsum('...p,pab->...ab', w, GEN); return np.linalg.solve(I4-K/2, I4+K/2)
def let(R): K = 2*np.linalg.solve(R+I4, R-I4); return np.stack([K[..., a, b] for a, b in PAIRS], -1)@A6.T
def boost(p): S = np.tile(I4, (len(p), 1, 1)); S[:, 0, 0] = S[:, 3, 3] = (1+p*p)/(1-p*p); S[:, 0, 3] = S[:, 3, 0] = 2*p/(1-p*p); return S
def turn(G, S, e, y, w): Si = np.linalg.inv(S); R = cay(w); return S@e, np.einsum('nab,nb->na', S, y), let(np.stack([S@R[:, r]@Si[G.nb[r, 1]] for r in range(4)], 1))
if __name__ == '__main__':
    rng = np.random.default_rng(1); G = Torus((4, 3, 2, 2)); N = G.N; e = I4+.2*rng.normal(size=(N, 4, 4)); f = .2*rng.normal(size=N); y = rng.normal(size=(N, 4)); w = .2*rng.normal(size=(N, 4, 6)); S = cay(.5*rng.normal(size=(N, 6))); e2, y2, w2 = turn(G, S, e, y, w)
    print('1. любая запись: счёт до и после поворота рамки', G.grad(e, f, y, w)[0], G.grad(e2, f, y2, w2)[0])
    f_ = lambda u: np.where(u > 0, 1, -1)*np.where(u == 0, 0., 0)+np.array([0. if q == 0 else np.sign(q)*np.interp(abs(q), 2.**-np.arange(40, -1, -1), 2.**(-5-np.ceil(2*np.arange(40, -1, -1)/5))) for q in u])
    E = np.array([[0, 0, 1., 0], [1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    print('2. плоский фон, p = f(u) + v/64, окно |u|, |v| < 1/8 в замкнутом торе (стык окна не считается)')
    for n in (32, 64, 128, 256):
        m = n//4; G = Torus((m, m, 1, 1)); X = (G.X[:, :2]-m//2)/n; p = f_(X[:, 0])+X[:, 1]/64; e2, y2, w2 = turn(G, boost(p), np.tile(E, (G.N, 1, 1)), np.zeros((G.N, 4)), np.zeros((G.N, 4, 6))); g = G.grad(e2, np.zeros(G.N), y2, w2); inn = (abs(G.X[:, :2]-m/2) < m/2-3).all(1); d0 = (e2[G.nb[0, 1]][:, :, 2]-e2[:, :, 2])*n
        print(f'   n = {n}: наибольшая строка внутри (e, Phi, y, K)', ' '.join(f'{abs(q[inn]).max():.0e}' for q in g[1:]), f'| max|K| {abs(w2[inn]).max():.4f} | средний квадрат разности e2: {(d0[inn]**2).sum(1).mean():.3e}', flush=True)
    print('3. тот же средний квадрат на малых шагах, по полосам u, без тора')
    for j in range(5, 31, 5): h = 2.**-j; q = np.arange(0, 11 if j > 13 else j); a = np.sinh(2*np.arctanh(f_(np.array([h])))[0]); tail = sum(2*2.**-k*((2.**(-5-np.ceil(2*(k-1)/5))-2.**(-5-np.ceil(2*k/5)))/2.**-k*2)**2 for k in range(4, j+1)); print(f'   h = 2^-{j}: полоса u = 0 даёт {2*h*(a/h)**2/.25:.2e}, все полосы вместе около {(2*h*(a/h)**2+tail)/.25:.2e}, h^(-1/5) = {h**-.2:.1f}')
