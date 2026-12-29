#!/usr/bin/env python3
"""Ограниченность первых разностей. Точные петли берутся из ../B4-03/check.py. Нужен numpy. Запуск: python3 -B check.py"""
import math, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); ns = {'__name__': 'loops'}
exec(open(os.path.join(here, '..', 'B4-03', 'check.py'), encoding='utf-8').read(), ns); Rec, rows = ns['Rec'], ns['rows']
zero = lambda X, r=0: np.zeros((4, 4))
def flat():
    """Плоская запись с неровно расставленными местами: e_r зависит только от своей координаты r."""
    H = .3; a = lambda r, x: 1+.4*sum(2**(-H*k)*math.cos(2**k*(x+.37*r)*math.pi) for k in range(40))*(1-2**-H)
    print('1) плоская запись, столбец e_r = a_r(x_r), a_r непрерывна и нигде не дифференцируема')
    for n in (16, 256, 4096):
        rec = Rec(1/n, lambda X: np.diag([a(r, X[r]) for r in range(4)]), lambda X: 0., lambda X: np.zeros(4), zero)
        R = [rows(rec, x) for x in ((1, 2, 3, 4), (5, 3, 2, 7))]; w = max(abs(v).max() for q in R for v in q.values())
        d = max(abs(a(r, (i+1)/n)-a(r, i/n))*n for r in range(4) for i in range(n)); v = [a(r, i/n) for r in range(4) for i in range(n)]
        print(f'   n = {n:4d}: репер от {min(v):.2f} до {max(v):.2f}, наибольшая первая разность {d:8.1f}, наибольшая строка цены {w:.1e}')
def focus():
    """Плоские волны g = 2 du dv - L^2(e^{2b}dy^2 + e^{-2b}dz^2), L'' = -b'^2 L. Оценка из одних показаний."""
    print("2) плоские волны: сумма b'^2 L с пробой chi против суммы |chi''| L; b' = A cos(u/длина)")
    N = 100000; u = np.linspace(-1, 1, N+1); d = u[1]-u[0]; chi = (1-u*u)**4; c2 = np.abs(np.gradient(np.gradient(chi, d), d))
    for lam, A in ((.1, 1.), (.01, 1.), (.001, 1.), (.001, 3.)):
        bp = A*np.cos(u/lam); L = np.empty(N+1); L[N//2] = 1; P = 0.
        for s in (1, -1):
            l, p, i = 1., 0., N//2
            for _ in range(N//2): p -= .5*s*d*bp[i]**2*l; l += d*s*p; i += s; p -= .5*s*d*bp[i]**2*l; L[i] = l
        ok = L > 0; left = (chi*bp**2*L).sum()*d; right = (c2*np.abs(L)).sum()*d
        print(f"   длина волны {lam}, размах {A}: слева {left:.3f}, справа {right:.3f}, наименьшее L {L.min():.2f}{'' if ok.all() else ' (фокус внутри окна, показание вырождается)'}")
def frames():
    """Плоская запись, где на новых узлах местная рамка выбрана произвольно, а на старых не тронута."""
    rng = np.random.default_rng(5); ETA = ns['ETA']; n = 16; lam = {}; add, unit = ns['add'], ns['unit']
    def frame(x):
        if all(v % 2 == 0 for v in x): return np.eye(4)
        if x not in lam: m = .25*rng.normal(size=(4, 4)); K = ETA@(m-m.T); lam[x] = np.linalg.solve(np.eye(4)-K/2, np.eye(4)+K/2)
        return lam[x]
    node = lambda X: tuple(int(round(v*n)) for v in X)
    def om(X, r):
        x = list(X); x[r] -= .5/n; x = node(x); R = frame(x)@np.linalg.inv(frame(add(x, unit(r)))); return n*2*np.linalg.solve(R+np.eye(4), R-np.eye(4))
    rec = Rec(1/n, lambda X: frame(node(X)), lambda X: 0., lambda X: np.zeros(4), om); w = max(abs(v).max()*(1/n if k == 'w' else 1/n**2) for x in ((2, 2, 2, 2), (3, 2, 4, 5)) for k, v in rows(rec, x).items())
    K = max(abs(om(np.array(x)/n+np.eye(4)[r]*.5/n, r)/n).max() for x in ((2, 2, 2, 2), (3, 2, 4, 5)) for r in range(4))
    old = np.linalg.norm(frame((2, 2, 2, 2))@np.linalg.inv(frame((3, 2, 2, 2)))@frame((3, 2, 2, 2))@np.linalg.inv(frame((4, 2, 2, 2)))-np.eye(4))
    print(f'3) плоская запись с произвольной рамкой на новых узлах: поворот на ребре до {K:.2f}, старое ребро сдвинуто на {old:.0e}, строки цены по сырым буквам {w:.0e}')
if __name__ == '__main__': flat(); focus(); frames()
