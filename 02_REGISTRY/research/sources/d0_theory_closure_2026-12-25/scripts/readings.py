#!/usr/bin/env python3
"""Сколько показаний видит вопрос о порядке (docs/08, теоремы 5 и 6).

1) ответ «слово замкнулось» на разных группах: все показания и те, от которых зависит порядок;
2) одна буква из q значений: действия на неё, сколько показаний при видимом порядке;
3) одна двузначная буква без знаков (перестановки и стирания): порядок в ответе не виден;
4) уравнения при N показаниях: остаток после исключения связи и начала мерки."""
import itertools
import numpy as np

def close(gens):
    S = {g.tobytes(): g for g in gens}; new = list(S.values())
    while new:
        new = [p for p in (a@b for a in new for b in gens) if S.setdefault(p.tobytes(), p) is p]
    return list(S.values())
def basis(vs):                                      # независимые строки
    B = []; R = np.zeros((0, len(vs[0])))
    for v in vs:
        w = v-R.T@(R@v); w = w-R.T@(R@w)
        if np.linalg.norm(w) > 1e-7: R = np.vstack([R, w/np.linalg.norm(w)]); B.append(v)
    return B
def signs(M):
    w = np.linalg.eigvalsh((M+M.T)/2); return int((w > 1e-7).sum()), int((w < -1e-7).sum())

def P(n, *cyc):
    M = np.eye(n, dtype=int); q = list(range(n))
    for c in cyc:
        for i, x in enumerate(c): q[x] = c[(i+1) % len(c)]
    return M[:, q].copy()
i4 = np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]]); j4 = np.array([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]])
groups = {'S3': [P(3, (0, 1)), P(3, (0, 1, 2))], 'D4': [P(4, (0, 1, 2, 3)), P(4, (1, 3))], 'Q8': [i4, j4],
          'D5': [P(5, (0, 1, 2, 3, 4)), P(5, (1, 4), (2, 3))], 'A4': [P(4, (0, 1, 2)), P(4, (0, 1), (2, 3))], 'S4': [P(4, (0, 1)), P(4, (0, 1, 2, 3))]}
print('1) «слово замкнулось»: группа, имён | все показания, плюс и минус | влияют на порядок, плюс и минус')
for name, gen in groups.items():
    G = close(gen); n = len(G); ix = {g.tobytes(): k for k, g in enumerate(G)}
    t = np.array([[ix[(a@b).tobytes()] for b in G] for a in G]); e = next(k for k in range(n) if all(t[k] == np.arange(n)))
    B = (t == e).astype(float)
    # идеал, порождённый разностями двух порядков: от остального ни один ответ о порядке не зависит
    J = []
    for a, b in itertools.combinations(range(n), 2):
        if t[a, b] != t[b, a]:
            for c in range(n):
                for d in range(n):
                    v = np.zeros(n); v[t[t[d, t[a, b]], c]] += 1; v[t[t[d, t[b, a]], c]] -= 1; J.append(v)
    J = np.array(basis(list({v.tobytes(): v for v in J}.values())))
    print('  ', name, n, '|', sum(signs(B)), *signs(B), '|', sum(signs(J@B@J.T)), *signs(J@B@J.T))

def algebra(gens):                                  # все суммы слов
    q = len(gens[0]); V = basis([np.eye(q).ravel()]+[g.ravel().astype(float) for g in gens])
    while True:
        W = basis(V+[(a.reshape(q, q)@b.reshape(q, q)).ravel() for a in V for b in V])
        if len(W) == len(V): return [w.reshape(q, q) for w in W]
        V = W
def look(gens):                                     # l = сколько значений буквы вернулось
    A = algebra(gens); B = np.array([[np.trace(a@b) for b in A] for a in A])
    seen = any(abs(np.trace((a@b-b@a)@c)) > 1e-7 for a in A for b in A for c in A)
    return signs(B), seen
rng = np.random.default_rng(4); print('2) значений у буквы | наборов действий, порядок виден | показаний тогда, плюс и минус')
for q in (2, 3):
    res = {}; hid = 0
    for _ in range(600):
        s, seen = look([rng.integers(-1, 2, (q, q)) for _ in range(2)])
        if seen: res[s] = res.get(s, 0)+1
        else: hid = max(hid, sum(s))
    print('  ', q, '|', sum(res.values()), '|', ', '.join('%d = %d + %d' % (sum(k), *k) for k in sorted(res)), '; порядок не виден: не больше', hid)
maps = [np.array(m) for m in ([[0, 1], [1, 0]], [[1, 1], [0, 0]], [[0, 0], [1, 1]])]
print('3) перестановка и стирания без знаков: порядок виден', look(maps)[1], '; со знаком у одного значения', look(maps[:1]+[np.diag([1, -1])])[1])

def rest(p, m):
    N = p+m; eta = np.array([1.]*p+[-1.]*m); pairs = list(itertools.combinations(range(N), 2)); U = len(pairs)*N
    def C(a, b, k):
        r = np.zeros(U+N)
        if a != b: r[pairs.index((min(a, b), max(a, b)))*N+k] = 1 if a < b else -1
        return r
    Q = np.zeros((U+N, U+N)); T = [sum(C(a, b, b)*eta[b] for b in range(N)) for a in range(N)]
    for a in range(N):
        for b in range(N):
            if a == b: continue
            for e in range(N): Q += eta[a]*eta[b]*eta[e]*(np.outer(C(a, e, a), C(e, b, b))-np.outer(C(a, e, b), C(e, b, a)))
    v = rng.normal(size=N); lin = np.zeros(U+N)
    for a in range(N):
        y = np.zeros(U+N); y[U+a] = 1; Q += eta[a]*np.outer(y, T[a]); lin += eta[a]*(N-1)*v[a]*y
    x = np.linalg.solve(Q+Q.T, -lin); return (x@Q@x+lin@x)/(eta@v**2)
print('4) показаний, плюс и минус: остаток / |dPhi|^2 ; -(N-1)(N-2)')
for p, m in ((3, 1), (1, 3), (5, 1), (6, 3)): print('  ', p+m, p, m, ':', '%.6f' % rest(p, m), ';', -(p+m-1)*(p+m-2))
