#!/usr/bin/env python3
"""Малые колебания плоской записи по точным петлям (Ск21-23, 35): есть ли у конечной сетки колебание с массой.
Нужен numpy. Запуск: python3 -B check.py"""
import itertools
import numpy as np
np.seterr(all='ignore')
ETA = np.diag([1., -1, -1, -1]); PAIRS = list(itertools.combinations(range(4), 2)); GEN = []
for a, b in PAIRS:
    m = np.zeros((4, 4)); m[a, b] = ETA[b, b]; m[b, a] = -ETA[a, a]; GEN.append(m)
class Jet:
    """Матрица с первыми и вторыми производными по переменным одной петли."""
    def __init__(s, v, g, h): s.v, s.g, s.h = v, g, h
    def __add__(s, o): return Jet(s.v+o.v, s.g+o.g, s.h+o.h)
    def __sub__(s, o): return Jet(s.v-o.v, s.g-o.g, s.h-o.h)
    def __rmul__(s, c): return Jet(c*s.v, c*s.g, c*s.h)
    def __matmul__(s, o):
        c = np.einsum('abi,bcj->acij', s.g, o.g, optimize=True)
        return Jet(s.v@o.v, np.einsum('abi,bc->aci', s.g, o.v)+np.einsum('ab,bci->aci', s.v, o.g),
                   np.einsum('abij,bc->acij', s.h, o.v)+np.einsum('ab,bcij->acij', s.v, o.h)+c+c.transpose(0, 1, 3, 2))
    def T(s): return Jet(s.v.T, s.g.transpose(1, 0, 2), s.h.transpose(1, 0, 2, 3))
def const(M, n): return Jet(M, np.zeros(M.shape+(n,)), np.zeros(M.shape+(n, n)))
def inv(A):
    n = A.g.shape[-1]; V = np.linalg.inv(A.v); X = const(V, n); I2 = const(2*np.eye(len(V)), n)
    for _ in range(2): X = X@(I2-A@X)
    return X
def det1(A):                                   # det около единицы: 1 + tr d + (tr^2 d - tr d^2)/2
    n = A.g.shape[-1]; t = np.einsum('aai->i', A.g); q = np.einsum('abi,baj->ij', A.g, A.g)
    return Jet(np.ones((1, 1)), t[None, None], (np.einsum('aaij->ij', A.h)+np.outer(t, t)-q)[None, None])
def add(*v): return tuple(map(sum, zip(*v)))
def unit(r, s=1): return tuple(s*(i == r) for i in range(4))
# переменные: e_ar -> 4a+r, Phi -> 16, y_a -> 17+a, omega_r^p -> 21+6r+p; h = 1
def loop(r, s, t, u):
    i, j = unit(r, s), unit(t, u); nodes = [(0,)*4, i, j, add(i, j)]; idx = {}
    def var(place, k): return idx.setdefault((place, k), len(idx))
    for p in nodes:
        for k in range(17): var(p, k)
    for a in range(4): var(nodes[0], 17+a)
    path = lambda x, d, g: x if g > 0 else add(x, unit(d, -1))
    for x, d, g in ((nodes[0], r, s), (i, t, u), (nodes[0], t, u), (j, r, s)):
        for p in range(6): var(path(x, d, g), 21+6*d+p)
    n = len(idx)
    def frame(p):
        G = np.zeros((4, 4, n))
        for a in range(4):
            for c in range(4): G[a, c, idx[p, 4*a+c]] = 1
        return Jet(np.eye(4), G, np.zeros((4, 4, n, n)))
    def scale(p, q):                           # exp(Phi_q - Phi_p)
        g = np.zeros(n); g[idx[q, 16]] += 1; g[idx[p, 16]] -= 1; return Jet(np.ones((1, 1)), g[None, None], np.outer(g, g)[None, None])
    def times(c, A):
        return Jet(c.v[0, 0]*A.v, c.v[0, 0]*A.g+A.v[..., None]*c.g[0, 0], c.v[0, 0]*A.h+A.v[..., None, None]*c.h[0, 0]+np.einsum('abi,j->abij', A.g, c.g[0, 0])+np.einsum('abi,j->abji', A.g, c.g[0, 0]))
    def turn(x, d, g):
        K = np.zeros((4, 4, n)); lo = path(x, d, g)
        for p in range(6): K[:, :, idx[lo, 21+6*d+p]] = g*GEN[p]
        KK = np.einsum('abi,bcj->acij', K, K); return Jet(np.eye(4), K, (KK+KK.transpose(0, 1, 3, 2))/2)     # Кэли: 1 + K + K^2/2
    def col(A, c): return Jet(A.v[:, [c]], A.g[:, [c]], A.h[:, [c]])
    def deliver(d1, g1, d2, g2):
        m = add(nodes[0], unit(d1, g1)); z = nodes[3]; R1 = turn(nodes[0], d1, g1); R2 = R1@turn(m, d2, g2); o = nodes[0]
        th = lambda p, c: times(scale(o, p), col(frame(p), c))
        return R2, .5*g1*(th(o, d1)+R1@th(m, d1))+.5*g2*(R1@th(m, d2)+R2@th(z, d2))
    R1, D1 = deliver(r, s, t, u); R2, D2 = deliver(t, u, r, s); Q = R1@inv(R2); tau = D1-Q@D2; e = frame(nodes[0]); b = inv(e)
    Y = np.zeros((1, 4, n))
    for a in range(4): Y[0, a, idx[nodes[0], 17+a]] = 1
    y = Jet(np.zeros((1, 4)), Y, np.zeros((1, 4, n, n)))
    M = b@((Q-const(np.eye(4), n))@const(ETA, n)+tau@y)@b.T(); D = det1(e)
    f = lambda A: Jet(A.v[[r]][:, [t]]-A.v[[t]][:, [r]], A.g[[r]][:, [t]]-A.g[[t]][:, [r]], A.h[[r]][:, [t]]-A.h[[t]][:, [r]])
    L = times(D, f(M)); keys = sorted(idx, key=idx.get); return keys, s*u/32*L.h[0, 0], s*u/32*L.g[0, 0]
class Symbol:
    def __init__(s):
        s.items = []; g0 = np.zeros(45)
        for r, t in itertools.permutations(range(4), 2):
            for a, b in itertools.product((1, -1), repeat=2):
                keys, H, g = loop(r, a, t, b); P = np.array([k[0] for k in keys], float); V = np.array([k[1] for k in keys])
                for c in range(4): P[(V >= 21+6*c) & (V < 27+6*c), c] += .5
                np.add.at(g0, V, g); s.items.append((P, V, H))
        s.first = abs(g0).max()
    def __call__(s, k):
        A = np.zeros((45, 45), complex)
        for P, V, H in s.items:
            ph = np.exp(1j*(P@np.asarray(k, complex))); pc = np.exp(-1j*(P@np.asarray(k, complex))); np.add.at(A, (V[:, None], V[None]), pc[:, None]*H*ph[None])
        return A
PF = 14
FREE = [i for i in range(45) if i not in (0, 4, 8, 12, 1, 2, 3, 6, 7, 11)]        # без e_a0, e_0i, e_12, e_13, e_23: рамка и координаты закреплены
ANTI = list(range(16, 45))                                                    # разность двух мерок: репер не участвует
if __name__ == '__main__':
    A = Symbol(); rng = np.random.default_rng(3); k = rng.uniform(-1, 1, 4); H = A(k)
    print('1) плоская запись: наибольшая первая вариация', f'{A.first:.1e}, отличие второй от эрмитовой {abs(H-H.conj().T).max():.1e}')
    full, anti = [], []
    for _ in range(200):                                                       # комплексные частоты, |Im| до 2
        q = rng.uniform(-3, 3)+1j*rng.uniform(-2, 2); M = A((q, 0, 0, 0)); s, c = np.sin(q/2), np.cos(q/2)
        full.append(np.linalg.det(M[np.ix_(FREE, FREE)])/(s**PF*c**(40-PF))); anti.append(np.linalg.det(M[np.ix_(ANTI, ANTI)])/(s**2*c**14))
    for name, v in (('разность мерок: det / (sin^2 cos^14)(k0/2)', anti), (f'репер и сумма мерок: det / (sin^{PF} cos^{40-PF})(k0/2)', full)):
        v = np.array(v); print(f'2) {name} = {np.median(v.real):.6e}, разброс {abs(v/np.median(v.real)-1).max():.1e}')
    worst = 0
    for _ in range(50):
        q = rng.uniform(-2.5, 2.5); worst = max(worst, abs((np.linalg.svd(A((q, 0, 0, 0)), compute_uv=False) < 1e-9).sum()-10))
    print('   направлений рамки и координат 10 на всех частотах, отклонений', worst)
