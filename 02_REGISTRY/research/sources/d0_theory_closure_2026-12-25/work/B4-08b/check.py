#!/usr/bin/env python3
"""B4-08б: теорема 6 из docs/08. Стандартная библиотека, точные числа. Запуск: python3 -B check.py"""
import itertools, sys
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'B4-08'))
from check import inertia, mul                       # свой код из B4-08

def order_part(M, words, l3):
    """Знаки формы на оболочке коммутаторов плюс её произведения: часть показаний, влияющая на порядок.
    Коммутаторный идеал натянут на x[u,v]; матрица Грама формы l на нём."""
    n = len(words)
    vec = set()
    for x, u, v in itertools.product(range(n), repeat=3):
        a, b = l3(x, u, v), l3(x, v, u)
        if a != b: vec.add((min(a, b), max(a, b)))
    vec = sorted(vec)
    piv, basis = {}, []                               # независимые разности слов a-b: остовный лес
    par = list(range(n))
    def find(a):
        while par[a] != a: a = par[a]
        return a
    for a, b in vec:
        if find(a) != find(b): par[find(a)] = find(b); basis.append((a, b))
    G = [[M[a][c]-M[a][d]-M[b][c]+M[b][d] for c, d in basis] for a, b in basis]
    return inertia(G)
def group(name, gens):
    comp = lambda p, q: tuple(p[i] for i in q)
    e = tuple(range(len(gens[0]))); G = [e]; ix = {e: 0}
    for x in G:
        for g in gens:
            y = comp(x, g)
            if y not in ix: ix[y] = len(G); G.append(y)
    m = lambda i, j: ix[comp(G[i], G[j])]
    M = [[int(m(i, j) == 0) for j in range(len(G))] for i in range(len(G))]
    print(f'1) {name}: ответ «замкнулось / нет», значений', len({x for r in M for x in r}),
          ', всех показаний %d (%d+%d)' % (sum(inertia(M)), *inertia(M)),
          ', влияют на порядок %d (%d+%d)' % ((lambda s: (sum(s), *s))(order_part(M, G, lambda x, u, v: m(m(x, u), v)))))
group('S3', [(1, 0, 2), (1, 2, 0)])
group('A4', [(1, 2, 0, 3), (1, 0, 3, 2)])
group('S4', [(1, 0, 2, 3), (1, 2, 3, 0)])

E = [tuple(tuple(int((i, j) == (a, b)) for j in range(2)) for i in range(2)) for a in range(2) for b in range(2)]
tr = lambda A: A[0][0]+A[1][1]
print('2) двузначная буква, вещественный вес: показаний %d, знаки %d+%d' % ((lambda s: (sum(s), *s))(inertia([[tr(mul(a, b)) for b in E] for a in E]))))
C = [(a, k) for a in E for k in (0, 1)]               # a * i^k
def re(a, b):
    k = a[1]+b[1]; return tr(mul(a[0], b[0]))*(1, 0, -1)[k]
print('   двузначная буква, комплексный вес: показаний %d, знаки %d+%d' % ((lambda s: (sum(s), *s))(inertia([[re(a, b) for b in C] for a in C]))))
