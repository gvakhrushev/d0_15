#!/usr/bin/env python3
"""Остаток после усреднения: связь отлична от нуля только в направлениях A, где k_r = 0, начала любые. Нужны numpy, scipy. Запуск: python3 -B check.py"""
import itertools, os, sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B9'))
from jitter import ETA, GEN, base, symbol, exact
np.seterr(all='ignore')
def outer(e, k):
    """Строки репера и мерки (docs/03, теорема 4), неизвестные: 24 числа omega_r^p, затем y_a. Репер варьируется как e*eps."""
    s = np.sin(k); C = np.cos(k/2); w = np.zeros((4, 4, 4, 28)); b = np.linalg.inv(e)
    for r in range(4):
        for p in range(6): w[r, :, :, 6*r+p] = C[r]*b@GEN[p]@ETA@b.T
    Y = np.zeros((4, 28)); Y[:, 24:] = b; W = np.einsum('t,tntA->nA', np.ones(4), w); sg = s@Y
    R = np.einsum('m,nA->nmA', s, W)-np.einsum('t,mntA->nmA', s, w); tr = np.einsum('nnA->A', R); C2 = C*C
    return np.array([2*R[n, m]-(n == m)*tr+C2[n]*(s[m]*Y[n]-(n == m)*sg) for n in range(4) for m in range(4)]+[(s*(C2.sum()-C2))@Y])
def compare():
    rng = np.random.default_rng(3); w = 0
    for n in range(2):
        e = np.eye(4)+(.3*rng.normal(size=(4, 4)) if n else 0); A = exact(e); ix = list(range(21, 45))+list(range(17, 21))
        for _ in range(2):
            k = rng.uniform(-2.5, 2.5, 4); H = A(k); E = H[:16][:, ix].reshape(4, 4, 28); got = np.einsum('am,anA->nmA', e, E).reshape(16, 28); O = outer(e, k); f = np.vdot(O[:16], got)/np.vdot(O[:16], O[:16]); w = max(w, abs(got-f*O[:16]).max()/abs(f)); f = np.vdot(O[16], H[16, ix])/np.vdot(O[16], O[16]); w = max(w, abs(H[16, ix]-f*O[16]).max()/abs(f))
    print(f'1) строки репера и мерки против второй вариации точных петель, 2 репера, 4 частоты: {w:.0e}')
def tensor(k):
    """Строки в неизвестных w_r^{pq} = cos(k_r/2) omega_r^{pq} (верхние индексы в столбцах репера) и Y: линейны по g_{ab}."""
    P = list(itertools.combinations(range(4), 2)); W = np.zeros((4, 4, 4, 28)); Y = np.eye(28)[24:]
    for r in range(4):
        for a, (p, q) in enumerate(P): W[r, p, q, 6*r+a] = 1; W[r, q, p, 6*r+a] = -1
    s, c, T, C = np.sin(k), np.cos(k), np.tan(k/2), np.cos(k/2)**2
    def rows(g):
        v = np.einsum('rpmA,mt->rptA', W, g); X = np.einsum('rrmA,tmtB->AB', v, W)-np.einsum('trmA,rmtB->AB', v, W); Q = np.zeros((28, 28))
        for r, t in itertools.permutations(range(4), 2):
            Q += 2*c[t]*(np.outer(v[r, r, t], Y[t])-np.outer(v[r, t, t], Y[r]))-T[r]*s[t]*(np.outer(v[r, r, r], Y[t])-np.outer(v[r, t, r], Y[r]))
        return (X+X.T)/2+(Q+Q.T)/4
    G = np.array([rows(np.outer(np.eye(4)[a], np.eye(4)[b])/2+np.outer(np.eye(4)[b], np.eye(4)[a])/2) for a in range(4) for b in range(4)]).reshape(4, 4, 28, 28)
    R = np.einsum('r,tptA->prA', s, W)-np.einsum('t,rptA->prA', s, W); tr = np.einsum('nnA->A', R); sg = s@Y
    O = np.array([2*R[n, m]+C[n]*(s[m]*Y[n]-(m == n)*sg)-(m == n)*tr for n in range(4) for m in range(4)]+[-(s*(C.sum()-C))@Y]); return G, O
def least(k, A, rng, starts, stop=0.):
    """Наименьшее сингулярное число системы, где связь есть только в направлениях A, по метрикам с |log собств. масштаба| <= 1."""
    cols = [6*r+p for r in A for p in range(6)]+list(range(24, 28)); G, O = tensor(k); G = G[:, :, :, cols]; O = O[:, cols]; best = 9
    def f(x):
        L = x.reshape(4, 4); g = L.T@ETA@L; M = np.vstack([np.einsum('ab,abij->ij', g, G), O]); u, s, v = np.linalg.svd(M, full_matrices=False)
        d = np.einsum('i,abij,j->ab', u[:28, -1], G, v[-1]); pen = L.T@L; w, q = np.linalg.eigh(pen); lo, hi = np.exp(-2), np.exp(2); z = np.minimum(w-lo, 0)+np.maximum(w-hi, 0)
        return s[-1]+(z**2).sum(), (ETA@L@(d+d.T)+4*L@(q*z)@q.T).ravel()
    for _ in range(starts):
        r = minimize(f, (np.eye(4)+.5*rng.normal(size=(4, 4))).ravel(), jac=True, method='BFGS', options=dict(maxiter=200)); best = min(best, r.fun)
        if best < stop: break
    return best
def search():
    rng = np.random.default_rng(8); w = 0
    for _ in range(3):
        k = rng.uniform(-2.5, 2.5, 4); e = np.eye(4)+.3*rng.normal(size=(4, 4)); b = np.linalg.inv(e); G, O = tensor(k); S = symbol(base(e), k)[:28]
        P = list(itertools.combinations(range(4), 2)); U = np.zeros((28, 28)); g = e.T@ETA@e
        for r in range(4):
            for p in range(6): m = b@GEN[p]@ETA@b.T; U[6*r:6*r+6, 6*r+p] = [np.cos(k[r]/2)*m[i, j] for i, j in P]
        U[24:, 24:] = b; H = U.T@np.einsum('ab,abij->ij', g, G)@U; f = np.vdot(H, S)/np.vdot(H, H); w = max(w, abs(S-f*H).max()/abs(S).max())
    print(f'2) те же внутренние строки в виде, линейном по метрике: расхождение {w:.0e}')
    print('3) точки нечётного порядка, связь только при k_r = 0, метрика подбирается: наименьшее сингулярное число')
    for m in range(1, 5):
        low = (9, None); cnt = 0
        for q in (3, 5, 7, 9):
            for B in itertools.combinations(range(4), m):
                pts = [p for p in itertools.product(range(1, q), repeat=m) if p[0] <= (q-1)//2]; rng.shuffle(pts)
                for p in pts[:4]:
                    k = np.zeros(4); k[list(B)] = 2*np.pi*np.array(p)/q; k = (k+np.pi) % (2*np.pi)-np.pi; v = least(k, [r for r in range(4) if r not in B], rng, 3); cnt += 1; low = min(low, (v, (B, tuple(int(i) for i in p), q)))
        print(f'   дрожат {m} направл.: частот {cnt}, наименьшее {low[0]:.4f} при {low[1]}')
    print('4) контроль, те же поиски на частотах, которые доказательство называет исключительными')
    x = np.arccos(1/3); ka = 1.1; kc = np.arccos((1+np.cos(ka))/2)
    for name, k, A in (('cos k = 0, одно направление', [0, np.pi/2, 0, 0], (0, 2, 3)), ('cos k = 0, два', [0, np.pi/2, np.pi/2, 0], (0, 3)), ('cos k = 1/3, два', [0, x, x, 0], (0, 3)), ('cos k = 1/3, четыре', [x]*4, ()), ('2cos k_c = 1 + cos k_a', [0, ka, ka, kc], (0,))):
        print(f'   {name}: {least(np.array(k, float), A, rng, 12, 1e-7):.1e}')
if __name__ == '__main__': compare(); search()
