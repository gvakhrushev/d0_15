#!/usr/bin/env python3
"""Две проверки порядка. Только конечные слова, целые числа и дроби."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product


def rank(rows):
    a = [list(map(F, row)) for row in rows]
    r = 0
    for col in range(len(a[0])):
        p = next((i for i in range(r, len(a)) if a[i][col]), None)
        if p is None:
            continue
        a[p], a[r] = a[r], a[p]
        for i in range(r + 1, len(a)):
            b = a[i][col] / a[r][col]
            a[i] = [u - b*v for u, v in zip(a[i], a[r])]
        r += 1
    return r


def compose(p, q):
    return tuple(p[i] for i in q)


def invert(p):
    return tuple(p.index(i) for i in range(len(p)))


def pairs(t, x, y, z):
    return (t, x), (t, y), (t, z), (x, y), (y, z), (z, x)


def four(w, t, r, x, y):
    return w(t, r)*w(x, y) - w(t, x)*w(r, y) + w(t, y)*w(r, x)


def verify_verdict(answers):
    # Состояние есть пара чисел доставки. Вторая линия сверяет встречными
    # сравнениями на каждом пороге целой шкалы.
    values = sorted(set(answers))
    assert len(values) >= 2
    thresholds = range(min(map(min, values)), max(map(max, values)) + 1)
    for x, y in product(values, repeat=2):
        left = (x[0] != y[0]) or (x[1] != y[1])
        right = any((p >= k) != (q >= k)
                    for p, q in zip(x, y) for k in thresholds)
        assert left == right == (x != y)


# A4. Первый держатель переставляет четыре вершины. Второй работает
# с тремя координатами. Представления строятся независимо.
V = range(4)
N = range(12)
R = (0, 3, 1, 2)
G = tuple(compose(tuple(j ^ i for j in V), r)
          for r in (tuple(V), R, compose(R, R)) for i in V)
SIGNS = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))


def vertex(word, catalog):
    p = tuple(V)
    for u in word:
        p = compose(p, catalog[u])
    return sum(p[i] == i for i in V) - 1


def coordinate(word, basis=(1, 2, 3)):
    value = 0
    for v in basis:
        i, s = abs(v)-1, 1 if v > 0 else -1
        for u in reversed(word):
            power, diagonal = divmod(u, 4)
            i = (i - power) % 3
            s *= SIGNS[diagonal][i]
        if i == abs(v)-1:
            value += s if v > 0 else -s
    return value


def a4():
    assert len(set(G)) == 12 and all(compose(p, q) in G for p, q in product(G, repeat=2))
    triples = tuple(product(N, repeat=3))
    tr = {w: coordinate(w) for w in triples}
    for p in permutations(V):
        catalog = [compose(compose(p, g), invert(p)) for g in G]
        assert all(vertex(w, catalog) == tr[w] for w in triples)
    for p in permutations((1, 2, 3)):
        for eps in product((1, -1), repeat=3):
            basis = tuple(i*s for i, s in zip(p, eps))
            assert all(coordinate(w, basis) == tr[w] for w in triples)
    assert all(tr[a, b, c] == tr[b, c, a] for a, b, c in triples)
    assert rank([[tr[0, i, j] for j in N] for i in N]) == 9
    tables = []
    for a in N:
        table = [[F(tr[a, u, v]-tr[a, v, u], 4) for v in N] for u in N]
        assert all(c in (-1, 0, 1) for row in table for c in row)
        tables.append(table)
        for t in N:
            live = [u for u in N if table[t][u] > 0]
            assert not any(table[u][v] for u, v in product(live, repeat=2))
        for u, v, w in permutations(N, 3):
            if min(table[u][v], table[v][w], table[w][u]) > 0:
                # Любой линейный t дает сумму трех высот 0.
                assert all(table[t][u]+table[t][v]+table[t][w] == 0 for t in N)
    counts = Counter(map(rank, tables))
    assert counts == {0: 1, 4: 3, 6: 8}
    assert four(lambda u, v: tables[4][u][v], 1, 9, 5, 6) == 1

    def send(u, v):
        return sum(tr[4, i, j] for i, j in product(u, v))

    x, y, z = ((j, 9) for j in (5, 6, 7))
    seen = [(send(u, v), send(v, u)) for u, v in pairs((1,), x, y, z)]
    assert seen == [(3, -1)]*6
    marks = (x, y, z)
    rulers = ((1, 1, 6), (1, 1, 1, 6, 6, 6, 7))
    scores = []
    for t in rulers:
        answers = [(send(t, u), send(u, t)) for u in marks]
        seen.extend(answers)
        scores.append(tuple((p-q)//4 for p, q in answers))
        assert all((p-q) % 4 == 0 for p, q in answers)
    assert scores == [(1, 2, 3), (1, 2, 6)]
    verify_verdict(seen + [(q, p) for p, q in seen])
    print("A4   12 names   B rank 9   alternating ranks", sorted(counts.items()))
    print("A4   24 vertex and 48 signed coordinate relabelings   1728 words")
    print("A4   singleton positive triangles 0   two terms", seen[:6], "rulers", scores)


# Кв8. Прямой прогон двух перестановок на полных именах.
Q = tuple(product((1, -1), V))


def quaternion(p, q):
    s, i = p
    t, j = q
    if not i or not j:
        return s*t, i+j
    if i == j:
        return -s*t, 0
    return (s*t if (j-i) % 3 == 1 else -s*t), 6-i-j


def command(kind, r, state, inverse=False):
    a, g = state
    if r == 0:
        b, eps = 1-a, 1-2*a
    elif kind == "X":
        b, eps = 1-a, 1
    else:
        assert kind == "D"
        b, eps = a, 1-2*a
    return b, quaternion((-eps if inverse else eps, r), g)


def kv8(kind, g, word, i0=1, j0=0):
    def count(i, j):
        hits = 0
        for side in (0, 1):
            start = side, g
            state = command(kind, i, start)
            for r in reversed(word):
                state = command(kind, r, state)
            hits += command(kind, j, state, True) == start
        return hits
    return count(i0, j0), count(j0, i0)


def kv11(word):
    # Независимое вычисление знака по числу инверсий и квадратов.
    swaps = sum(u > v for i, u in enumerate(word) for v in word[i+1:])
    squares = sum(word.count(i)//2 for i in V)
    mask = tuple(i for i in V if word.count(i) % 2)
    return -((-1)**(swaps+squares)) if mask == (0, 1) else 0


def w(u, v):
    return u[0]*v[1]-u[1]*v[0]+u[2]*v[3]-u[3]*v[2]


BLOCKS = ((0, 2), (2, 1), (0, 3), (3, 1))


def expand(mult, coeff):
    blocks = []
    for n, c, word in zip(mult, coeff, BLOCKS):
        assert -n <= c <= n and (n-c) % 2 == 0
        blocks.extend([word]*((n+c)//2) + [word[::-1]]*((n-c)//2))
    return blocks


def minimum():
    # Все общие неупорядоченные пары по местам. Две неактивные
    # пары можно выкинуть. При потере одной из четырех активных
    # ранг не превосходит двух. Перечисляем только полную опору.
    stats = []
    for k in (4, 5, 6):
        tested = cyclic = double = 0
        for m in product(range(1, k-2), repeat=4):
            if sum(m) != k:
                continue
            tested += 1
            S = tuple(product(*(range(-n, n+1, 2) for n in m)))
            positive = [{j for j, v in enumerate(S) if w(u, v) > 0} for u in S]
            one, two = False, False
            for i in range(len(S)):
                for j in positive[i]:
                    for r in positive[j]:
                        if i >= min(j, r) or i not in positive[r]:
                            continue
                        replies = {}
                        for t, allowed in enumerate(positive):
                            if {i, j, r} <= allowed:
                                one = True
                                a = tuple(w(S[t], S[l]) for l in (i, j, r))
                                if len(set(a)) == 3:
                                    order = tuple(sorted(range(3), key=a.__getitem__))
                                    replies.setdefault(order, set()).add(a)
                        two |= any(len(v) > 1 for v in replies.values())
            cyclic += one
            double += two
        stats.append((k, tested, cyclic, double))
    assert stats[0][2:] == stats[1][2:] == (0, 0)
    assert stats[2][2] > 0 and stats[2][3] == 0
    print("Kv8  slots, multiplicity patterns, cycle, two distinct strict readings", stats)


def endpoint(block):
    # K_0 K_1 K_block = - K_i K_j. Знаки задаёт порядок индексов.
    r = max(block)
    j = 1 if 0 in block else 0
    forward = (0, r) if j == 1 else (r, 1)
    return (r, j) if block == forward else (j, r)


def short_score(kind, g, u, v, s, t):
    i, j = endpoint(u)
    r, q = v
    p, n = kv8(kind, g, v, i, j)
    old = s*t*(int((i, j) == (r, q))-int((i, j) == (q, r)))
    assert 2*old == s*t*(p-n)
    # Ск19 непосредственно на старой стороне и имени.
    for side in (0, 1):
        start = side, g
        def run(seq):
            state = start
            for k, sign in reversed(seq):
                state = command(kind, k, state, sign < 0)
            return state
        path = ((r, s), (q, t))
        first = run(path + ((i, 1),))
        second = run(((i, 1),) + path)
        score = 0 if first == second else int(first == run(((j, 1),))) - int(first == run(((j, -1),)))
        assert score == old
    return old


def exchange():
    raw = {}
    for kind, g in product(("X", "D"), Q):
        for n in (2, 4):
            for word in product(V, repeat=n):
                p, q = kv8(kind, g, word)
                assert p-q == 2*kv11(word)
                raw[kind, g, word] = p, q
    r1 = rank([[kv11((i, j)) for j in V] for i in V])
    all_pairs = tuple(permutations(V, 2))
    r2 = rank([[kv11(u+v) for v in all_pairs] for u in all_pairs])
    assert (r1, r2) == (2, 4)
    assert all(kv11(u+v) == -kv11(v+u) for u, v in product(all_pairs, repeat=2))
    assert four(lambda u, v: kv11(u+v), *BLOCKS) == 1
    markers = BLOCKS + tuple(u[::-1] for u in BLOCKS)
    for kind, g, u, v, s, t in product(("X", "D"), Q, markers, markers, (1, -1), (1, -1)):
        assert short_score(kind, g, u, v, s, t) == s*t*kv11(u+v)
    print("Kv8  X,D x 8 starts x 272 words   ranks", r1, r2)
    print("Sk19 same score from 2 steps   X,D x 16 starts x 64 pairs x 4 signs")
    t, x, y, z = (1, 1, 2, 2), (-1, 1, 0, 0), (-1, -1, 0, 2), (1, 1, -2, 2)
    simple = [w(u, v) for u, v in pairs(t, x, y, z)]
    assert simple == [2, 4, 8, 2, 4, 2]
    minimum()
    t0, t1 = (-1, -2, 0, 2), (-1, -2, 2, 2)
    a, b, c = (-1, 0, -2, 0), (1, -2, 0, 0), (1, 0, -2, 2)
    both = pairs(t0, a, b, c) + pairs(t1, a, b, c)[:3]
    dual = [w(u, v) for u, v in both]
    assert dual == [2, 4, 6, 2, 2, 4, 2, 4, 10]
    print("Kv8  six slots", simple, "seven slots", dual)
    for mult, tests in (((1, 1, 2, 2), pairs(t, x, y, z)), ((1, 2, 2, 2), both)):
        answers = []
        for kind, g in product(("X", "D"), Q):
            for u, v in tests:
                for l, r in ((u, v), (v, u)):
                    words = [i+j for i, j in product(expand(mult, l), expand(mult, r))]
                    answer = tuple(map(sum, zip(*(raw[kind, g, k] for k in words))))
                    assert answer[0] - answer[1] == 2*w(l, r)
                    answers.append(answer)
        verify_verdict(answers)
        print("Kv8  forward counts on X for", sum(mult), "slots", answers[:2*len(tests):2])


# Старая таблица P, P' с инволюцией. Проверяются обе знаковые записи.
def dihedral(p, q):
    s, i = p
    t, j = q
    return s*t*(-1)**((i >> 1)*(j & 1)), i ^ j


def signed_s3(p, q):
    return p[0]*q[0], compose(p[1], q[1])


def quaternion_copy(p, q):
    s, x = quaternion((p[0], p[1][0]), (q[0], q[1][0]))
    return s, (x, p[1][1] ^ q[1][1])


def density(label, axes, mul, expected):
    group = tuple(product((1, -1), axes))
    section = tuple((1, x) for x in axes)
    unit = section[0]
    inv = {x: next(y for y in group if mul(x, y) == unit) for x in group}

    def turn(a, c, d):
        return mul(mul(c, inv[a]), d)

    def table(a, c, d, b):
        p, q = turn(a, c, d), turn(a, d, c)
        def signed(o):
            return (o[0]*b[0]) if o[1] == b[1] else 0
        return int(p != q)*signed(p), signed(p)-signed(q)

    weights = []
    fixed = Counter()
    conditional, point = [], []
    for a, c in product(section, repeat=2):
        cnt = 0
        for d in section:
            terms = [table(a, c, d, b) for b in section]
            n, n2 = map(sum, zip(*((abs(u), abs(v)) for u, v in terms)))
            assert 2*n == n2 and n in (0, 1)
            for b, (val, diff) in zip(section, terms):
                for i, arg in enumerate((a, c, d, b)):
                    fixed[i, arg] += abs(val)
                if label != "S3+-":
                    assert 2*val == diff
            cnt += n
            point.append(F(n, len(axes)))
        conditional.append(F(cnt, len(axes)**2))
        weights.append(cnt)
    total = F(sum(weights), len(axes)**4)
    k = F(sum(mul(g, h) == mul(h, g) for g, h in product(group, repeat=2)), len(group))
    assert total == F(1-k/len(group), len(axes))
    assert all(F(fixed[i, u], len(axes)**3) == total
               for i, u in product(range(4), section))
    result = total, max(conditional), max(point)
    assert result == expected
    print(label, "  full, fixed A,C, fixed A,C,D", *result)
    if label == "S3+-":
        c = (1, (1, 0, 2))
        d = (1, (0, 2, 1))
        target = turn(unit, c, d)
        skew = sum(abs(table(unit, c, e, b)[0])*(F(1, 12)+F(b == target, 2))
                   for b, e in product(section, repeat=2))/6
        assert skew == F(5, 36) > F(1, 9)
        print("S3+-   biased B   fixed A,C", skew)
    if len(axes) == 4:
        for a, c, d, b in product(group, repeat=4):
            T, diff = table(a, c, d, b)
            assert 2*T == diff
            if label == "Q8":
                permutation = (a[1], c[1], d[1], b[1])
                swaps = sum(i > j for l, i in enumerate(permutation) for j in permutation[l+1:])
                assert T == (len(set(permutation)) == 4)*a[0]*c[0]*d[0]*b[0]*(-1)**swaps
        negs = set()
        for p, q in permutations(section[1:], 2):
            b = mul(p, q)
            assert table(unit, p, q, b)[0] == 1
            negs.add((table(p, unit, q, b)[0], table(q, p, unit, b)[0]))
        assert ((-1, -1) in negs) == (label == "Q8")
        print(label, "  two swapped signs", sorted(negs))


def main():
    a4()
    exchange()
    density("S3+-", tuple(permutations(range(3))), signed_s3, (F(1, 12), F(1, 9), F(1, 6)))
    density("Q8xC2", tuple(product(V, (0, 1))), quaternion_copy, (F(3, 64), F(1, 16), F(1, 8)))
    for label, mul in (("Q8", quaternion), ("D4", dihedral)):
        density(label, tuple(V), mul, (F(3, 32), F(1, 8), F(1, 4)))


if __name__ == "__main__":
    main()
