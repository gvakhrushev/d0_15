#!/usr/bin/env python3
"""B4-03: независимая проверка docs/03. Петли собраны прямо из (Ск21-23) матрицами 5x5, лемма 1 не используется,
а сверяется. Скрипты агента A не используются. Нужен numpy. Запуск: python3 -B check.py"""
import itertools, math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
ETA = np.diag([1., -1, -1, -1]); I4 = np.eye(4); PAIRS = list(itertools.combinations(range(4), 2))
LOOPS = [(r, s, t, u) for r in range(4) for t in range(4) if r != t for s in (1, -1) for u in (1, -1)]
def unit(r, s=1): return tuple(s*(i == r) for i in range(4))
def add(*v): return tuple(map(sum, zip(*v)))

class Rec:
    """Запись на сетке: места целые, ребро задано началом и положительным направлением. Правка d меняет одно показание."""
    def __init__(s, h, e, phi, y, om): s.h, s.fe, s.fp, s.fy, s.fo, s.d, s.c = h, e, phi, y, om, {}, {}
    def get(s, kind, x, r=0):
        k = (kind, x, r)
        if k in s.d: return s.d[k]
        if k not in s.c:
            X = np.array(x, float)*s.h
            if kind == 'K': X[r] += s.h/2
            s.c[k] = {'e': s.fe, 'p': s.fp, 'y': s.fy}[kind](X) if kind != 'K' else s.h*s.fo(X, r)
        return s.c[k]
    def G(s, x, r, sg):                                  # (Ск21)
        z = add(x, unit(r, sg)); K = s.get('K', x if sg > 0 else z, r)
        R = np.linalg.solve(I4-sg*K/2, I4+sg*K/2); B = np.exp(s.get('p', z)-s.get('p', x))*R
        M = np.zeros((5, 5), complex); M[:4, :4] = B; M[4, 4] = 1
        M[:4, 4] = sg*s.h*(s.get('e', x)[:, r]+B@s.get('e', z)[:, r])/2
        return M, z
    def loop(s, x, r, sg, t, u):                         # (Ск22-23), вклад в L_h
        g1, a = s.G(x, r, sg); g2, _ = s.G(a, t, u); k1, b = s.G(x, t, u); k2, _ = s.G(b, r, sg)
        e = s.get('e', x); b_ = np.linalg.inv(e)
        H = g1@g2@np.linalg.inv(k1@k2); Z = np.vstack([ETA, s.get('y', x)[None, :]])@b_.T
        V = b_@(H@Z)[:4]
        return sg*u*np.linalg.det(e)*(V[r, t]-V[t, r])/(32*s.h**2)
    def L(s, xs): return sum(s.loop(x, *l) for x in xs for l in LOOPS)

def near(x):                                             # все начала петель, которых касается показание у места x
    out = {x}
    for a in range(4):
        for p in (1, -1):
            out.add(add(x, unit(a, p)))
            for b in range(a+1, 4):
                for q in (1, -1): out.add(add(x, unit(a, p), unit(b, q)))
    return out
def rows(rec, x):
    """Все производные по показаниям у места x, комплексный шаг. Связь: производная по omega = K/h."""
    st = 1e-30; out = {'e': [], 'p': [], 'y': [], 'w': []}; xs = near(x)
    def diff(key, dirn, sites):
        rec.d = {}; rec.d = {key: rec.get(*key)+1j*st*dirn}; v = rec.L(sites).imag/st; rec.d = {}; return v
    for a, r in itertools.product(range(4), repeat=2):
        E = np.zeros((4, 4)); E[a, r] = 1; out['e'].append(diff(('e', x, 0), E, xs))
    out['p'].append(diff(('p', x, 0), 1., xs))
    for a in range(4): out['y'].append(diff(('y', x, 0), I4[a], [x]))
    for r in range(4):
        for a, b in PAIRS:
            E = np.zeros((4, 4)); E[a, b] = ETA[b, b]; E[b, a] = -ETA[a, a]
            out['w'].append(diff(('K', x, r), rec.h*E, xs | near(add(x, unit(r)))))
    return {k: np.array(v) for k, v in out.items()}

def lemma1():
    rng = np.random.default_rng(1); worst = 0
    for _ in range(20):
        h = .1; A = lambda *s: rng.normal(size=s)
        e0, e1, p1, y0, w0, w1 = I4+.2*A(4, 4), .3*A(4, 4, 4), A(4), A(4), A(4, 4, 4), A(4, 4, 4, 4)
        def om(X, r): m = w0[r]+np.tensordot(X, w1[r], 1); return ETA@(m-m.T)
        rec = Rec(h, lambda X: e0+np.tensordot(X, e1, 1), lambda X: p1@X, lambda X: y0, om); x = (0,)*4; e = rec.get('e', x); b = np.linalg.inv(e)
        for r, s, t, u in LOOPS:
            R = lambda z, q, g: (lambda K: np.linalg.solve(I4-g*K/2, I4+g*K/2))(rec.get('K', z if g > 0 else add(z, unit(q, -1)), q))
            th = lambda z, q: math.exp(rec.get('p', z))*rec.get('e', z)[:, q]
            def D(i, si, j, sj):
                a = add(x, unit(i, si)); z = add(a, unit(j, sj)); Ri = R(x, i, si); Rw = Ri@R(a, j, sj)
                return Rw, h/2*(si*(th(x, i)+Ri@th(a, i))+sj*(Ri@th(a, j)+Rw@th(z, j)))
            Rw, Dw = D(r, s, t, u); Rb, Db = D(t, u, r, s); Q = Rw@np.linalg.inv(Rb); tau = Dw-Q@Db
            P = b@((Q-I4)@ETA+np.outer(tau, y0))@b.T; val = s*u*np.linalg.det(e)*(P[r, t]-P[t, r])/(32*h*h)
            worst = max(worst, abs(val-rec.loop(x, r, s, t, u)))
    print('1) лемма 1 против (Ск21-23), 960 петель: наибольшее расхождение %.1e' % worst)

def boost(r, f0, f1=0.):                                 # omega_r с e_i' : строка i, столбцы 0 и 1
    m = np.zeros((4, 4)); m[r, 0] = m[0, r] = f0; m[r, 1] = -f1; m[1, r] = f1; return m
def kasner(n, q):                                        # t = 1+x0, g = dt^2 - t^(2/3) dx^2, Phi = q log t
    T = lambda X: 1+X[0]
    e = lambda X: np.diag([1., *[T(X)**(1/3)]*3])
    om = lambda X, r: boost(r, (1/3+q)*T(X)**(-2/3)) if r else np.zeros((4, 4))
    return Rec(1/n, e, lambda X: q*math.log(T(X)), lambda X: np.array([4*q/T(X), 0, 0, 0]), om)
def profile(lam, a=1.):                                  # L'' = -beta'^2 L, RK4 с шагом lam/400, затем точный доворот
    f = lambda u, L, P: (P, -(a*math.cos(u/lam))**2*L)
    def LP(u0):
        N = max(1, math.ceil(abs(u0)/lam*400)); d = u0/N; L, P, u = 1., 0., 0.
        for _ in range(N):
            k1 = f(u, L, P); k2 = f(u+d/2, L+d/2*k1[0], P+d/2*k1[1]); k3 = f(u+d/2, L+d/2*k2[0], P+d/2*k2[1]); k4 = f(u+d, L+d*k3[0], P+d*k3[1])
            L += d/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); P += d/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); u += d
        return L, P
    return LP
def wave(n, lam, a=1.):
    LP = profile(lam, a); memo = {}
    def f(u):
        k = round(u*2*n)
        if k not in memo:
            u = k/(2*n); L, P = LP(u); b, db = lam*a*math.sin(u/lam), a*math.cos(u/lam)
            memo[k] = (L*math.exp(b), L*math.exp(-b), (P+L*db)*math.exp(b), (P-L*db)*math.exp(-b))
        return memo[k]
    def om(X, r):
        if r < 2: return np.zeros((4, 4))
        return boost(r, f(X[0]-X[1])[r], f(X[0]-X[1])[r])
    return Rec(1/n, lambda X: np.diag([1., 1., *f(X[0]-X[1])[:2]]), lambda X: 0., lambda X: np.zeros(4), om)
def limit(n, a=1.):                                      # предел волн: L0 = cos(a u/sqrt2)
    c = a/math.sqrt(2)
    def om(X, r):
        if r < 2: return np.zeros((4, 4))
        d = -c*math.sin(c*(X[0]-X[1])); return boost(r, d, d)
    return Rec(1/n, lambda X: np.diag([1., 1., *[math.cos(c*(X[0]-X[1]))]*2]), lambda X: 0., lambda X: np.zeros(4), om)
def job(a):
    kind, n, p = a
    if kind == 'kasner': rs = [rows(kasner(n, p), (0,)*4)]*2           # обе мерки одинаковы
    elif kind == 'wave': rs = None; R = [rows(wave(n, p), (round(v*n), 0, 0, 0)) for v in (.125, .25)]
    else: rs = None; R = [rows(limit(n), (round(v*n), 0, 0, 0)) for v in (.125, .25)]
    if rs: R = [rs[0]]
    m = lambda k: max(abs(r[k]).max() for r in R)
    return a, 2*m('e'), m('p'), m('y'), m('w'), m('w')*n
if __name__ == '__main__':
    lemma1()
    N = (8, 16, 32, 64); jobs = [('kasner', n, 1/3) for n in N]+[('kasner', n, .4) for n in N]
    W = (64, 256, 1024, 4096); jobs += [('wave', n, n**-.125) for n in W]+[('limit', n, 0) for n in W]
    with ProcessPoolExecutor(4) as ex: res = list(ex.map(job, jobs))
    name = {'kasner': '2) однородное решение, Phi_a = q log t, q =', 'wave': '3) быстрая волна, lambda =', 'limit': '4) предел волн'}
    for (k, n, p), *v in res:
        print(name[k], '' if k == 'limit' else '%.3f' % p, 'n =', n, ': строки e %.2e, Phi %.2e, y %.2e, omega %.2e, K %.2e' % tuple(v))
