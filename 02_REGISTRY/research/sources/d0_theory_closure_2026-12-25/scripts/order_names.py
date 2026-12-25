#!/usr/bin/env python3
"""Имена, порядок которых читается знаком (docs/08, теорема 5).

1) знак s с s(xy)=-s(yx)!=0 при xy!=yx существует ровно тогда, когда коммутатор один;
2) связь B(u,v)=l(uv), не зависящая от разбиения слова и меняющая знак вместе с именем:
   сколько свободных чисел и какие знаки на диагонали."""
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
def signed(t):
    n = range(len(t)); adj = {i: set() for i in n}; col = {}
    for i in n:
        for j in n:
            a, b = t[i][j], t[j][i]
            if a != b: adj[a].add(b); adj[b].add(a)
    for r in n:
        if r in col: continue
        col[r] = 1; st = [r]
        while st:
            a = st.pop()
            for b in adj[a]:
                if b not in col: col[b] = -col[a]; st.append(b)
                elif col[b] == col[a]: return False
    return True
print('1) имён | коммутаторов, не считая единицы | знак порядка возможен')
for name, (G, mul) in groups.items():
    t = table(G, mul); e, com, cen = info(t); ok = signed(t)
    assert ok == (len(com) == 2)
    print('  ', name, len(G), len(com)-1, 'да' if ok else 'нет')

print('2) связь B(u,v)=l(uv): свободных чисел, знаки + и - на именах без учёта знака')
for name in ('D4', 'Q8', 'D4 и центр 4', 'D4*D4', 'Q8*D4'):
    G, mul = groups[name]; t = table(G, mul); e, com, cen = info(t); z = next(c for c in com if c != e); n = len(G)
    # l(zg)=-l(g), l(gh)=l(hg)
    rows = {(t[i][j], t[j][i], -1) for i in range(n) for j in range(n)} | {(i, t[z][i], 1) for i in range(n)}
    R = []
    for a, b, s in rows:
        r = [0]*n; r[a] += 1; r[b] += s
        if any(r): R.append(r)
    null = sp.Matrix(R).nullspace()
    if len(null) > 1: print('  ', name, 'свободных чисел', len(null)); continue
    l = null[0]/null[0][e]; rep = [i for i in range(n) if i < t[z][i]]
    B = [[l[t[i][j]] for j in rep] for i in rep]
    assert all(B[i][j] == 0 for i in range(len(rep)) for j in range(len(rep)) if i != j)
    d = [B[i][i] for i in range(len(rep))]; print('  ', name, 'свободных чисел 1, имён', len(rep), ' плюс', d.count(1), ' минус', d.count(-1))
