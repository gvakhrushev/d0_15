"""Запись, одинаковая во всех местах: точное ненулевое решение на одном уровне и что с ним на соседних. Нужен numpy."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'B18')); from tower3 import *
from scipy.linalg import sqrtm
def system(e): s = Sys((1, 1, 1, 1), e, 1., 1); F = s.res; s.res = lambda v: F(v)[:, :-1]; return s
def toK(v): return np.einsum('rp,pab->rab', v[4:].reshape(4, 6), GEN)
def toU(v): return np.array([np.linalg.solve(I4-k/2, I4+k/2) for k in toK(v)])
def letters(U): K = np.array([2*np.linalg.solve(u+I4, u-I4) for u in U]); return np.concatenate([np.zeros(4), (np.stack([K[:, a, b] for a, b in PAIRS], -1)@PI.T).ravel()])
def norm(s, v): return float(np.linalg.norm(s.res(v[None])[0]))
if __name__ == '__main__':
    e = random_e(np.random.default_rng(105), .25); s = system(e); rng = np.random.default_rng([5, 54, 5]); v = rng.uniform(.1, 3)*rng.normal(size=28); v, f = solve(s, v, 400); U = toU(v)
    print('остаток', f'{np.sqrt(f):.1e}', '| наибольшая буква', round(abs(v).max(), 3), '| наименьшее сингулярное число', f'{np.linalg.svd(s.jac(v), compute_uv=False)[-1]:.1e}')
    print('знаки собственных чисел метрики', np.sign(np.linalg.eigvalsh(e.T@np.diag([1, -1, -1, -1])@e)))
    print('наибольшая петля |UrUt - UtUr|', round(max(abs(U[r]@U[t]-U[t]@U[r]).max() for r in range(4) for t in range(r)), 3))
    print('углы и бусты U: собственные числа', [np.round(np.linalg.eigvals(u), 3).tolist() for u in U])
    print('остаток на старшем уровне (U в квадрате)', f'{norm(s, letters(U@U)):.2e}')
    R = np.array([np.real(sqrtm(u)) for u in U]); print('остаток на мелком уровне, если все половины одинаковы', f'{norm(s, letters(R)):.2e}')
    n = 0
    for k in range(8):
        ee = random_e(np.random.default_rng(k+500), .25); t = 0; w = v.copy(); ok = True; st = .05
        while t < 1 and st > 1e-3:
            tt = min(1, t+st); q = system((1-tt)*e+tt*ee); w2, f2 = solve(q, w, 40)
            if f2 < 1e-18 and abs(w2-w).max() < 1: w, t = w2, tt; st = min(.1, st*1.5)
            else: st /= 2
        n += t >= 1 and abs(w).max() > 1e-3
    print('продолжается по отрезку до другого случайного репера:', n, 'из 8')
