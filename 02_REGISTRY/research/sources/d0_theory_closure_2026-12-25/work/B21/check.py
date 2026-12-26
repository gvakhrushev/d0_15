#!/usr/bin/env python3
"""B21. Дыры движутся как пыль. 1) тензор Эйнштейна в координатах с плоскими срезами, разностями; 2) плотная укладка шаров; 3) отличие метрики от пыли. Нужен numpy."""
import numpy as np
from math import pi
rng = np.random.default_rng(21)
def einstein(V, t, X, h=2e-3):
    """G_ab численно для ds^2 = -dt^2 + |dX - V dt|^2, разности четвёртого порядка"""
    def g(p):
        v = V(p[0], p[1:]); m = np.eye(4); m[0, 0] = -1+v@v; m[0, 1:] = m[1:, 0] = -v; return m
    c = {-2: 1/12, -1: -8/12, 1: 8/12, 2: -1/12}
    def dg(p): return np.array([sum(w*g(p+s*h*np.eye(4)[a]) for s, w in c.items())/h for a in range(4)])
    def Gam(p): d = dg(p); return .5*np.einsum('ad,bdc->abc', np.linalg.inv(g(p)), d+d.transpose(2, 1, 0)-d.transpose(1, 0, 2))
    p = np.array([t, *X]); G = Gam(p); dG = np.array([sum(w*Gam(p+s*h*np.eye(4)[a]) for s, w in c.items())/h for a in range(4)])
    R = np.einsum('aabc->bc', dG)-np.einsum('baac->bc', dG)+np.einsum('aad,dbc->bc', G, G)-np.einsum('abd,dac->bc', G, G); m = g(p); return R-.5*m*np.einsum('ab,ab', np.linalg.inv(m), R), m
def pack(n, lo, seed=0):
    """непересекающиеся шары в единичном кубе (тор): по очереди от больших к малым"""
    r_ = np.random.default_rng(seed); C = np.zeros((0, 3)); R = np.zeros(0)
    for _ in range(n):
        P = r_.uniform(0, 1, (400, 3)); d = np.full(400, .25)
        if len(R): D = abs(P[:, None]-C[None]); D = np.minimum(D, 1-D); d = np.minimum(d, (np.sqrt((D**2).sum(2))-R).min(1))
        i = d.argmax()
        if d[i] > lo: C, R = np.vstack([C, P[i]]), np.append(R, d[i])
    return C, R
if __name__ == '__main__':
    M = .02; hole = lambda t, X: X*np.sqrt(2*M/np.linalg.norm(X)**3); dust = lambda t, X: 2/(3*t)*X; e1 = e2 = 0
    for _ in range(20):
        t = rng.uniform(1, 3); X = rng.normal(size=3); X *= rng.uniform(.5, 1)/np.linalg.norm(X)
        e1 = max(e1, abs(einstein(hole, t, X)[0]).max()); G, m = einstein(dust, t, X); u = m@np.array([1, *(2/(3*t)*X)]); e2 = max(e2, abs(G-8*pi/(6*pi*t*t)*np.outer(u, u)).max())
    print(f'1) внутри шара G = 0: ошибка {e1:.1e}; снаружи G - 8 pi rho u u, rho = 1/(6 pi t^2): ошибка {e2:.1e}')
    t = 2.; H = 2/(3*t); r = .3; print(f'   сшивка: скорость на границе sqrt(2M/r) = {np.sqrt(2*(4*pi/3)/(6*pi*t*t)*r**3/r):.12f}, H r = {H*r:.12f}')
    print('2) укладка шаров: число шаров, наименьший радиус, доля объёма вне шаров')
    for n in (50, 400, 1500): C, R = pack(n, 0); print(f'   {len(R):5d} | {R.min():.4f} | {1-(4*pi/3*R**3).sum():.3f}')
    print('3) наибольшее отличие скорости сетки от пыли при r >= 0,1 радиуса шара, в единицах H R:', f'{max(abs(np.sqrt(1/x)-x) for x in np.linspace(.1, 1, 1000)):.3f}, то есть стремится к нулю вместе с R')
