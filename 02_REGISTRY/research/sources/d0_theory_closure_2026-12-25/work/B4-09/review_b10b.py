# -*- coding: utf-8 -*-
"""Независимая сверка B10b: взвешенный счёт кривизны на торе, уравнение сдвига, пример с плохими именами."""
import itertools
import numpy as np, sympy as sp
n = 16; q = np.fft.fftfreq(n, 1 / n); Q = np.array(np.meshgrid(q, q, q, indexing='ij')); D = lambda f: np.stack([np.fft.ifftn(1j * Q[i] * np.fft.fftn(f, axes=(-3, -2, -1)), axes=(-3, -2, -1)).real for i in range(3)])
E3 = np.eye(3)[:, :, None, None, None]; ei = lambda s, *a: np.einsum(s, *a, optimize=True)
def curvature(g):
    G = np.moveaxis(np.linalg.inv(np.moveaxis(g, (0, 1), (-2, -1))), (-2, -1), (0, 1)); d = D(g); C = .5 * ei('lsxyz,msqxyz->lmqxyz', G, d.swapaxes(1, 2) + ei('qsmxyz->msqxyz', d) - ei('smqxyz->msqxyz', d))
    dC = D(C); R = ei('llmqxyz->mqxyz', dC) - ei('qlmlxyz->mqxyz', dC) + ei('llsxyz,smqxyz->mqxyz', C, C) - ei('lqsxyz,smlxyz->mqxyz', C, C)
    return ei('mqxyz,mqxyz->xyz', G, R), np.sqrt(np.linalg.det(np.moveaxis(g, (0, 1), (-2, -1))))
def field(rng, kmax=2):
    f = rng.normal(size=(3, 3, n, n, n)); F = np.fft.fftn(f, axes=(-3, -2, -1)) * (np.abs(Q).max(0) <= kmax); f = np.fft.ifftn(F, axes=(-3, -2, -1)).real; f = f + f.swapaxes(0, 1); return f / abs(f).max()
rng = np.random.default_rng(0)
print('1) счёт с весом 1 - tr h, любые h на торе: (точный - квадратичный) / квадратичный')
for t in range(2):
    h0 = field(rng); row = []
    for s in (.04, .02, .01, .005):
        h = s * h0; R, v = curvature(E3 + h); tr = ei('iixyz->xyz', h); d = D(h); dt = D(tr); dv = ei('iijxyz->jxyz', d); ex = ((1 - tr) * R * v).mean()
        qd = (-.25 * (d**2).sum((0, 1, 2)) + .25 * (dt**2).sum(0) - .5 * (dt * dv).sum(0) + .5 * (dv**2).sum(0) + (dt * dv).sum(0) - (dt**2).sum(0)).mean(); row.append('%.1e' % abs(ex / qd - 1))
    print('  ', *row)
print('2) подстановка гармонических имён div h = 1/2 d tr h:', end=' ')
a, b = sp.symbols('H T'); X = sp.Rational; print(sp.simplify(-a / 4 + b / 4 - X(1, 4) * b + X(1, 8) * b + X(1, 2) * b - b), ' где H = |dh|^2, T = |d tr h|^2')
print('3) производная гармонического условия по времени: d_t(g^ij Gamma^k_ij) = -m^ij Gamma^k_ij + D_i m^ik - 1/2 D^k tr m:', end=' ')
x = sp.symbols('x0:3'); t = sp.symbols('t'); r = np.random.default_rng(1)
def rnd(): return sp.Matrix(3, 3, lambda i, j: 0) + sum((sp.Matrix(3, 3, lambda i, j, M=r.integers(-3, 4, (3, 3)): int(M[min(i, j), max(i, j)])) * m for m in (*x, x[0] * x[1], x[2]**2)), sp.zeros(3))
g0 = sp.eye(3) * 7 + rnd(); m = sp.eye(3) + rnd(); g = g0 + t * m; p = dict(zip(x, (sp.Rational(1, 7), sp.Rational(-1, 5), sp.Rational(1, 9))))
def gam(g):
    G = g.inv(); return G, [[[sum(G[l, s] * (sp.diff(g[i, s], x[j]) + sp.diff(g[j, s], x[i]) - sp.diff(g[i, j], x[s])) for s in range(3)) / 2 for j in range(3)] for i in range(3)] for l in range(3)]
g1 = g; gi0, C0 = gam(g0); ev = lambda f: sp.sympify(f).subs(p); I3 = range(3)
C0v = [[[ev(C0[l][i][j]) for j in I3] for i in I3] for l in I3]; Gv = gi0.subs(p); mv = m.subs(p); dm = [[[ev(sp.diff(m[i, j], x[k])) for j in I3] for i in I3] for k in I3]; dg = [[[ev(sp.diff(g0[i, j], x[k])) for j in I3] for i in I3] for k in I3]
Dm = [[[dm[k][i][j] - sum(C0v[l][k][i] * mv[l, j] + C0v[l][k][j] * mv[i, l] for l in I3) for j in I3] for i in I3] for k in I3]; mu = Gv * mv * Gv; dGv = -mu
low = [[[(dg[j][i][s] + dg[i][j][s] - dg[s][i][j]) / 2 for j in I3] for i in I3] for s in I3]; dlow = [[[(dm[j][i][s] + dm[i][j][s] - dm[s][i][j]) / 2 for j in I3] for i in I3] for s in I3]
ok = []
for k in I3:
    lhs = sum(dGv[i, j] * Gv[k, s] * low[s][i][j] + Gv[i, j] * dGv[k, s] * low[s][i][j] + Gv[i, j] * Gv[k, s] * dlow[s][i][j] for i in I3 for j in I3 for s in I3)
    rhs = -sum(mu[i, j] * C0v[k][i][j] for i in I3 for j in I3) + sum(Gv[k, s] * (sum(Gv[i, j] * Dm[i][j][s] for i in I3 for j in I3) - sum(Gv[i, j] * Dm[s][i][j] for i in I3 for j in I3) / 2) for s in I3); ok.append(sp.simplify(lhs - rhs) == 0)
print(all(ok))
print('4) без хороших имён: плоская метрика, места сдвинуты на xi = eps sin(kx)/k; h ~ eps, средний квадрат разностей ~ (eps k)^2:')
for k in (2, 4): 
    X1 = 2 * np.pi * np.arange(n) / n; J = np.zeros((3, 3, n, n, n)) + E3; J[1, 0] += .05 * np.cos(k * X1)[:, None, None]; g = ei('aixyz,ajxyz->ijxyz', J, J); R, v = curvature(g); print(f'   k = {k}: max|h| = {abs(g - E3).max():.3f}, средний |dh|^2 = {(D(g)**2).sum((0, 1, 2)).mean():.4f}, max|R| = {abs(R).max():.1e}')
