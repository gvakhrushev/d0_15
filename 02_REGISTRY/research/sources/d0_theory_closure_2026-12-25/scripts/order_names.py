#!/usr/bin/env python3
"""Имена, порядок которых меняет ответ на противоположный (docs/08, теорема 5).

1) связь B(u,v)=l(uv), обмен сторон l(gh)=l(hg), два порядка при любом продолжении w
   дают l(yxw)=-l(xyw): сколько свободных чисел остаётся и сколько в группе коммутаторов;
2) знаки формы B на именах без учёта знака;
3) от противного: Q8 без обмена сторон; S3, если противоположность требовать только без продолжения."""
import itertools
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
def info(t):
    n = range(len(t)); e = next(i for i in n if all(t[i][j] == j for j in n)); inv = [t[i].index(e) for i in n]
    com = {t[t[i][j]][t[inv[i]][inv[j]]] for i in n for j in n}; cen = [i for i in n if all(t[i][j] == t[j][i] for j in n)]
    return e, com, cen
def solve(t, swap=True, tail=True):
    """Ответы l: при tail противоположность требуется с любым продолжением, иначе только l(коммутатор)=-l(1)."""
    n = range(len(t)); e, com, _ = info(t); rows = set()
    if swap: rows |= {(t[i][j], t[j][i], -1) for i in n for j in n}
    if tail: rows |= {(t[t[i][j]][w], t[t[j][i]][w], 1) for i in n for j in n if t[i][j] != t[j][i] for w in n}
    else: rows |= {(c, e, 1) for c in com if c != e}
    R = []
    for a, b, s in sorted(rows):
        r = [0]*len(t); r[a] += 1; r[b] += s
        if any(r): R.append(r)
    return sp.Matrix(R).nullspace()
def silent(t, l):                                  # имена, которые не меняют ни одного ответа
    n = range(len(t)); return sum(all(l[t[k][g]] == l[g] for g in n) for k in n)

print('1) имён | коммутаторов, не считая единицы | свободных чисел в l')
for name, (G, mul) in groups.items():
    t = table(G, mul); e, com, cen = info(t); k = len(solve(t))
    assert (k > 0) == (len(com) == 2)
    print('  ', name, len(G), len(com)-1, k)

print('2) знаки + и - на именах без учёта знака')
for name in ('D4', 'Q8', 'D4*D4', 'Q8*D4'):
    G, mul = groups[name]; t = table(G, mul); e, com, cen = info(t); z = next(c for c in com if c != e)
    (l,) = solve(t); l = l/l[e]; assert silent(t, l) == 1
    rep = [i for i in range(len(G)) if i < t[z][i]]; B = [[l[t[i][j]] for j in rep] for i in rep]
    assert all(B[i][j] == 0 for i in range(len(rep)) for j in range(len(rep)) if i != j)
    d = [B[i][i] for i in range(len(rep))]; print('  ', name, 'имён', len(rep), ' плюс', d.count(1), ' минус', d.count(-1))

print('3) от противного')
G, mul = groups['Q8']; t = table(G, mul)
print('   Q8 без обмена сторон: свободных чисел', len(solve(t, swap=False)), 'вместо', len(solve(t)))
G, mul = groups['S3']; t = table(G, mul); e, com, _ = info(t); sol = solve(t, tail=False)
l = sum((v*(i+2) for i, v in enumerate(sol)), sp.zeros(len(G), 1))
print('   S3 без продолжения: свободных чисел', len(sol), ', коммутаторов', len(com)-1, ', молчащих имён, кроме единицы', silent(t, l)-1)
