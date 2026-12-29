"""Одна подготовка. Точное кольцо α⁴+α²=1 и целые двусторонние оценки."""
from functools import lru_cache
from itertools import combinations, product
from math import isqrt

ZERO = (0, 0, 0, 0)
ONE = (1, 0, 0, 0)
T = (0, 1, 0, 0)


def add(x, y):
    return tuple(u+v for u, v in zip(x, y))


def muln(n, x):
    return tuple(n*u for u in x)


def times_t(x):
    a, b, c, d = x
    return d, a, b-d, c


@lru_cache(None)
def mul(x, y):
    out = ZERO
    for w in x[::-1]:
        out = add(times_t(out), muln(w, y))
    return out


def power(x, n):
    z = ONE
    for _ in range(n):
        z = mul(z, x)
    return z


def sum4(xs):
    ans = ZERO
    for x in xs:
        ans = add(ans, x)
    return ans


def dot(xs, ys):
    return sum4(mul(x, y) for x, y in zip(xs, ys))


# α — единственный положительный корень в этом промежутке.
S = 10**100
L = isqrt((isqrt(5*S**4)-S*S)//2)
assert L**4 + L**2*S*S < S**4 < (L+1)**4+(L+1)**2*S*S
S3 = S**3


@lru_cache(None)
def lower(x):
    return sum(c*(L+int(c < 0))**i*S**(3-i) for i, c in enumerate(x))


def positive(x):
    return max(lower(x), lower(muln(-1, x)))


def bound(x, u, v, denominator=10**6):
    assert lower(x)*denominator > u*S3
    assert -lower(muln(-1, x))*denominator < v*S3


def G(j):
    return ('G', j, 0)


def X(j):
    return ('X', j, 0)


def CX(i, j):
    return ('CX', j, i)


def turn(j, controls, repeats, setbit=0):
    # Обход всех масок, включая замыкание к пустой.
    assert j not in controls
    assert setbit == 0 or setbit in controls
    seq = [X(setbit)] if setbit else []
    n = 1 << len(controls)
    gray = [w ^ (w >> 1) for w in range(n)] + [0]
    for old, new in zip(gray, gray[1:]):
        bit = old ^ new
        assert bit and bit & (bit-1) == 0
        seq += [G(j)]*repeats + [CX(controls[bit.bit_length()-1], j)]
    return seq + ([X(setbit)] if setbit else [])


def word(n):
    # 1 — знак, 2 — сторона, начиная с 4 — номер пары.
    seq = [G(1), CX(1, 2), G(2), CX(1, 2), X(1), G(1), CX(1, 2), G(2)]
    if n == 5:
        seq += turn(4, (2,), 4)
        seq += turn(8, (2, 4), 2)
        seq += turn(16, (2, 4, 8), 1)
        seq += turn(4, (16,), 8, 16)
    else:
        seq += turn(4, (2,), 2)
        seq += turn(8, (2, 4), 1)
        if n == 4:
            seq += turn(4, (8,), 2, 8)
    return seq


def wire(seq, x, colors, check_start=False):
    # Полная ширина, включая ненаселённые входы.
    arrows = gross = 0
    for step, (op, j, ctrl) in enumerate(seq):
        nxt = x.copy()
        newcol = colors.copy()
        for i in range(len(x)):
            if i & j:
                continue
            k = i ^ j
            if op == 'G':
                assert colors[i] != colors[k]
                nxt[i] = add(times_t(x[i]), muln(-1, times_t(times_t(x[k]))))
                nxt[k] = add(times_t(x[k]), times_t(times_t(x[i])))
                newcol[i] ^= 1
                newcol[k] ^= 1
            elif not ctrl or i & ctrl:
                nxt[i], nxt[k] = x[k], x[i]
                newcol[i], newcol[k] = colors[k], colors[i]
        for i in range(len(x)):
            if op == 'G':
                targets = [(i, 1), (i ^ j, 2)]
            else:
                targets = [(i ^ j if not ctrl or i & ctrl else i, 0)]
            for out, exponent in targets:
                twice = exponent + 4 + colors[i] + newcol[out]
                assert twice > 0 and twice % 2 == 0
                arrows += 1
                gross += twice // 2
        assert 2*sum(newcol) == len(x)
        x, colors = nxt, newcol
        if check_start and step == 7:
            assert x[:4] == [muln(2, power(T, 7)), muln(-2, power(T, 7)),
                             muln(-2, power(T, 6)), muln(3, power(T, 6))]
    return x, colors, arrows, gross


def tensor(n):
    slots = [0, 1, 2, 4, 5] if n == 5 else list(range(n))
    seq = word(n)
    m = len(seq)
    g = sum(a == 'G' for a, _, _ in seq)
    width = 32 if n == 5 else 16
    colors = [bin(i).count('1') % 2 for i in range(width)]
    x, col, arrows, gross = wire(seq, [ONE]+[ZERO]*(width-1), colors, check_start=True)
    assert col == [(1+((i >> 1) & 1)+bin(i >> 2).count('1')) % 2 for i in range(width)]
    assert arrows == width*(m+g)
    assert 2*gross == width*(5*m+8*g)
    assert dot(x, x) == ONE
    w = [x[4*i] for i in slots]
    u, v = x[2], x[3]
    assert u == muln(-2, power(T, 6)) and v == muln(3, power(T, 6))
    assert all(x[i+1] == muln(-1, x[i]) for i in range(0, width, 4))
    assert sum(t != ZERO for t in x) == 2*(n+1)
    assert muln(2, dot(w, w)) == muln(8, power(T, 14))
    bound(muln(8, power(T, 14)), 275000, 276000)
    bound(mul(u, v), -335000, -334000)
    signed = [ZERO]+w+[muln(-1, a) for a in w]
    gap = min(positive(add(a, muln(-1, b))) for a, b in combinations(signed, 2))
    assert gap*10000 > 189*S3
    # Принимаем лишь суммы с ненулевым членом при индексе 0.
    pairs = list(combinations(range(n), 2))
    terms = [mul(w[i], w[j]) for i, j in pairs]
    checked = 0
    least = S3
    for c in product((-1, 0, 1), repeat=len(terms)):
        if not any(c[:n-1]) or next(x for x in c if x) < 0:
            continue
        checked += 1
        total = sum4(muln(a, b) for a, b in zip(c, terms))
        least = min(least, positive(total))
    assert least*10**7 > 44*S3
    assert checked == (3**len(terms) - 3**(len(terms)-n+1))//2
    print('пар, команд, G, стрелок, работа', n, m, g, arrows, gross)
    print('зазор и сумма в 10⁻⁹, число сумм', 10**9*gap//S3, 10**9*least//S3, checked)
    return w, u, v


assert 178*4*10**8 < 2*189**2*10**6
W = {n: tensor(n) for n in (3, 4, 5)}


# Сопоставление с таблицей, не использованной при выводе порядка группы.
def qmul(a, b):
    i, j = a >> 1, b >> 1
    sign = (a ^ b ^ (i & j) ^ ((i >> 1) & j) ^ ((i & j) >> 1)) & 1
    return ((i ^ j) << 1) + sign


def qperm(g, flag, extra, premul=qmul, width=8):
    return tuple(((s ^ flag)*width + premul((g, extra)[s], x))
                 for s in range(2) for x in range(width))


def push(P, w):
    y = [ZERO]*len(w)
    for i, j in enumerate(P):
        y[j] = w[i]
    assert sorted(P) == list(range(len(w)))
    return y


def vector(ws, u, v, length):
    a = [ZERO]*length
    for i, w in enumerate(ws):
        a[2*i:2*i+2] = [w, muln(-1, w)]
    a[length//2:length//2+2] = [u, v]
    return a


def swap_coordinates(i):
    return ((i & 2) << 2) + ((i >> 1) & 6) + (i & 1)


def physical(i):
    return ((i & 8) >> 2) + ((i & 6) << 1) + (i & 1)


def direct(g, orientation):
    if g is None:
        return tuple(range(16))
    s = 1 if g < 2 else orientation
    b = g ^ int(g < 2 or s == 0)
    return qperm(g, s, b)


def code(g, orientation):
    seq = []
    if g is not None:
        i, j, k = (g >> 1) & 1, (g >> 2) & 1, g & 1
        s = 1 if g < 2 else orientation
        for b, bit in [(4, i ^ j), (8, j), (2, int(g < 2 or s == 0))]:
            if bit:
                seq.append(CX(b, 1))
        seq.extend(X(mask) for mask, bit in [(2, s), (4, i), (8, j), (1, k)] if bit)
    if len(seq) % 2:
        seq.extend([CX(2, 1), X(2), CX(2, 1), X(2), X(1)])
    assert len(seq) <= 10
    seq += [X(1)]*(10-len(seq))
    return seq


def inverse(seq):
    return [cmd for op, j, ctrl in reversed(seq)
            for cmd in ([X(j), G(j), X(j)] if op == 'G' else [(op, j, ctrl)])]


def pairs():
    used = [(None, i) for i in range(8)] + [(0, i) for i in range(2, 8)]
    tree = (2, 4, 6, 3, 5, 7)
    return used + list(zip(tree, tree[1:]))


def behavior():
    probe = vector(*W[4], 16)
    ident = tuple(range(16))
    def ok(x, y):
        value = dot(push(x, probe), push(y, probe))
        assert value == ZERO or positive(value)*10**6 > 4*S3
        return value == ZERO
    def fits(g):
        return [P for s, b in product((0, 1), range(8)) if ok(ident, P := qperm(g, s, b))]
    # Проверка всех вторых действий и всех признаков сторон на полученной группе.
    count = candidates = 0
    for o, z in product(fits(0), fits(1)):
        choices = [[P for P in fits(g) if ok(o, P)] for g in range(2, 8)]
        for rest in product(*choices):
            candidates += 1
            table = (o, z, *rest)
            if not all(ok(table[i], table[j]) for i, j in pairs()[-5:]):
                continue
            count += 1
            assert any(table == tuple(direct(g, b) for g in range(8)) for b in (0, 1))
    assert count == 2
    print('Вариантов после 14 сверок и после 19', candidates, count)
    # Если удалить ребро дерева, два компонента можно ориентировать по-разному.
    for cut in range(5):
        a = {v for pair in pairs()[-5:][:cut] for v in pair} | {2}
        table = {g: direct(g, int(g in a)) for g in range(8)}
        table[None] = ident
        assert [n for n, (i, j) in enumerate(pairs()) if not ok(table[i], table[j])] == [14+cut]


behavior()


def calendar():
    colors = [bin(i).count('1') % 2 for i in range(16)]
    start = [ONE]+[ZERO]*15
    preparation = word(4)
    assert len(preparation) == 30 and len(inverse(preparation)) == 62
    tested = 0
    for b in range(2):
        calls = {i: code(i, b) for i in (*range(8), None)}
        for i, seq in calls.items():
            P = direct(i, b)
            for n in range(16):
                v = [ZERO]*16
                v[n] = ONE
                w, _, _, _ = wire(seq, v, colors)
                assert w[physical(P[swap_coordinates(n)])] == ONE
        for a, c in pairs():
            for h in (a, c):
                full = preparation + calls[h] + inverse(calls[a]) + inverse(preparation)
                out, last, edges, cost = wire(full, start, colors)
                assert last == colors or last == [1-i for i in colors]
                assert (len(full), edges, cost) == (112, 2304, 6528)
                assert out[0] == (ONE if h == a else ZERO)
                assert dot(out, out) == ONE
                tested += 1
    print('Проверено полных исполнений', tested, 'с 112 командами, 2304 стрелками и работой 6528')


def counterexample():
    # Равные массы при простом произведении. Регистр подписан по старой группе.
    defect = (muln(-1, power(T, 4)), power(T, 2))
    # Амплитуда одной стороны ±α³ до разведения, вторая p,−p².
    P = word(4)
    x = [muln(-1, power(T, 3)), power(T, 3), *defect] + [ZERO]*12
    colors = [(1+((i >> 1) & 1)+bin(i >> 2).count('1')) % 2 for i in range(16)]
    x = wire(P[8:], x, colors)[0]
    v = [x[physical(n)] for n in range(16)]
    assert dot(v, v) == ONE
    wrong = {i: direct(i, 0) for i in range(8)}
    wrong[None] = tuple(range(16))
    wrong[0] = qperm(0, 0, 1)
    assert wrong[0][0] == 0
    assert all(dot(push(wrong[a], v), push(wrong[b], v)) == ZERO for a, b in pairs())
    new = vector(*W[4], 16)
    refusal = dot(new, push(wrong[0], new))
    bound(refusal, -394000, -393000)
    print('Ложная таблица на простом произведении прошла 19 раз. Исправление даёт перекрытие от −0.394 до −0.393.')


calendar()
counterexample()


def necessary_edges():
    v = vector(*W[4], 16)
    universe = [None, *range(8)]
    all_pairs = list(combinations(universe, 2))
    all_pairs = [(a, b) for a, b in all_pairs if a is None or a // 2 != b // 2]
    for orientation in (0, 1):
        good = {a: direct(a, orientation) for a in universe}
        for target in range(0 if orientation else 2, 8):
            P = good[target]
            other = P[:8] + tuple(y ^ 1 for y in P[8:])
            wrong = {**good, target: other}
            fail = {(a, b) for a, b in all_pairs
                    if dot(push(wrong[a], v), push(wrong[b], v)) != ZERO}
            assert fail == ({(None, target)} if orientation else {(0, target), (1, target)})
    for flags in product((0, 1), repeat=6):
        P = {a: direct(a, 0 if a is None or a < 2 else flags[a-2])
             for a in universe}
        for a, b in all_pairs:
            got = dot(push(P[a], v), push(P[b], v))
            expected = a is None or a < 2 or flags[a-2] == flags[b-2]
            assert (got == ZERO) == expected
    print('Отказы при снятии 8 + 6 обязательных связей, 64 варианта остова сверены.')


def coherent():
    # Модель Q из role_phases на том же общем пакете.
    def actual(i, x):
        if i is None:
            return list(x)
        u = qperm(i, 1, i ^ int(i >= 2))
        return push(u, x[:8] + [muln(-1, row) for row in x[8:]])
    v = vector(*W[4], 16)
    for i in range(8):
        assert actual(i, actual(i, v)) == [muln(-1, row) for row in v]
    for a, b in pairs():
        assert dot(actual(a, v), actual(b, v)) == ZERO
    # Калиброванное чтение по заявленным адресам, числитель потери.
    for g in range(8):
        pub = qperm(g, 1, g ^ int(g >= 2))
        r = dot(actual(g, v), push(pub, v))
        loss = add(ONE, muln(-1, mul(r, r)))
        bound(loss, 798000, 799000)
    print('Знаковая модель Q проходит все свободные чтения, её потеря на возврате от 0.798 до 0.799.')


necessary_edges()
coherent()
