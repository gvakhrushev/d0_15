#!/usr/bin/env python3
"""Средний квадрат разностей из одного знака энергии. Нужны numpy и sympy. Запуск: python3 -B check.py"""
import itertools
import numpy as np
N = 16; X = np.stack(np.meshgrid(*[np.arange(N)*2*np.pi/N]*3, indexing='ij')); KK = np.fft.fftfreq(N, 1/N); KS = np.stack(np.meshgrid(KK, KK, KK, indexing='ij'))
def d(f, i): return np.real(np.fft.ifftn(1j*KS[i]*np.fft.fftn(f, axes=(-3, -2, -1)), axes=(-3, -2, -1)))
def curv(g):
    """Кривизна R и корень из определителя для метрики g[i,j,x,y,z] на торе."""
    G = np.moveaxis(g, (0, 1), (-2, -1)); I = np.moveaxis(np.linalg.inv(G), (-2, -1), (0, 1)); D = np.stack([d(g, k) for k in range(3)])
    L = .5*(np.einsum('kij...->ijk...', D)*0+np.einsum('jki...->ijk...', D)+np.einsum('kji...->ijk...', D)-np.einsum('ijk...->ijk...', D))
    Ga = np.einsum('il...,ljk...->ijk...', I, L); dG = np.stack([d(Ga, k) for k in range(3)])
    Ric = np.einsum('iijk...->jk...', dG)-np.einsum('kiji...->jk...', dG)+np.einsum('iil...,ljk...->jk...', Ga, Ga)-np.einsum('ikl...,lij...->jk...', Ga, Ga)
    return np.einsum('ij...,ij...->...', I, Ric), np.sqrt(np.linalg.det(G)), I, Ga
def field(rng, amp):
    h = np.zeros((3, 3, N, N, N))
    for _ in range(6):
        k = rng.integers(-2, 3, 3); m = rng.normal(size=(3, 3)); h += (m+m.T)[..., None, None, None]*np.cos(np.tensordot(k, X, 1)+rng.uniform(0, 6))
    return amp*h/abs(h).max()
def identity():
    print('1) вторая вариация суммы w*sqrt(g)*R с весом w = 1 - A tr h, случайные h на торе')
    rng = np.random.default_rng(2); E = np.eye(3)[..., None, None, None]
    for A in (0., 1.):
        h0 = field(rng, 1.); D = np.stack([d(h0, k) for k in range(3)]); T = np.einsum('kii...->k...', D); v = np.einsum('iij...->j...', D); tr = np.einsum('ii...->...', h0)
        q = -.25*(D**2).sum((0, 1, 2))+.25*(T**2).sum(0)-.5*(T*v).sum(0)+.5*np.einsum('kij...,ijk...->...', D, D); lin = sum(d(v[j], j)-d(T[j], j) for j in range(3)); ex = (q-A*tr*lin).mean()
        for a in (1e-2, 1e-3):
            R, s, _, _ = curv(E+a*h0); r2 = ((1-A*a*tr)*s*R).mean()/a**2; print(f'   A = {A}, размер {a}: счёт {r2:.5f}, формула {ex:.5f}')
def bound():
    """Квадратичная форма в гармонических именах после перестановки производных: -|dh|^2/4 + (1/8 - A/2)|d tr h|^2."""
    import sympy as sp
    A = sp.symbols('A'); k = sp.Matrix(sp.symbols('k1:4')); hs = sp.symbols('h1:7'); h = sp.Matrix(3, 3, lambda i, j: hs[[0, 1, 2, 1, 3, 4, 2, 4, 5][3*i+j]]); t = h.trace(); v = h*k; k2 = (k.T*k)[0]
    full = -sp.Rational(1, 4)*k2*(h*h).trace()+sp.Rational(1, 4)*k2*t**2-sp.Rational(1, 2)*t*(k.T*v)[0]+sp.Rational(1, 2)*(v.T*v)[0]-A*t*(k2*t-(k.T*v)[0]); sub = -sp.Rational(1, 4)*k2*(h*h).trace()+(sp.Rational(1, 8)-A/2)*k2*t**2
    z = [sp.expand(e) for e in (v-k*t/2)]; sol = sp.solve(z, [hs[2], hs[4], hs[5]], dict=True)[0]; print('2) при условии гармонических имён форма равна -|dh|^2/4 + (1/8 - A/2)|d tr h|^2:', sp.simplify((full-sub).subs(sol)) == 0, '; без веса (A = 0) след входит с обратным знаком, поэтому нужен A > 1/4')
def waves():
    print('3) короткая волна малой силы: читается ли она как отрицательная энергия')
    for a, n in ((.1, 1), (.1, 3), (.1, 5)):
        h = np.zeros((3, 3, N, N, N)); c = a*np.cos(n*X[0]); h[1, 1] = c; h[2, 2] = -c; g = np.zeros_like(h); g[0, 0] = 1; g[1, 1] = np.exp(c); g[2, 2] = np.exp(-c); R, s, _, _ = curv(g)
        print(f'   размах {a}, частота {n}: среднее R = {(s*R).mean():.4f}, средний квадрат разностей {sum((d(g, k)**2).sum((0, 1)).mean() for k in range(3)):.4f}')
if __name__ == '__main__': identity(); bound(); waves()
