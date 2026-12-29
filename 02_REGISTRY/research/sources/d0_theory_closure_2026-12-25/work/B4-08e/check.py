#!/usr/bin/env python3
"""Искривлённая запись, которая решает уравнения для каждого набора имён сразу. Метрика задана точно, кривизна считается в двух случайных точках.
Нужны numpy и sympy. Запуск: python3 -B check.py"""
import itertools, random
import numpy as np
import sympy as sp
def curvature(g, X, at):
    """Кривизна в точке: производные многочленов берутся точно, свёртка в обычных числах."""
    n = len(X); g0 = np.zeros((n, n)); d1 = np.zeros((n,)*3); d2 = np.zeros((n,)*4)
    for i in range(n):
        for j in range(n):
            e = g[i, j]; g0[i, j] = e.subs(at)
            for k in range(n) if e.free_symbols else ():
                f = sp.diff(e, X[k])
                if f == 0: continue
                d1[i, j, k] = f.subs(at)
                for l in range(n): d2[i, j, k, l] = sp.diff(f, X[l]).subs(at)
    gi = np.linalg.inv(g0); G = (np.einsum('abc->abc', d1)+np.einsum('acb->abc', d1)-np.einsum('bca->abc', d1))/2       # Gamma_{a,bc}
    R = (np.einsum('adbc->abcd', d2)+np.einsum('bcad->abcd', d2)-np.einsum('acbd->abcd', d2)-np.einsum('bdac->abcd', d2))/2
    R += np.einsum('ef,ebc,fad->abcd', gi, G, G)-np.einsum('ef,ebd,fac->abcd', gi, G, G)
    return np.einsum('ac,abcd->bd', gi, R), abs(R).max()            # знак: у сферы Ric = +g
def record(q, matter):
    x = sp.symbols(f'x0:{q}'); T = {}; Z = {}
    for a, b in itertools.combinations(range(q), 2): T[a, b], Z[a, b] = sp.symbols(f't{a}{b} z{a}{b}')
    u = {p: T[p]-Z[p] for p in T}; w = {p: sp.Integer(i+1) for i, p in enumerate(T)}
    X = [v for p in T for v in (T[p], Z[p])]+list(x); n = len(X); g = sp.diag(*([1, -1]*len(T)+[-1]*q)); Phi = sum((w[p]*u[p] for p in T), sp.Integer(0)) if matter else sp.Integer(0)
    rows = {p: sp.Matrix([[1 if v == T[p] else -1 if v == Z[p] else 0 for v in X]]) for p in T}; h = sp.Symbol('h')
    for p, r in itertools.product(T, repeat=2):
        H = sp.Integer(0)
        if p == r: a, b = p; H = (1+u[p])*(x[a]**2-x[b]**2)*w[p]
        if matter:                                  # R_uu = c_s Phi'^2, c_s = (s^2-1)(s^2-2)/2: 3 при s = 2, 28 при s = 3
            if p == r: a, b = p; H += w[p]**2*(3*(x[a]**2+x[b]**2)/2+sum(25*x[c]**2 for c in range(q) if c not in p))
            else: H += w[p]*w[r]*28*(x[0]**2+x[1]**2+x[2]**2)/3
        g += H*rows[p].T*rows[r]
    return X, x, T, Z, g, Phi
def test(q, matter):
    X, x, T, Z, g, Phi = record(q, matter); res = []; rnd = random.Random(4)
    for s in range(2, q+1):
        for S in itertools.combinations(range(q), s):
            keep = [v for p in T if set(p) <= set(S) for v in (T[p], Z[p])]+[x[a] for a in S]; ix = [X.index(v) for v in keep]; bad = 0; cur = 1e9
            for _ in range(2):
                at = {v: sp.Rational(rnd.randint(-9, 9), 8) for v in X}; R, c0 = curvature(g.extract(ix, ix), keep, at)
                D = np.array([float(sp.diff(Phi, v).subs(at)) for v in keep]); c = (s*s-1)*(s*s-2)/2; bad = max(bad, abs(R-c*np.outer(D, D)).max()); cur = min(cur, c0)
            res.append((S, len(keep), bad, cur))
    return res
if __name__ == '__main__':
    a, b = sp.symbols('a b'); R, _ = curvature(sp.diag(1, sp.sin(a)**2), [a, b], {a: sp.Rational(1, 2), b: 0}); print('знак на сфере: Ric_aa =', round(R[0, 0], 9))
    for q, matter in ((2, False), (3, False), (4, False), (2, True), (3, True)):
        print(f'имён {q}, направлений {q*q}, поле мерки {"есть" if matter else "постоянно"}')
        for S, n, bad, cur in test(q, matter): print(f'   имена {S}: направлений {n:2}, невязка уравнений {bad:.1e}, наибольшая компонента кривизны {cur:.2f}')
