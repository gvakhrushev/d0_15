#!/usr/bin/env python3
"""Имена, у которых виден порядок (docs/08, теорема 5).

Связь двух частей замкнутого слова B(u,v)=l(uv), l(gh)=l(hg), складывается по буквам.
1) для каждого неделимого l: сколько независимых показаний (ранг B), сколько плюсов и минусов, виден ли порядок;
2) случайные l: порядок виден, а независимых показаний меньше четырёх, не бывает;
3) от противного: без обмена сторон у Q8 остаются четыре свободных числа."""
if not __debug__:
    raise SystemExit("Для проверки нужны assert. Запустите без -O и PYTHONOPTIMIZE.")

import itertools
import numpy as np
import sympy as sp

def close(gens, mul):
    S = set(gens); new = list(S)
    while new:
        new = [z for z in {mul(a, b) for a in new for b in gens} if z not in S]; S.update(new)
    return sorted(S)
pm = lambda a, b: tuple(a[i] for i in b)
def perm(n, *cycles):
    p = list(range(n))
    for c in cycles:
        for i, x in enumerate(c): p[x] = c[(i+1) % len(c)]
    return tuple(p)

# Имена вида (знак, вектор F_2^{2m}): x^2 = q(v), xy = (-1)^{omega} yx. eps=+1: D4 и D4*D4..., eps=-1: Q8 и Q8*D4...
def extra(m, eps, center4=False):
    def f(a, b):                                   # коцикл: f(v,v) = показатель квадрата
        s = sum(a[2*i]*b[2*i+1] for i in range(m))
        if eps < 0: s += a[0]*b[0]+a[1]*b[1]
        return s % 2
    if not center4:
        mul = lambda x, y: ((x[0]+y[0]+f(x[1], y[1])) % 2, tuple((a+b) % 2 for a, b in zip(x[1], y[1])))
        G = [(s, v) for s in (0, 1) for v in itertools.product((0, 1), repeat=2*m)]
    else:                                          # центр порядка 4: знак есть квадрат центрального имени
        mul = lambda x, y: ((x[0]+y[0]+2*f(x[1], y[1])) % 4, tuple((a+b) % 2 for a, b in zip(x[1], y[1])))
        G = [(s, v) for s in range(4) for v in itertools.product((0, 1), repeat=2*m)]
    return G, mul

groups = {
    'S3': (close([perm(3, (0, 1)), perm(3, (0, 1, 2))], pm), pm),
    'D5': (close([perm(5, (0, 1, 2, 3, 4)), perm(5, (1, 4), (2, 3))], pm), pm),
    'D6': (close([perm(6, (0, 1, 2, 3, 4, 5)), perm(6, (1, 5), (2, 4))], pm), pm),
    'A4': (close([perm(4, (0, 1, 2)), perm(4, (0, 1), (2, 3))], pm), pm),
    'S4': (close([perm(4, (0, 1)), perm(4, (0, 1, 2, 3))], pm), pm),
    'D8': (close([perm(8, tuple(range(8))), perm(8, (1, 7), (2, 6), (3, 5))], pm), pm),
    'D4': extra(1, 1), 'Q8': extra(1, -1), 'D4 и центр 4': extra(1, 1, True),
    'D4*D4': extra(2, 1), 'Q8*D4': extra(2, -1),
}
def table(G, mul):
    ix = {g: i for i, g in enumerate(G)}; return [[ix[mul(a, b)] for b in G] for a in G]
def irreducible(t, rng):
    """Вещественные неделимые l: коэффициенты минимальных центральных проекторов групповой алгебры."""
    N = len(t); n = range(N); e = next(i for i in n if all(t[i][j] == j for j in n)); inv = [t[i].index(e) for i in n]
    cls = {frozenset(t[t[inv[x]][g]][x] for x in n) for g in n}; M = np.zeros((N, N))
    for c in sorted(cls, key=sorted):               # c и обратный класс с одним весом: сопряжённые пары не расходятся
        r = rng.normal()
        for g in c:
            for k in (g, inv[g]):
                for x in n: M[t[k][x], x] += r
    w, V = np.linalg.eigh((M+M.T)/2); out = []; i = 0
    while i < N:
        j = i
        while j < N and abs(w[j]-w[i]) < 1e-8: j += 1
        P = V[:, i:j]@V[:, i:j].T; out.append(np.array([P[inv[g], e] for g in n])); i = j
    return out
def look(t, l):
    n = range(len(t)); B = np.array([[l[t[i][j]] for j in n] for i in n]); w = np.linalg.eigvalsh(B)
    seen = any(abs(l[t[t[i][j]][k]]-l[t[t[j][i]][k]]) > 1e-9 for i in n for j in n for k in n)
    return int((w > 1e-9).sum()), int((w < -1e-9).sum()), seen

rng = np.random.default_rng(2); every = {}
print('1) группа, имён | неделимые l, при которых порядок виден: показаний = плюсов + минусов')
for name, (G, mul) in groups.items():
    t = table(G, mul); every[name] = (t, irreducible(t, rng)); rows = []
    for l in every[name][1]:
        p, m, seen = look(t, l); assert seen == (p+m >= 4)
        if seen: rows.append('%d = %d + %d' % (p+m, p, m))
    print('  ', name, len(G), '|', ', '.join(sorted(rows)))

low = 0; tried = 0
for name, (t, ls) in every.items():
    if len(t) > 16: continue
    for _ in range(40):
        l = sum(rng.normal()*(rng.random() < .5)*x for x in ls)
        if np.ndim(l) == 0: continue
        p, m, seen = look(t, l); tried += 1; low += seen and p+m < 4
print('2) случайных l', tried, ', порядок виден при ранге меньше четырёх:', low)

G, mul = groups['Q8']; t = table(G, mul); n = range(8)
z = next(t[t[a][b]].index(t[b][a]) for a in n for b in n if t[a][b] != t[b][a])
def free(swap):
    R = [[(k == t[z][g])+(k == g) for k in n] for g in n]
    if swap: R += [[(k == t[a][b])-(k == t[b][a]) for k in n] for a in n for b in n]
    return len(sp.Matrix(R).nullspace())
print('3) Q8, ответ меняет знак вместе с именем: свободных чисел', free(True), ', без обмена сторон', free(False))
