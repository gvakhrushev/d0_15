#!/usr/bin/env python3
"""B17. Любой вопрос по одной букве от каждой доставки сводится к вопросу о порядке. Точный счёт в целых числах.
Стандартная библиотека, около секунды. Запуск: python3 -B check.py"""
import random
from fractions import Fraction as F
from itertools import permutations, product
rng = random.Random(17); R4 = range(4)
def sign(p): return (-1)**sum(p[i] > p[j] for i in R4 for j in range(i+1, 4))
EPS = {p: sign(p) for p in permutations(R4)}
def mul(A, B): return [[sum(A[i][k]*B[k][j] for k in R4) for j in R4] for i in R4]
def mat(m): return [[rng.randint(-m, m) for _ in R4] for _ in R4]
def shear():              # целая обратимая матрица и её обратная
    i, j = rng.sample(R4, 2); k = rng.choice((-1, 1)); A, B = ([[int(p == q) for q in R4] for p in R4] for _ in 'ab'); A[i][j], B[i][j] = k, -k; return A, B
def common(g, x, y, M):   # один порог k на обе буквы, все k по разу
    return F(sum(g[x > k, y > k] for k in range(-M, M)))
def separate(g, x, y, M): # два независимых порога; делим на 2M
    a, b = x+M, y+M; return F(g[1, 1]*a*b+g[1, 0]*a*(2*M-b)+g[0, 1]*(2*M-a)*b+g[0, 0]*(2*M-a)*(2*M-b), 2*M)
def count(e, D, g, M, G, pairs=None, even=False):
    """D[r,t] = V_w из (Ск23): столбцы Z после обхода петли w = (r, t). D[t,r] = V для обратного обхода. Вес J: определитель на старых столбцах."""
    s = F(0)
    for (r, t, p, q), z in EPS.items():
        if pairs and (r, t) not in pairs: continue
        for (a, b, c, d), w in EPS.items():
            J = z*w*e[c][p]*e[d][q]; J = abs(J) if even else J
            if J: s += J*G(g, D[r, t][a][b], D[t, r][a][b], M)
    return s
def question(v): return dict(zip([(0, 0), (0, 1), (1, 0), (1, 1)], v))
ORDER = question((0, -1, 1, 0)); bad = n = 0
for _ in range(6):
    e = mat(2); Z = mat(1); U = {(r, w): shear() for r in R4 for w in range(5)}  # ребро r из места 0 и из места w = 1+t
    path = {(r, t): (mul(U[r, 0][0], U[t, 1+r][0]), mul(U[t, 1+r][1], U[r, 0][1])) for r in R4 for t in R4}
    D = {(r, t): mul(mul(path[r, t][0], path[t, r][1]), Z) for r in R4 for t in R4}  # H = G G'^-1, возврат в место 0
    M = 1+max(abs(v) for A in D.values() for row in A for v in row); qs = [question(v) for v in product((0, 1), repeat=4)]+[question([rng.randint(-5, 5) for _ in R4]) for _ in range(4)]
    base = count(e, D, ORDER, M, common)/2; exact = sum(z*w*e[c][p]*e[d][q]*(D[r, t][a][b]-D[t, r][a][b]) for (r, t, p, q), z in EPS.items() for (a, b, c, d), w in EPS.items())
    bad += 2*base != exact
    for g in qs:
        for G in (common, separate): n += 1; bad += count(e, D, g, M, G) != (g[1, 0]-g[0, 1])*base
print(f'1) любой ответ g(a, b), общий и раздельный пороги: случаев {n}, отличий от (g10 - g01)/2 * счёт порядка: {bad}')
half = [(r, t) for r in R4 for t in R4 if r < t]; flip = [(t, r) for r, t in half]
for name, g in (('совпали ли', question((1, 0, 0, 1))), ('обе ли единицы', question((0, 0, 0, 1))), ('какая первая', ORDER)):
    print(f'2) {name}: пары r<t {count(e, D, g, M, common, half)}, те же пары с обратной нумерацией {count(e, D, g, M, common, flip)}, вместе {count(e, D, g, M, common)}')
print('3) контроль, вес без знака (имя шага не подтверждено): вопрос "совпали ли" даёт', count(e, D, question((1, 0, 0, 1)), M, common, even=True), 'вместо нуля')
