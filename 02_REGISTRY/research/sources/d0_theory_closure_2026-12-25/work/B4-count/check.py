#!/usr/bin/env python3
"""Формулы счёта контракта: (Ск18-20), (Ск23а-24), (Ск35), постоянная (Ск43ч) и округление (Ск38).
Счёт - прямой перебор имён Q8. Округление - точные дроби при n = 4, 16, 64, M = n^6, T = n^12*sqrt(n).
Только стандартная библиотека. Запуск: python3 -B check.py"""
import itertools, math, random, sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as F
from pathlib import Path
# ---- Q8: имя = (знак, ось), оси 0..3 = 1, j, k, i, причём jk = i
MUL = {}
for a in range(4):
    for b in range(4):
        if a == 0: MUL[a, b] = (1, b)
        elif b == 0: MUL[a, b] = (1, a)
        elif a == b: MUL[a, b] = (-1, 0)
        else: MUL[a, b] = ((1 if (b-a) % 3 == 1 else -1), 6-a-b)
def m(x, y): s, c = MUL[x[1], y[1]]; return x[0]*y[0]*s, c
def inv(x): return x if x[1] == 0 else (-x[0], x[1])
Q8 = [(s, a) for s in (1, -1) for a in range(4)]
def det(M):
    return sum(math.prod(M[i][p[i]] for i in range(4))*(-1)**sum(p[i] > p[j] for i in range(4) for j in range(i+1, 4)) for p in itertools.permutations(range(4)))
def fname(A, C, D):
    a, b = m(m(C, inv(A)), D), m(m(D, inv(A)), C); return a if a != b else 0
def counts():
    assert all(m(m(x, y), z) == m(x, m(y, z)) for x in Q8 for y in Q8 for z in Q8)
    names = [0]+Q8
    bad = sum(sum((b ^ (c == d) ^ (c == f)) != b for c in names) != 2*(d != f) for d in names for f in names for b in (0, 1))
    print('1) (Ск18): пар (d, f) с неверным числом исправлений', bad)
    # (Ск19): K_0 = J x I, K_r = M x L_{q_r}, M = X или D (Кв5-7); память (сторона, имя) со знаком, 16 имён
    M2 = {'J': lambda a: (1, 1) if a == 0 else (-1, 0), 'X': lambda a: (1, 1-a), 'D': lambda a: (1 if a == 0 else -1, a)}; bad = seen = 0
    for var in 'XD':
        def K(r, st):
            a, g = st; e, a1 = M2['J' if r == 0 else var](a); g = m((1, r), g); return a1, (e*g[0], g[1])
        def run(word, st):
            for r in reversed(word): st = K(r, st)
            return st
        neg = lambda st: (st[0], (-st[1][0], st[1][1]))
        for st in itertools.product((0, 1), Q8):
            for r in range(4):
                bad += run((r, r), st) != neg(st)
                for t in range(4):
                    if t == r: continue
                    bad += run((r, t), st) != neg(run((t, r), st)); bad += run((r, t, r), st) != run((t,), st); bad += run((r, t, t), st) != neg(run((r,), st))
                    for i in range(4):                    # меняется ли прочитанное имя при обмене r, t вокруг старого i
                        changed = run((r, t, i), st) != run((i, r, t), st); seen += 1; bad += changed != (i in (r, t))
    print(f'2) (Ск19) на операторах (Кв5-7), случаев {seen}: нарушений условия изменения и знаков', bad)
    rnd = random.Random(7); L = 2; bad = grp = 0; N = 6
    for _ in range(N):
        s = [[[rnd.choice((1, -1)) for _ in range(L)] for _ in range(4)] for _ in range(4)]    # место A,C,D,B; ось; порог
        Lam = [[sum(s[p][ax]) for p in range(4)] for ax in range(4)]
        same = zero = tot = a1 = f1 = 0
        for ax in itertools.product(range(4), repeat=4):
            for k in itertools.product(range(L), repeat=4):
                A, C, D, B = [(s[p][ax[p]][k[p]], ax[p]) for p in range(4)]; tot += 1
                f = fname(A, C, D); same += f == B; zero += f == 0
                for g in Q8:                                  # общее начало: все имена умножены справа на g
                    fg, dg = (m(f, g) if f else 0), m(B, g)
                    if fg == (1, 0) and dg[1] == 0: f1 += 1; a1 += dg != fg
        bad += same*2 != 24*L**4+det(Lam); bad += zero != 160*L**4; bad += 2*(tot-same) != 488*L**4-det(Lam)
        # группа c=f=1, d=+-1: число входов и доля ошибок
        grp += f1 != 24*L**4; grp += 2*a1 != f1-det(Lam)
    print(f'3) (Ск23а-24), перебор {tot} адресов, {N} случайных таблиц знаков: нарушений', bad)
    print('4) группа c=f=1, d=+-1 по восьми началам: входов 24 L^4, ошибок (24 L^4 - det)/2, нарушений', grp)
    bad = 0; T = 5; Lth = 16*T
    for _ in range(2000):
        v = F(rnd.randint(-7*97, 7*97), 97)
        bad += sum(1 if k-F(Lth, 2)+F(1, 2) <= T*v else -1 for k in range(Lth)) != 2*math.floor(T*v+F(1, 2))
    print('5) пороги: разность численностей = 2*floor(Tv+1/2), нарушений', bad)
    # постоянная (Ск43ч). На одно начало: входов группы 24 L^4/8 = 3 L^4; сумма по 2 меркам, 12 парам (r,t), 4 знакам, 2 углам i
    per = 2*12*4*2*3                                          # L*G = per * L^4 * N_D*q*D2
    G = F(per)*16**3                                          # G / (N_D q D2 T^3)
    c = 16*G/(32*2**4)                                        # |dW|/(h^4/M) = |dK| h^2 M n^4/(32 q D2 (2T)^4)
    print('6) постоянная в границе N_D n^8/T:', c, ', в (Ск43ч) стоит 73728')

# ---- округление
ETA = (1, -1, -1, -1)
def add(*v): return tuple(map(sum, zip(*v)))
def unit(r, s=1): return tuple(s*(i == r) for i in range(4))
def mm(A, B): return [[sum(a*b for a, b in zip(r, c)) for c in zip(*B)] for r in A]
def minv(A):
    n = len(A); M = [list(map(F, A[i]))+[F(i == j) for j in range(n)] for i in range(n)]
    for c in range(n):
        p = next(i for i in range(c, n) if M[i][c]); M[c], M[p] = M[p], M[c]; d = M[c][c]; M[c] = [x/d for x in M[c]]
        for i in range(n):
            if i != c and M[i][c]: q = M[i][c]; M[i] = [x-q*y for x, y in zip(M[i], M[c])]
    return [r[n:] for r in M]
def fields(n, M):
    """Гладкая запись общего вида, округлённая до 1/M; l = exp(Phi) тоже хранится дробью."""
    rnd = random.Random(3); c = lambda: rnd.uniform(-.25, .25)
    E = [[(c(), [c() for _ in range(4)], c()) for _ in range(4)] for _ in range(4)]; P = [c() for _ in range(4)]
    Y = [(c(), [c() for _ in range(4)]) for _ in range(4)]; W = {(r, a, b): (c(), [c() for _ in range(4)]) for r in range(4) for a in range(4) for b in range(a+1, 4)}
    q = lambda x: F(round(x*M), M); dot = lambda v, X: sum(a*b for a, b in zip(v, X)); memo = {}
    def get(kind, x, r=0):
        k = (kind, x, r)
        if k in memo: return memo[k]
        X = [v/n for v in x]
        if kind == 'e': v = [[q((a == b)+E[a][b][0]+dot(E[a][b][1], X)+E[a][b][2]*math.sin(X[a]+X[b])) for b in range(4)] for a in range(4)]
        elif kind == 'l': v = q(math.exp(dot(P, X)))
        elif kind == 'y': v = [q(Y[a][0]+dot(Y[a][1], X)) for a in range(4)]
        else:
            X[r] += .5/n; v = [[F(0)]*4 for _ in range(4)]
            for a in range(4):
                for b in range(a+1, 4): z = q((W[r, a, b][0]+dot(W[r, a, b][1], X))/n); v[a][b] = z*ETA[b]; v[b][a] = -z*ETA[a]
        memo[k] = v; return v
    return get
def bump(v, key, d):
    if key[0] == 'l': return v+d
    if key[0] == 'y': w = list(v); w[key[3][0]] += d; return w
    a, b = key[3]; w = [list(r) for r in v]
    if key[0] == 'e': w[a][b] += d
    else: w[a][b] += d*ETA[b]; w[b][a] -= d*ETA[a]
    return w
def touched(key):
    """Петли (x, r, s, t, u), где читается изменяемое показание."""
    out = []; x0 = key[1]
    for r, t in itertools.permutations(range(4), 2):
        for s, u in itertools.product((1, -1), repeat=2):
            i, j = unit(r, s), unit(t, u); cand = {x0, *(add(x0, tuple(-a for a in w)) for w in (i, j, add(i, j)))}
            if key[0] == 'K': y0 = add(x0, unit(key[2])); cand |= {add(c, unit(key[2])) for c in cand}
            for x in cand:
                nodes = [x, add(x, i), add(x, j), add(x, i, j)]
                edges = {(min(a, b), d) for a, b, d in ((nodes[0], nodes[1], r), (nodes[1], nodes[3], t), (nodes[0], nodes[2], t), (nodes[2], nodes[3], r))}
                if key[0] == 'y' and x != x0: continue
                if (x0, key[2]) in edges if key[0] == 'K' else x0 in nodes: out.append((x, r, s, t, u))
    return out
def total(get, n, T, loops):
    """Сумма L_h по петлям: точная и с пороговым округлением показаний V."""
    h = F(1, n); ex = ro = F(0); I = [[F(i == j) for j in range(4)] for i in range(4)]; memo = {}
    def step(x, r, sg):
        if (x, r, sg) in memo: return memo[x, r, sg]
        z = add(x, unit(r, sg)); K = get('K', x if sg > 0 else z, r)
        R = mm(minv([[I[a][b]-sg*K[a][b]/2 for b in range(4)] for a in range(4)]), [[I[a][b]+sg*K[a][b]/2 for b in range(4)] for a in range(4)])
        c = get('l', z)/get('l', x); B = [[c*v for v in row] for row in R]; ex_, ez = get('e', x), get('e', z)
        G = [B[a]+[sg*h*(ex_[a][r]+sum(B[a][b]*ez[b][r] for b in range(4)))/2] for a in range(4)]+[[F(0)]*4+[F(1)]]
        memo[x, r, sg] = G, z; return memo[x, r, sg]
    for x, r, s, t, u in loops:
        g1, a = step(x, r, s); g2, _ = step(a, t, u); k1, b = step(x, t, u); k2, _ = step(b, r, s)
        e = get('e', x); bi = minv(e); y = get('y', x)
        H = mm(mm(g1, g2), minv(mm(k1, k2)))
        Z = [[ETA[a]*bi[j][a] for j in range(4)] for a in range(4)]+[[sum(y[a]*bi[j][a] for a in range(4)) for j in range(4)]]
        V = [[sum(H[a][c]*Z[c][j] for c in range(5)) for j in (r, t)] for a in range(4)]; d = det(e)
        f = lambda V: s*u*d*(sum(bi[r][a]*V[a][1] for a in range(4))-sum(bi[t][a]*V[a][0] for a in range(4)))/(32*h*h)
        ex += f(V); ro += f([[F(math.floor(T*v+F(1, 2)), T) for v in row] for row in V])
    return ex, ro
def rounding(a):
    n, key = a; M = n**6; T = n**12*math.isqrt(n); get = fields(n, M); loops = touched(key)
    def moved(d): return lambda kind, x, r=0: bump(get(kind, x, r), key, d) if (kind, x, r) == key[:3] else get(kind, x, r)
    e0, r0 = total(get, n, T, loops); d = F(1, M); e1, r1 = total(moved(d), n, T, loops)
    sm = F(1, 10**40); e2, _ = total(moved(sm), n, T, loops)               # производная точным малым шагом
    der = (e2-e0)/sm; return n, key[0], len(loops), float(der), float(abs((e1-e0)/d-der)), float(abs((r1-r0)/d-(e1-e0)/d))
if __name__ == '__main__':
    counts(); O = (0,)*4
    keys = [('e', O, 0, (1, 2)), ('l', O, 0, ()), ('y', O, 0, (1,)), ('K', O, 2, (0, 1))]
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(rounding, [(n, k) for n in (4, 16, 64) for k in keys]))
    print('7) (Ск38): отклик на смену одной буквы, отличие от производной')
    for n, k, N, der, sec, thr in res:
        print(f'   n = {n:2}, {k}: петель {N}, производная {der:+.4f}, секущая {sec:.1e}, пороги {thr:.1e}, сумма*n^4 {(sec+thr)*n**4:.2f}')
