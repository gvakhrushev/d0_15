#!/usr/bin/env python3
"""Вопрос по двум буквам: счёт, масса и знак энергии. Нужны numpy и scipy. Запуск: python3 -B check.py"""
import itertools, os, random, sys
import numpy as np
import scipy.linalg as sl
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B4-06b'))
from check import Symbol, ETA, PAIRS
np.seterr(all='ignore'); A = Symbol(); e = ETA.diagonal()
def letters():
    bad = 0
    for a, b, c, d in itertools.product(range(5), repeat=4):
        s = sum(((a > t)-(b > t))*((c > u)-(d > u)) for t in range(4) for u in range(4)); bad += s != (a-b)*(c-d)
    print('1) сумма по двум порогам равна произведению двух разностей: случаев 625, нарушений', bad)
def topological():
    """Счёт без репера: сумма eps^{rstu} tr(F_rs F_tu) на торе. Производная по связи в точке мала вместе с шагом, а у F^2 с постоянными весами нет."""
    rng = np.random.default_rng(1); G = np.zeros((6, 4, 4))
    for p, (a, b) in enumerate(PAIRS): G[p][a, b] = e[b]; G[p][b, a] = -e[a]
    C = np.array([[np.trace(x@y) for y in G] for x in G]); st = np.einsum('pab,qbc->pqac', G, G)-np.einsum('qab,pbc->pqac', G, G)
    st = np.einsum('pqab,rba->pqr', st, G)@np.linalg.inv(C)
    # уравнение: D_s(c^{rs,tu} F_tu) = 0; для eps это тождество Бьянки. Проверка на случайных производных связи в точке.
    w = rng.normal(size=(4, 6)); d = rng.normal(size=(4, 4, 6)); dd = rng.normal(size=(4, 4, 4, 6)); dd = dd+dd.transpose(1, 0, 2, 3)
    br = lambda x, y: np.einsum('...p,...q,pqr->...r', x, y, st)
    F = d-d.transpose(1, 0, 2)+br(w[:, None], w[None])
    dF = np.array([dd[s]-dd[s].transpose(1, 0, 2)+br(d[s][:, None], w[None])+br(w[:, None], d[s][None]) for s in range(4)]); DF = dF+np.array([br(np.broadcast_to(w[s], F.shape), F) for s in range(4)])
    eps = np.zeros((4,)*4)
    for q in itertools.permutations(range(4)): eps[q] = round(np.linalg.det(np.eye(4)[list(q)]))
    print('2) уравнение связи: с весом eps %.1e, с весом g g %.1e' % (abs(np.einsum('rstu,stup->rp', eps, DF)).max(), abs(np.einsum('s,srsp->rp', e, DF)).max()))
def F2(k):
    M = np.zeros((45, 45), complex)
    for r, t in PAIRS:
        for p, (a, b) in enumerate(PAIRS):
            v = np.zeros(45, complex); v[21+6*t+p] = 1j*k[r]; v[21+6*r+p] = -1j*k[t]; M += 2*np.outer(v.conj(), v)*e[r]*e[t]*e[a]*e[b]
    return M
d = 1e-3; A0 = A((0, 0, 0, 0)); A1 = [(A(d*v)-A(-d*v))/(2*d) for v in np.eye(4)]; A0[abs(A0) < 1e-9] = 0
for a in A1: a[abs(a) < 1e-7] = 0
def D(k, beta): return A0+sum(x*a for x, a in zip(k, A1))+beta*F2(k)
def nullity(M): s = np.linalg.svd(M, compute_uv=False); return int((s < 1e-6*s[0]).sum())
def spectrum(beta, keep, shared):
    """Полюса k0^2 в покое, их число и знак вычета относительно гравитона. shared: в секторе есть репер."""
    a0, a1 = A0[np.ix_(keep, keep)], A1[0][np.ix_(keep, keep)]; a2 = beta*F2((1, 0, 0, 0))[np.ix_(keep, keep)]; n = len(keep)
    U = sl.null_space(np.vstack([a0, a1, a2]), rcond=1e-7); Q = sl.null_space(U.conj().T) if U.size else np.eye(n)
    a0, a1, a2 = (Q.conj().T@x@Q for x in (a0, a1, a2)); m = len(a0); rng = np.random.default_rng(0)
    f = lambda z: a0+z*a1+z*z*a2; gen = nullity(f(.7391)); P = np.linalg.qr(rng.normal(size=(m, m)))[0][:, :m-gen]; b = [P.T@x@P for x in (a0, a1, a2)]; r = m-gen
    w = sl.eigvals(np.block([[np.zeros((r, r)), np.eye(r)], [-b[0], -b[1]]]), np.block([[np.eye(r), np.zeros((r, r))], [np.zeros((r, r)), b[2]]])); out = {}
    for z in w:
        if not np.isfinite(z) or not 1e-2 < abs(z) < 50: continue
        z2 = complex(round((z*z).real, 6), round((z*z).imag, 6))
        x = np.sqrt(z2); extra = nullity(f(x))-gen
        if extra <= 0 or z2 in out: continue
        K = sl.null_space(f(x), rcond=1e-6); sg = '-'
        if z2.real > 0:
            g = np.linalg.eigvalsh(K.conj().T@(a1+2*x*a2)@K*np.sign(x.real)); sg = (int((g > 1e-6).sum()), int((g < -1e-6).sum()))
        full = Q@K; idx = np.array(keep); W = np.zeros((4, 6)); 
        for i, j in enumerate(idx):
            if j >= 21: W[(j-21)//6, (j-21) % 6] += (abs(full[i])**2).sum()
        out[z2] = (extra, sg, '' if not shared else 'чётная' if W[1:, [p for p, q in enumerate(PAIRS) if q[0] == 0]].sum() > W[1:, [p for p, q in enumerate(PAIRS) if q[0]]].sum() else 'нечётная')
    return gen, out
def moving(beta, m2, n):
    res = []
    for q in ((.6, 0, 0), (.3, -.5, .4)):
        w = np.sqrt(m2+sum(x*x for x in q)); g = nullity(D((w*1.137, *q), beta)); res.append((g, nullity(D((w, *q), beta))-g))
    return res
if __name__ == '__main__':
    letters(); topological()
    k = .3; M = D((k, 0, 0, 0), 0); I = np.arange(17, 45); tt = np.zeros(17); tt[5] = 1; tt[10] = -1; O = np.arange(17)
    s = (tt@(M[np.ix_(O, O)]-M[np.ix_(O, I)]@np.linalg.solve(M[np.ix_(I, I)], M[np.ix_(I, O)]))@tt).real; print('3) гравитон без нового вопроса: строка %.4f k0^2, знак %+d' % (s/k**2, np.sign(s)))
    w = np.linalg.eigvalsh(F2((1, 0, 0, 0))[np.ix_(range(27, 45), range(27, 45))]); print('4) знаки при квадрате скорости у 18 пространственных связей: плюсов', (w > 1e-9).sum(), ', минусов', (w < -1e-9).sum()); print('5) колебания в покое, L = счёт ОТО + beta F^2')
    for beta in (1., -1.):
        for name, keep in (('сумма мерок и репер', list(range(45))), ('разность мерок', list(range(16, 45)))):
            g, o = spectrum(beta, keep, 'сумма' in name); print(f'   beta = {beta:+.0f}, {name}: свободных направлений {g}')
            for m2, (n, sg, par) in o.items():
                print(f'      m^2 = {m2.real:+.4f}{m2.imag:+.4f}i, состояний {n}, вычеты (+, -) {sg}, {par}', '| при движении (калибровка, лишние нули):' if 'сумма' in name and m2.real > 0 else '', moving(beta, m2.real, n) if 'сумма' in name and m2.real > 0 else '')
