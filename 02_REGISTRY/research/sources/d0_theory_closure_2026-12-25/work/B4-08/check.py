#!/usr/bin/env python3
"""B4-08: независимая проверка теорем 1-5 из docs/08. Только стандартная библиотека, точные числа.
Готовые скрипты агента A не используются. Запуск: python3 -B check.py"""
import itertools, random
from fractions import Fraction as F

rnd = random.Random(20261225)
ETA = (1, -1, -1, -1)
D4 = range(4)
PAIRS = list(itertools.combinations(D4, 2))

def rank(rows):
    """Ранг над полем из P элементов; P большое простое. Ранг mod P не больше настоящего."""
    P = (1 << 61) - 1
    piv = {}
    for row in rows:
        r = {i: v % P for i, v in enumerate(row) if v % P}
        while r:
            i = min(r)
            if i not in piv:
                inv = pow(r[i], P-2, P)
                piv[i] = {k: v*inv % P for k, v in r.items()}
                break
            c = r[i]
            for k, v in piv[i].items():
                x = (r.get(k, 0) - c*v) % P
                if x: r[k] = x
                else: r.pop(k, None)
    return len(piv)

def inertia(M):
    """Число плюсов и минусов симметричной матрицы, точное приведение."""
    M = [[F(x) for x in r] for r in M]; plus = minus = 0
    while M:
        n = len(M)
        p = next((i for i in range(n) if M[i][i]), None)
        if p is None:
            q = next(((i, j) for i in range(n) for j in range(n) if M[i][j]), None)
            if q is None: break
            i, j = q
            for k in range(n): M[i][k] += M[j][k]
            for k in range(n): M[k][i] += M[k][j]
            p = i
        d = M[p][p]; plus += d > 0; minus += d < 0
        M = [[M[i][j]-M[i][p]*M[p][j]/d for j in range(n) if j != p] for i in range(n) if i != p]
    return plus, minus

def mul(A, B): return tuple(tuple(sum(a*b for a, b in zip(r, c)) for c in zip(*B)) for r in A)
def det(M):
    s = 0
    for p in itertools.permutations(range(len(M))):
        t = (-1)**sum(p[i] > p[j] for i in range(len(p)) for j in range(i+1, len(p)))
        for i, j in enumerate(p): t *= M[i][j]
        s += t
    return s

# ---------- Теорема 1 ----------
def t1():
    n, rho = 5, 1                                   # пять мест на отрезке, две буквы, все записи допустимы
    X = list(itertools.product((0, 1), repeat=n)); ix = {x: i for i, x in enumerate(X)}
    flip = lambda x, i: x[:i]+(1-x[i],)+x[i+1:]
    cons = []
    for x in X:
        for i in range(n):
            for j in range(n):
                if abs(i-j) > rho:
                    r = [0]*len(X); r[ix[flip(flip(x, i), j)]] += 1; r[ix[flip(x, i)]] -= 1; r[ix[flip(x, j)]] -= 1; r[ix[x]] += 1
                    cons.append(r)
    loc = [[int(x[i:i+rho+1] == w) for x in X] for i in range(n-rho) for w in itertools.product((0, 1), repeat=rho+1)]
    print('1а) все записи допустимы: размерность повторимых счётов', len(X)-rank(cons), ', сумм местных слагаемых', rank(loc))
    n = 8                                           # запрет равных соседей на кольце: не всякая замена допустима
    X = [x for x in itertools.product(range(3), repeat=n) if all(x[i] != x[i-1] for i in range(n))]; S = set(X)
    wind = lambda x: sum(1 if (x[i]-x[i-1]) % 3 == 1 else -1 for i in range(n))//3
    K = {x: wind(x)**2 for x in X}; moves = bad = 0
    for x in X:
        for i in range(n):
            for c in range(3):
                y = x[:i]+(c,)+x[i+1:]
                if c != x[i] and y in S: moves += 1; bad += K[y] != K[x]
    for w in (3, 4):                                # слагаемые на окнах из w соседних мест
        feats = [[int(tuple(x[(i+k) % n] for k in range(w)) == p) for x in X] for i in range(n) for p in itertools.product(range(3), repeat=w)]
        print(f'1б) запрет равных соседей, кольцо {n}: допустимых замен {moves}, изменили K {bad};'
              f' окна по {w}: ранг {rank(feats)}, вместе с K {rank(feats+[[K[x] for x in X]])}')

# ---------- Теорема 2 ----------
def t2():
    bad = total = 0                                 # один адрес, полный перебор разбиений выхода (a, c) на неразличимые классы
    Y = list(itertools.product((0, 1), repeat=2))
    for wrong in (0, 1):
        for lab in itertools.product(range(4), repeat=4):
            L = dict(zip(Y, lab)); truth = lambda y: y[1] if wrong else y[0]
            ok = all(truth(u) == truth(v) for u in Y for v in Y if L[u] == L[v])
            inS = all(L[a, 0] != L[a, 1] for a in (0, 1)); total += 1
            bad += bool(ok and wrong and not inS)
    print('2) все виды доступа на одном адресе:', total, ', нарушений', bad)

# ---------- Теорема 3: исключение связи и начала мерки ----------
def solve(A, b):
    n = len(A); M = [list(map(F, A[i]))+[F(b[i])] for i in range(n)]
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c]), None)
        if p is None: return None
        M[c], M[p] = M[p], M[c]; d = M[c][c]; M[c] = [x/d for x in M[c]]
        for i in range(n):
            if i != c and M[i][c]:
                m = M[i][c]; M[i] = [x-m*y for x, y in zip(M[i], M[c])]
    return [r[-1] for r in M]
def eps(*p): return 0 if len(set(p)) < 4 else (-1)**sum(p[i] > p[j] for i in D4 for j in range(i+1, 4))
def residual(v, holst, axial, cy):
    """L = R(w) + holst*Hol + cy*y.(след кручения) + axial*y.(осевая часть); репер единичный, стационарная точка по 24+4 числам."""
    def om(w):                                      # w[r][пара] -> матрица (омега_r)^a_b из so(1,3)
        O = []
        for r in D4:
            m = [[0]*4 for _ in D4]
            for (a, b), x in zip(PAIRS, w[6*r:6*r+6]): m[a][b] += x*ETA[b]; m[b][a] -= x*ETA[a]
            O.append(m)
        return O
    def L(z):
        O = om(z[:24]); y = z[24:]
        P = [[mul(O[r], O[t]) for t in D4] for r in D4]
        curv = lambda a, b, r, t: (P[r][t][a][b]-P[t][r][a][b])*ETA[b]
        val = sum(curv(r, t, r, t) for r in D4 for t in D4 if r != t)
        if holst: val += F(holst)/2*sum(eps(a, b, r, t)*ETA[a]*ETA[b]*curv(a, b, r, t) for a, b, r, t in itertools.permutations(D4))
        T = lambda a, r, t: O[r][a][t]-O[t][a][r]+v[r]*(a == t)-v[t]*(a == r)
        val += F(cy)*sum(y[t]*ETA[t]*T(r, r, t) for r in D4 for t in D4)
        if axial: val += F(axial)*sum(eps(d, a, r, t)*ETA[a]*y[d]*T(a, r, t) for d, a, r, t in itertools.permutations(D4))/2
        return val
    n = 28; E = lambda *i: [sum(k == j for j in i) for k in range(n)]
    L0 = L([0]*n); Li = [L(E(i)) for i in range(n)]; Q = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(i, n): Q[i][j] = Q[j][i] = L(E(i, j))-Li[i]-Li[j]+L0
    g = [Li[i]-L0-F(Q[i][i], 2) for i in range(n)]
    s = solve(Q, [-x for x in g])
    return None if s is None else L(s)
def t3():
    for v in ((1, 0, 0, 0), (2, 1, -1, 3)):
        q = sum(ETA[i]*v[i]**2 for i in D4)
        print('3) dPhi =', v, ': остаток/|dPhi|^2 при множителе y 1 и 7:', residual(v, 0, 0, 1)/q, residual(v, 0, 0, 7)/q,
              '; с членом Холста 1/2:', residual(v, F(1, 2), 0, 1)/q)

# ---------- Теорема 4 ----------
def minors(e):
    out = {}
    for k, l in PAIRS:
        i, j = [q for q in D4 if q not in (k, l)]
        for c, d in PAIRS:
            a, b = [q for q in D4 if q not in (c, d)]
            out[(k, l), (c, d)] = (-1)**(i+j+a+b)*(e[a][i]*e[b][j]-e[b][i]*e[a][j])
    return out
def act(e, f, al, be):
    w = minors(e); s = F(0)
    for key, x in f.items(): s += w[key]*(F(al-be, 2)*x+F(al+be, 2)*abs(x))
    return s
def lorentz(L, e, f):
    e2 = [[sum(L[a][b]*e[b][i] for b in D4) for i in D4] for a in D4]; f2 = {}
    for kl in PAIRS:
        for c, d in PAIRS: f2[kl, (c, d)] = sum((L[c][a]*L[d][b]-L[c][b]*L[d][a])*f[kl, (a, b)] for a, b in PAIRS)
    return e2, f2
def steps(k, e, f):                                 # первый шаг и k раз второй
    e2 = [[r[0]+k*r[1], r[1], r[2], r[3]] for r in e]; f2 = dict(f)
    for cd in PAIRS:
        for m in (2, 3): f2[(0, m), cd] = f[(0, m), cd]+k*f[(1, m), cd]
    return e2, f2
def t4():
    bad = n = 0; T = 12
    for al, be, ga in itertools.product((-1, 0, 1, 2), repeat=3):
        for x, y in itertools.product(range(-4, 5), repeat=2):
            g = {(0, 0): 0, (1, 0): al, (0, 1): be, (1, 1): ga}
            cnt = sum(g[int(x > c), int(y > c)] for c in range(-T, T)); f = x-y; n += 1
            bad += 2*cnt != (al-be)*f+(al+be-ga)*abs(f)+ga*(x+y+2*T)
    print('4а) счёт с общим порогом и g(1,1)=c: 2*счёт = (a-b)f+(a+b-c)|f|+c(x+y+2T), случаев', n, 'расхождений', bad)
    c, s, ch, sh = F(3, 5), F(4, 5), F(5, 4), F(3, 4)
    rot = [[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]
    boo = [[ch, sh, 0, 0], [sh, ch, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    changes = {'поворот': lambda e, f: lorentz(rot, e, f), 'буст': lambda e, f: lorentz(boo, e, f), 'шаг 1+2': lambda e, f: steps(1, e, f)}
    for name, ch_ in changes.items():
        sg = kink = tot = 0
        for _ in range(40):
            e = [[F(rnd.randint(-9, 9)) for _ in D4] for _ in D4]
            f = {(p, q): F(rnd.randint(-99, 99) or 1) for p in PAIRS for q in PAIRS}
            if det(e) == 0 or 0 in minors(e).values(): continue
            e2, f2 = ch_(e, f); tot += 1
            sg += act(e2, f2, 1, -1) != act(e, f, 1, -1)
            # излом: сдвигаем одно показание так, чтобы новое показание стало нулём, а старые нет
            key = next(k for k in f2 if f2[k] != f[k] and f2[k] != 0)
            for src in f:
                h = dict(f); h[src] += 1; r = ch_(e, h)[1][key]-f2[key]
                if r and f[src]-f2[key]/r != 0: break
            f[src] -= f2[key]/r; t = F(1, 10**9)
            def second(new):
                v = []
                for u in (-t, 0, t):
                    h = dict(f); h[src] += u; E, G = ch_(e, h) if new else (e, h); v.append(act(E, G, 1, 1))
                return v[0]-2*v[1]+v[2]
            assert second(False) == 0
            kink += second(True) != 0
        print(f'4б) {name}: записей {tot}; счёт со знаком изменился {sg}; у суммы модулей появился новый излом {kink}')

# ---------- Теорема 5 ----------
def closure(gens):
    n = len(gens[0]); one = tuple(tuple(int(i == j) for j in range(n)) for i in range(n)); G = [one]; S = {one}
    for x in G:
        for g in gens:
            y = mul(x, g)
            if y not in S: S.add(y); G.append(y)
    return G
def report(name, G, l):
    M = [[l(mul(a, b)) for b in G] for a in G]
    cyc = all(M[i][j] == M[j][i] for i in range(len(G)) for j in range(len(G)))
    vis = any(l(mul(mul(x, y), w)) != l(mul(mul(y, x), w)) for x in G for y in G for w in G)
    p, m = inertia(M); print(f'5) {name}: слов {len(G)}, обмен сторон {cyc}, порядок виден {vis}, показаний {p+m}, знаки {p}+{m}')
def t5():
    tr = lambda A: sum(A[i][i] for i in range(len(A))); e = lambda A: int(all(A[i][j] == (i == j) for i in range(len(A)) for j in range(len(A))))
    S3 = closure([((0, 1), (1, 0)), ((0, -1), (1, -1))]); Dih = closure([((0, 1), (1, 0)), ((0, -1), (1, 0))])
    I = ((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, -1), (0, 0, 1, 0)); J = ((0, 0, -1, 0), (0, 0, 0, 1), (1, 0, 0, 0), (0, -1, 0, 0)); Q8 = closure([I, J])
    for n, G in (('S3', S3), ('D4', Dih), ('Q8', Q8)): report(n+', след', G, tr); report(n+', ответ «слово замкнулось» (1 на единице, иначе 0)', G, e)
    E12, E21 = ((0, 1), (0, 0)), ((0, 0), (1, 0)); report('стирающие буквы E12, E21, след', closure([E12, E21]), tr)
    # бесконечный регистр: слова до длины 4 из целых матриц, ранг таблицы l(uv)
    A, B = ((1, 1), (0, 1)), ((1, 0), (1, 1)); one = ((1, 0), (0, 1)); W = [one]; cur = [one]
    for _ in range(4): cur = [mul(x, g) for x in cur for g in (A, B)]; W += cur
    M = [[tr(mul(a, b)) for b in W] for a in W]; print('5) бесконечный регистр <A,B>, след: слов', len(W), ', показаний', sum(inertia(M)), ', знаки %d+%d' % inertia(M))

if __name__ == '__main__':
    for t in (t1, t2, t3, t4, t5): t()
