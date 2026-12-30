#!/usr/bin/env python3
"""Какой вопрос о двух доставках можно задать на одной букве (docs/08, теорема 4).

1) все ответы g(a,b) по одной букве каждой доставки, которые равны нулю при a=b: точный счёт по порогам;
2) сумма модулей меняется при повороте и бусте местной рамки, определитель нет;
3) то же для показаний вдоль осей сетки: одна и та же плоская волна, сетка повёрнута в плоскости 2-3;
4) одна и та же запись, шаги сложены в другие четыре шага: в пределе счёт со знаком не меняется, сумма модулей меняется;
5) вопрос по двум буквам может не зависеть от рамки: нужен отдельный довод."""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import itertools, random
from fractions import Fraction as F
import sympy as sp

rnd = random.Random(5); eta = sp.diag(1, -1, -1, -1)

# 1) Доставка даёт целое x, буква с порогом c есть [x>c]. Счёт по всем порогам.
T = 40; bad = 0; n = 0
for al, be in itertools.product((-1, 0, 1), repeat=2):
    g = {(0, 0): 0, (1, 1): 0, (1, 0): al, (0, 1): be}
    for _ in range(300):
        x, y = rnd.randint(-T, T), rnd.randint(-T, T)
        cnt = sum(g[int(x > c), int(y > c)] for c in range(-T, T)); f = x - y
        bad += 2*cnt != (al-be)*f + (al+be)*abs(f); n += 1
print('1) счёт = (a-b)/2 f + (a+b)/2 |f|: проверено', n, 'расхождений', bad)

# 2) Столбец разности двух доставок и три остальных столбца. Адрес = порог в одной строке на столбец.
def perm_sum(M, signed):
    s = 0
    for p in itertools.permutations(range(4)):
        t = sp.prod([M[p[j], j] for j in range(4)])
        s += sp.LeviCivita(*p)*t if signed else abs(t)
    return s
c, s = sp.Rational(3, 5), sp.Rational(4, 5); ch, sh = sp.Rational(5, 4), sp.Rational(3, 4)
rot = sp.eye(4); rot[1, 1] = rot[2, 2] = c; rot[1, 2] = -s; rot[2, 1] = s
boost = sp.eye(4); boost[0, 0] = boost[1, 1] = ch; boost[0, 1] = boost[1, 0] = sh
assert rot.T*eta*rot == eta and boost.T*eta*boost == eta
M = sp.Matrix([[2, 0, 1, 0], [1, 1, 0, -1], [-1, 2, 1, 0], [3, 0, -1, 1]])
for name, L in (('исходная рамка', sp.eye(4)), ('поворот', rot), ('буст', boost), ('поворот и буст', rot*boost)):
    print('2)', name, ': со знаком', perm_sum(L*M, True), ' сумма модулей', perm_sum(L*M, False))

# 3) Плоская вакуумная волна R_{uiuj}=H_ij, u=x0-x1, в плоском репере. Показание одной плоскости: P_rt=R_rt^{rt}.
def planes(H):
    k = [1, -1, 0, 0]
    def R(a, b, c_, d):                       # R_abcd = k_[a H_b][d k_c] с четырьмя знаками
        h = lambda i, j: H.get((i, j), 0)
        return k[a]*h(b, d)*k[c_] - k[b]*h(a, d)*k[c_] - k[a]*h(b, c_)*k[d] + k[b]*h(a, c_)*k[d]
    ric = [[sum(eta[a, a]*R(a, i, a, j) for a in range(4)) for j in range(4)] for i in range(4)]
    assert not any(any(r) for r in ric)
    return [eta[r, r]*eta[t, t]*R(r, t, r, t) for r, t in itertools.combinations(range(4), 2)]
for name, C, S in (('0', 1, 0), ('с tg = 1/2', F(3, 5), F(4, 5)), ('45 градусов', 0, 1)):
    H = {(2, 2): C, (3, 3): -C, (2, 3): S, (3, 2): S}; P = planes(H)
    print('3) поворот сетки', name, ': сумма со знаком', sum(P), ' сумма модулей', sum(map(abs, P)))

# 4) Запись на сетке с шагом h: столбцы e_i и связи U_i. Второй читатель складывает шаги той же записи
#    в новый набор: вместо первого шага берёт первый и k раз второй (определитель 1, обратимо в целых числах).
import numpy as np
from scipy.linalg import expm
r = np.random.default_rng(3); g = np.diag([1., -1, -1, -1])
def lor(m): a = m-m.T; return g@a                   # алгебра Лоренца
E0, E1 = np.eye(4)+.2*r.normal(size=(4, 4)), .3*r.normal(size=(4, 4, 4))
W0 = [lor(.3*r.normal(size=(4, 4))) for _ in range(4)]; W1 = [[lor(.4*r.normal(size=(4, 4))) for _ in range(4)] for _ in range(4)]
frame = lambda x: E0+np.tensordot(x, E1, 1)         # строка a, столбец i
def link(x, i, h):
    m = x.copy(); m[i] += h/2; return expm(h*(W0[i]+sum(m[j]*W1[i][j] for j in range(4))))
def step(x, path, h):                               # составной шаг: столбец и связь
    U = np.eye(4); v = np.zeros(4); x = x.copy()
    for i in path: v = v+U@frame(x)[:, i]; U = U@link(x, i, h); x[i] += h
    return v, U, x
def count(paths, h):
    x = np.zeros(4); S = [step(x, p, h) for p in paths]; sg = md = 0
    for k, l in itertools.combinations(range(4), 2):
        A = S[k][1]@step(S[k][2], paths[l], h)[1]; B = S[l][1]@step(S[l][2], paths[k], h)[1]
        P = (A-B)@np.linalg.inv(B)@g/h**2; P = (P-P.T)/2   # разность двух порядков
        i, j = [q for q in range(4) if q not in (k, l)]
        for c, d in itertools.combinations(range(4), 2):
            a, b = [q for q in range(4) if q not in (c, d)]; f = P[c, d]*(-1)**(i+j+a+b)
            w = S[i][0][a]*S[j][0][b]-S[i][0][b]*S[j][0][a]
            sg += w*f; md += abs(w*f)
    return sg, md
base = [(0,), (1,), (2,), (3,)]
for k in (1, 2, 3):
    new = [(0,)+(1,)*k]+base[1:]; out = []
    for n in (16, 64, 256, 1024):
        a, b = count(base, 1/n), count(new, 1/n); out.append((abs(b[0]/a[0]-1), abs(b[1]/a[1]-1)))
    print('4) первый шаг и', k, 'раз второй, n = 16, 64, 256, 1024: сдвиг счёта со знаком', *['%.4f' % o[0] for o in out],
          '; суммы модулей', *['%.4f' % o[1] for o in out])

# 5) Два адреса: свёртка двух разностей. Не зависит от рамки, но ведёт к квадрату кривизны.
v = M[:, 0]
print('5) v.eta.v до и после:', (v.T*eta*v)[0], ((rot*boost*v).T*eta*(rot*boost*v))[0])
