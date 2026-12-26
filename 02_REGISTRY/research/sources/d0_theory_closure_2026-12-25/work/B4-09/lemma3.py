# -*- coding: utf-8 -*-
"""Символьный вывод леммы 3 из B10г: точные тождества в поле рациональных функций, без подстановки чисел. python3 -B lemma3.py [det | line | gen]"""
import itertools, sys, time
import sympy as sp
from sympy.polys.fields import field
R = range(4); EPS = {p: int(sp.LeviCivita(*p)) for p in itertools.permutations(R)}; IJ = ((1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3))
def w_of(B, s, z): return [[[sum((e * s[j] * B[m][l] for (a, d, j, l), e in EPS.items() if (a, d) == (n, q)), z) for q in R] for n in R] for m in R]
def form(t, s, C, g, w, Y):
    """Внутренняя форма, как в B10г check.py: связь со связью и связь с Y."""
    c = [2 * x - 1 for x in C]; v = [[[w[r][p][q] * g[q] for q in R] for p in R] for r in R]
    f = sum(v[r][r][m] * w[q][m][q] - v[q][r][m] * w[r][m][q] for r in R for q in R for m in R)
    return f + sum(2 * c[q] * (v[r][r][q] * Y[q] - v[r][q][q] * Y[r]) - t[r] * s[q] * (v[r][r][r] * Y[q] - v[r][q][r] * Y[r]) for r in R for q in R if r != q) / 2
def det():
    K, *v = field('s0:4,g0:4', sp.QQ); s, g = v[:4], v[4:]; O = K(0); vec = []
    for i, j in IJ: B = [[O] * 4 for _ in R]; B[i][j] = B[j][i] = K(1); vec.append(w_of(B, s, O))
    f = lambda w: -sum(w[q][r][m] * g[m] * w[r][m][q] for r in R for q in R for m in R); add = lambda a, b: [[[a[i][j][k] + b[i][j][k] for k in R] for j in R] for i in R]
    d = [f(w) for w in vec]; H = sp.Matrix(6, 6, lambda i, j: (2 * d[i] if i == j else f(add(vec[i], vec[j])) - d[i] - d[j]).as_expr()); S, G = [x.as_expr() for x in s], [x.as_expr() for x in g]
    adj = sum(S[i]**2 * sp.prod([G[j] for j in R if j != i]) for i in R); print('   det6 + 1024 s0^8 (det g sum s^2/g)^2 =', sp.expand(H.det(method='berkowitz') + 1024 * S[0]**8 * adj**2), flush=True)
def schur(t, g, K, base):
    """Форма на (b, Y): исключаем b и сравниваем с суммой C(7C - 4)/8 g Y^2."""
    O = K(0); s = [2 * x / (1 + x * x) for x in t]; C = [1 / (1 + x * x) for x in t]
    def pt(b, Y):
        B = [[O] * 4 for _ in R]
        for x, (i, j) in zip(b, IJ): B[i][j] = B[j][i] = x
        for a, (i, j) in {1: (2, 3), 2: (3, 1), 3: (1, 2)}.items():
            U = [[O] * 4 for _ in R]; U[i][j], U[j][i] = K(1), K(-1); u = w_of(U, s, O); W = sum((u[q][a][q] for q in R), O); z = -C[a] * Y[a] / (2 * W); B[i][j] += z; B[j][i] -= z
        w = w_of(B, s, O)
        for n in R:
            assert not sum((w[q][n][q] for q in R), O) + C[n] * Y[n] / 2
            for m in R: assert not sum((s[q] * w[m][n][q] for q in R), O)
        return w
    e = lambda i: [K(int(i == j)) for j in range(6)]; Z6, Z4 = [O] * 6, [O] * 4; F = lambda b, Y: form(t, s, C, g, pt(b, Y), Y)
    d = [F(e(i), Z4) for i in range(6)]; H = [[2 * d[i] if i == j else F([x + y for x, y in zip(e(i), e(j))], Z4) - d[i] - d[j] for j in range(6)] for i in range(6)]
    def solve(H, L):
        M = [r[:] + [x] for r, x in zip(H, L)]
        for c in range(6):
            p = next(r for r in range(c, 6) if M[r][c]); M[c], M[p] = M[p], M[c]; v = M[c][c]; M[c] = [x / v for x in M[c]]
            for r in range(6):
                if r != c and M[r][c]: f = M[r][c]; M[r] = [x - f * y for x, y in zip(M[r], M[c])]
        return [r[6] for r in M]
    ok = []; n = len(base); Ys = base + [[x + y for x, y in zip(base[i], base[j])] for i in range(n) for j in range(i)]
    for Y in Ys:                                                                       # значения на Y_i и Y_i + Y_j задают всю квадратичную форму
        f0 = F(Z6, Y); L = [F(e(i), Y) - f0 - d[i] for i in range(6)]; X = solve(H, [-x for x in L]); val = f0 + sum((x * l for x, l in zip(X, L)), O) / 2
        ok.append(not val - sum((C[r] * (7 * C[r] - 4) * g[r] * Y[r]**2 for r in R), O) / 8)
    return ok
def line():
    for sup in (1, 2, 3, 4):
        K, *v = field('t,g0:4', sp.QQ); t = [v[0] if r < sup else K(0) for r in R]; g = v[1:]; base = [[K(int(j == i)) - (K(int(i < sup)) if j == 0 else 0) for j in R] for i in (1, 2, 3)]
        print(f'   линия, ненулевых k_r: {sup}; форма от Y совпала тождественно: {schur(t, g, K, base)}', flush=True)
def gen():
    K, *v = field('t0:4,g0:4', sp.QQ); t, g = v[:4], v[4:]; s = [2 * x / (1 + x * x) for x in t]; C = [1 / (1 + x * x) for x in t]; base = []
    for f in (2, 3): y = [K(0)] * 4; y[f] = K(1); y[1] = -s[f] * (C[f] - C[0]) / (s[1] * (C[1] - C[0])); y[0] = -s[f] * (C[f] - C[1]) / (s[0] * (C[0] - C[1])); base.append(y)
    print('   общий случай, форма от Y совпала тождественно:', schur(t, g, K, base), flush=True)
if __name__ == '__main__':
    for n in sys.argv[1:] or ('det', 'line', 'gen'): t0 = time.time(); globals()[n](); print('   %.0f с' % (time.time() - t0), flush=True)
