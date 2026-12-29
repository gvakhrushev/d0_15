#!/usr/bin/env python3
"""Сохранность старых букв и дрожание связи. Нужны numpy, scipy, sympy. Запуск: python3 -B check.py"""
import itertools, os, sys
import numpy as np
import sympy as sp
import scipy.linalg as sl
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jitter import ETA, base, symbol, exact
np.seterr(all='ignore'); TH = 2*np.pi/3
sv = lambda M: np.linalg.svd(M, compute_uv=False)[-1]
def frame(p, R): p = p.reshape(4, 4); n = np.linalg.norm(p); return sl.expm(R*p*np.tanh(n)/max(n, 1e-12))
def compare():
    rng = np.random.default_rng(0); w = 0
    for n in range(3):
        e = np.eye(4)+(.4*rng.normal(size=(4, 4)) if n else 0); A, B = exact(e), base(e)
        for _ in range(3):
            k = rng.uniform(-3, 3, 4); H = A(k); ix = list(range(21, 45))+list(range(17, 21)); M = symbol(B, k); w = max(w, abs(H[np.ix_(ix, ix)]-M[:28]).max(), abs(H[16, 17:21]/1j-M[28, 24:]).max())
    print(f'1) формула против второй вариации точных петель, 3 репера, 9 частот: {w:.1e}')
def quad(g, c, s, t, y, half, x32):
    u = [t[i]*g[i]*y[i]*half for i in range(4)]; r = 0
    for q in range(4):
        o = [i for i in range(4) if i != q]; U = sum(u[i] for i in o); r += x32*g[q]*(c[q]*y[q])**2-s[q]*c[q]*y[q]*U+s[q]**2/g[q]*(U*U*half-sum(u[i]**2 for i in o))
    return r
def diagonal():
    rng = np.random.default_rng(3); w = 0
    for _ in range(5):
        e = np.diag(np.exp(.5*rng.normal(size=4))); g = np.diag(e@ETA@e); k = rng.uniform(-2.8, 2.8, 4); M = symbol(base(e), k)[:28]; X = e@(M[24:, :24]@np.linalg.solve(M[:24, :24], M[:24, 24:]))@e
        N = lambda y: quad(g, np.cos(k), np.sin(k), np.tan(k/2), y, .5, 1.5); H = np.array([[(N(a+b)-N(a-b))/4 for b in np.eye(4)] for a in np.eye(4)]); f = X/H; w = max(w, abs(f/f[0, 0]-1).max())
    print(f'2) прямоугольная метрика: форма от y совпала с точной до {w:.1e}')
def parity():
    z = sp.symbols('z0:4'); G = sp.symbols('g0:4'); x = sp.symbols('x0:4'); I = sp.I
    print('   то же в целых числах: z = exp(ik), y_r = (z_r+1) x_r, D = определитель 32N')
    for m in (1, 2, 3, 4):
        g = G if m < 4 else (1, -1, -1, -1); gens = list(z[:m])+(list(g[:m]) if m < 4 else [])
        ch = [(z[i]**2+1)/z[i] for i in range(m)]; sh = [-I*(z[i]**2-1)/z[i] for i in range(m)]; y = [(z[i]+1)*x[i] for i in range(m)]; u = [-I*(z[i]-1)*g[i]*x[i] for i in range(m)]; F = 0
        for q in range(m):
            o = [r for r in range(m) if r != q]; U = sum(u[r] for r in o); F += 12*g[q]*ch[q]**2*y[q]**2-4*sh[q]*ch[q]*y[q]*U+sh[q]**2/g[q]*(U**2-2*sum(u[r]**2 for r in o))
        D = sp.expand((sp.hessian(sp.expand(F), x[:m])/2).det(method='berkowitz')); P = sp.Poly(sp.expand(D*sp.prod(z[:m])**8*sp.prod(g[:m])**2), *gens); c = P.content(); v = 0
        while c % 2 == 0: c //= 2; v += 1
        Q = sp.Poly(P.as_expr()/2**v, *gens, modulus=2); R = sp.Poly(sp.prod([z[i]**6*(z[i]+1)**6*(g[i]**3 if m < 4 else 1) for i in range(m)]), *gens, modulus=2)
        print(f'   дрожит направлений {m}: D = 2^{v} * целый многочлен, по модулю 2 он равен произведению степеней z_r, z_r+1, g_r:', (Q-R).is_zero, '' if m < 4 else '(метрика плоская)')
def chains():
    rng = np.random.default_rng(6); print('3) плоский репер и два случайных: наименьшая невязка у частоты, которая живёт на L уровнях подряд')
    for n in range(3):
        B = base(np.eye(4)+(.35*rng.normal(size=(4, 4)) if n else 0)); out = []
        for L in (1, 2, 3, 6):
            f = lambda k: max(sv(symbol(B, 2**i*k)) for i in range(L)); out.append(min(minimize(f, rng.uniform(-np.pi, np.pi, 4), method='Nelder-Mead', options=dict(xatol=1e-10, fatol=1e-13, maxiter=700)).fun for _ in range(10)))
        print('   L = 1, 2, 3, 6:', ' '.join('%.0e' % v for v in out))
def flat():
    B = base(np.eye(4)); n = 0; low = {}
    for q in (3, 5, 7, 9, 11, 13, 15):
        v = [sv(symbol(B, 2*np.pi*np.array(m)/q)) for m in itertools.product(range(q), repeat=4) if any(m) and m[1] <= m[2] <= m[3]]; n += len(v); low[q] = float('%.1e' % min(v))
    print(f'4) плоский репер, повторяющиеся частоты нечётного порядка до 15: {n}, наименьшая невязка по порядкам {low}')
def special():
    rng = np.random.default_rng(11); print('5) особые реперы: волна с k = 2pi/3 решает уравнения на всех уровнях, но поворот старого ребра вдвое меньше нового')
    for k in ([0, 1, 0, 0], [0, 1, 1, 0]):
        k = TH*np.array(k); r = min((minimize(lambda p: sv(symbol(base(frame(p, 1.5)), k)), rng.normal(size=16)*.4, method='BFGS', options=dict(maxiter=150)) for _ in range(5)), key=lambda r: r.fun); e = frame(r.x, 1.5); V = np.linalg.svd(symbol(base(e), k))[2][-1]
        print('   k/(2pi/3) =', (k/TH).round().astype(int), f'невязка {r.fun:.0e}, число обусловленности репера {np.linalg.cond(e):.1f}, |w_r| =', np.linalg.norm(V[:24].reshape(4, 6), axis=1).round(3), ', множитель за уровень', np.abs(np.cos(k/2)).round(3))
    low = []
    for A in ([], [0], [1], [0, 1], [1, 2], [0, 1, 2], [1, 2, 3]):
        for ks in ([TH], [2*np.pi/7, 4*np.pi/7, -6*np.pi/7], [2*np.pi/5, 4*np.pi/5]):
            k = np.array([0 if r in A else ks[r % len(ks)]*(1 if r % 2 else -1) for r in range(4)]); keep = [6*r+p for r in A for p in range(6)]+list(range(24, 28))
            low.append(min(minimize(lambda p: sv(symbol(base(frame(p, .5)), k)[:, keep]), rng.normal(size=16)*.4, method='BFGS', options=dict(maxiter=60)).fun for _ in range(2)))
    print(f'   если оставить связь только там, где она не гаснет: 21 набор частот, |log e| <= 0.5, наименьшая невязка {min(low):.1e}, нулей нет')
if __name__ == '__main__': compare(); diagonal(); parity(); chains(); flat(); special()
