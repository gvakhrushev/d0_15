#!/usr/bin/env python3
"""Конечные проверки к замене §§2–3 Д22. Только точные целые числа и дроби."""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import prod
import sys


def tr(a):
    return tuple(zip(*a))


def times(a, b):
    return tuple(tuple(sum(x*y for x, y in zip(row, col)) for col in tr(b)) for row in a)


def det(a):
    n = len(a)
    def term(p):
        parity = sum(i > j for k, i in enumerate(p) for j in p[k+1:])
        return (-1)**parity*prod(a[i][j] for i, j in enumerate(p))
    return sum(term(p) for p in permutations(range(n)))


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def mul(a, x):
    return tuple(dot(row, x) for row in a)


def linear(x, y, c=1):
    return tuple(a+c*b for a, b in zip(x, y))


def cofactor(x):
    return tuple((-1)**(i+3)*det(x[:i]+x[i+1:]) for i in range(4))


I = tuple(tuple(int(i == j) for j in range(4)) for i in range(4))
H = ((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, -1))
assert times(H, H) == I and det(H) == -1


def gram(q, h=H):
    return times(tr(q), times(h, q))


def cramer(q):
    x = tuple(row[:3] for row in q)
    y = tr(q)[3]
    c = cofactor(x)
    d = dot(c, y)
    n = mul(H, c)
    a = dot(c, n)
    p = det(gram(x))
    b = times(tr(x), H) + (c,)
    assert d == det(q) and p == det(H)*a == det(b)
    z = mul(b, y)
    assert z[-1] == d
    for i in range(4):
        test = list(tr(b))
        test[i] = z
        assert det(test) == p*y[i]
    s = F(dot(y, n), dot(n, n))
    u = linear(y, n, -s)
    assert mul(b[:3], u) == z[:3]
    assert dot(y, mul(H, y))-dot(u, mul(H, u)) == s*(2*d-a*s)
    return p, max(map(abs, c)), d


def test_null_column():
    # Сильная точечная оценка через норму трех столбцов и нижнюю
    # границу на их объем была бы ложна, даже при H_n -> H.
    for m in (2, 7, 1024, 2**40):
        q = ((F(1, m), 0, 0, 0), (1, 0, 0, m),
             (0, 1, 0, 0), (0, 0, 1, 0))
        p, volume, d = cramer(q)
        assert (p, volume, d) == (F(2, m), 1, 1)
        g = gram(q)
        assert g == ((F(2, m), 0, 0, 1), (0, -1, 0, 0),
                     (0, 0, -1, 0), (1, 0, 0, 0))
        for perm in permutations(range(4)):
            cramer(tuple(tuple(row[i] for i in perm) for row in q))
    print("null near-collapse   volume 1   Gram determinant", p, "fourth column", m)


def lagrange(nodes, values, x):
    return sum(y*prod(F(x-t, s-t) for t in nodes if t != s)
               for s, y in zip(nodes, values))


def test_interpolation():
    u = tuple(row[:3] for row in I)
    v = ((1, 2, 3), (0, 1, 1), (1, -2, 1), (0, 1, 1))
    def data(n):
        a = tuple(linear(x, y, n) for x, y in zip(u, v))
        return det(gram(a)), cofactor(a)[-1]
    for last in (7, 41, 513):
        for width, i in ((7, 0), (4, 1)):
            nodes = tuple(range(last-width+1, last+1))
            values = [data(n)[i] for n in nodes]
            for t in (0, 1, 3, last//2, last):
                assert lagrange(nodes, values, t) == data(t)[i]
    assert data(0)[1] == 1
    # Показатели в доказательстве. Порог 40, промежуточное значение 20.
    x_error = 40+2-90
    p_error = x_error+5
    p_last = max(5-40, p_error)
    p_all = p_last+6
    s_lower, s_upper = 20-3, 20+3
    u_bound = 2+3
    assert x_error+2 < -3 and p_all+s_upper < 0 and 2*u_bound < s_lower
    print("exponents X error, Gram error, Gram on last 7, Gram everywhere",
          x_error, p_error, p_last, p_all)


WORDS = {
    "a": (-1, 4, 0), "b": (-1, -4, 1), "c": (-2, 4, 1), "d": (-2, -4, 2),
    "e": (-3, 4, 3), "f": (-3, -4, 3), "v": (2, 3, 0), "w": (3, 1, 2),
}


def step(i):
    return tuple((1 if i > 0 else -1)*x for x in I[abs(i)-1])


def test_words():
    specs = ("defw", "bcef", "bcdw", "aefv", "advw", "abcv")
    for renumber in ((0, 1, 2, 3), (1, 2, 0, 3)):
        def shift(i):
            return I[renumber[abs(i)-1]]
        determinants = []
        for (i, j), key in zip(combinations(range(4), 2), specs):
            rows = []
            for label in key:
                a, b, p = WORDS[label]
                assert renumber[p] not in (renumber[i], renumber[j])
                rows.append(tuple((1 if a > 0 else -1)*x+(1 if b > 0 else -1)*y
                                  for x, y in zip(shift(a), shift(b))))
            determinants.append(det(rows))
        assert set(map(abs, determinants)) == {2}
        print("metric shifts", renumber, "determinants", *determinants)


def null_star():
    h = ((-1, 0, 0, 0), (0, 0, 0, 1), (0, 0, -1, 0), (0, 1, 0, 0))
    def boost(b):
        return ((1, 0, 0, 0), (0, 1/b, 0, 0), (0, 0, 1, 0), (0, 0, 0, b))
    def value(x):
        return F(2)**((-1)**(x[1] % 2))
    def edge(x, i):
        if i < 0:
            return 1/edge(linear(x, step(i)), -i)
        return value(x) if i in (1, 4) else 1/value(x)
    def f(x):
        return edge(x, -4)/edge(x, 4)
    d = linear(step(-1), step(-4))
    delta = (0, 1, 1, 1)
    for x in product(range(2), repeat=4):
        for a, b, p in WORDS.values():
            t = boost(edge(x, b)/edge(x, -a))
            assert gram(t, h) == h and det(t) == 1
            ht = times(h, t)
            assert all(ht[i][j] == h[i][j] for i, j in product(range(4), repeat=2)
                       if p not in (i, j))
        assert f(linear(x, delta)) == 1/f(x)
        # Член на n_1 = r_3. Проверяются обе стороны, с правильным началом.
        assert f(x)+1/f(linear(x, d, -1))-2 == F(9, 4)
    print("null star   all 8 restricted orthogonality conditions hold   S_b defect 9/4")


# Не коммутирующие собственные вращения пространственного подпространства.
ROTATIONS = (
    ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
    ((1, 0, 0), (0, 0, -1), (0, 1, 0)),
    ((0, 0, 1), (0, 1, 0), (-1, 0, 0)),
)
E3 = tuple(row[:3] for row in I[:3])
assert all(det(r) == 1 and times(r, tr(r)) == E3 for r in ROTATIONS)


def letter(x, signed):
    if signed < 0:
        return tr(letter(linear(x, step(signed)), -signed))
    return ROTATIONS[(signed+sum(k*l for k, l in enumerate(x, 1))) % 3]


def path(x, word):
    result = E3
    for signed in word:
        result = times(result, letter(x, signed))
        x = linear(x, step(signed))
    return result, x


def test_reading():
    base = (1, 4, 1, 2)
    differing = 0
    for a, b, p in WORDS.values():
        word = (a, b)
        inverse = (-b, -a)
        first, end = path(base, word)
        back, start = path(end, inverse)
        assert start == base and back == tr(first)
        differing += path(base, inverse)[0] != back
    assert differing
    print("same-origin inverse differs from matrix inverse on test record", differing, "/ 8")


def encodings():
    # U,V,B,D here denote positive axis numbers from 1 to 4.
    axes = (1, 2, 3, 4)
    directions = tuple((i,) for i in axes)
    for u, i in permutations(axes, 2):
        other = tuple(r for r in axes if r not in (u, i))
        for n in range(1, 7):
            for b in (None,)+other:
                for d in (None,)+tuple(t for t in other if t != b):
                    if b is not None:
                        # Вторая строка нужна только для двух концов отсутствующего ребра.
                        # Варианты с замещением свободной оси не меняют дополнение.
                        ends = ({1, 2}, {2, 3})
                        if n != 1 or not ({u, b} in ends or (d is None and {u, i} in ends)):
                            continue
                    words = list(directions)
                    words[i-1] = tuple(sorted((i,)+(u,)*n+(() if b is None else (b,))))
                    if d is not None:
                        words[d-1] = tuple(sorted((d, i)))
                    yield "y", tuple(words), None
            for d in (None,)+other:
                words = list(directions)
                words[i-1] = tuple(sorted((i,)+(u,)*n))
                if d is not None:
                    words[d-1] = tuple(sorted((d, u)))
                yield "angle", tuple(words), u
    for chi in product((0, 1), repeat=4):
        neg = [k for k in axes if chi[k-1]]
        pos = [k for k in axes if not chi[k-1]]
        if not neg:
            continue
        for p, lower in [(k, neg[0]) for k in pos] + list(combinations(neg, 2)):
            words = list(directions)
            for k in pos:
                if k != p:
                    words[k-1] = tuple(sorted((k, lower)))
            if p in neg:
                words[p-1] = (p, lower)
            for d in (None,)+tuple(k for k in axes if k != p):
                current = words.copy()
                if d is not None:
                    current[d-1] = tuple(sorted(current[d-1]+current[p-1]))
                assert [j for j, word in enumerate(current, 1)
                        if sum(chi[i-1] for i in word) % 2 == 0] == [p]
                yield "parity", tuple(current), p if p in pos else None


def substitutions():
    # Восстановление всех старых направлений элементарным разбором
    # на уже известные начальные и конечные блоки.
    base = (1, 4, 1, 2)
    seen, kinds = set(), {}
    for tag, words, angle in encodings():
        if angle is not None:
            assert words[angle-1] == (angle,)
        seen.add(words)
        kinds.setdefault(tag, set()).add(words)
        assert all(tuple(sorted(word)) == word for word in words)
        assert det(tuple(tuple(w.count(i) for i in range(1, 5)) for w in words)) == 1
        # Если после снятия концов осталась одна буква, карта обратима
        # на всех началах. Проверяем явное восстановление поворота.
        known = {w for w in words}
        while any((i,) not in known for i in range(1, 5)):
            old = known.copy()
            for w, v in product(old, repeat=2):
                if len(v) >= len(w):
                    continue
                full, end = path(base, w)
                if w[:len(v)] == v:
                    prefix, x = path(base, v)
                    block = w[len(v):]
                    assert path(x, block) == (times(tr(prefix), full), end)
                    known.add(block)
                if w[-len(v):] == v:
                    block = w[:-len(v)]
                    left, x = path(base, block)
                    tail, y = path(x, v)
                    assert left == times(full, tr(tail)) and end == y
                    known.add(block)
            if old == known:
                raise AssertionError(words)
    print("sorted paths   y, angle, parity, total distinct bases",
          *(len(kinds[tag]) for tag in ("y", "angle", "parity")), len(seen))


def sine(x):
    return x-1/x


def cosine(x):
    return (x+1/x)/2


def formula(alpha, beta, n, order):
    # alpha, beta represent half-phase factors. Laurent tests off the unit circle.
    a, r, f = alpha**2, beta*alpha**n, alpha**(n*order)
    d = sine(a)
    return (sine(r*r)*(1+cosine(a))-n*d*(1+cosine(r*r)),
            -d*(1+cosine(r*r)),
            f*(4*cosine(a)*cosine(r)+n*d*sine(r)/2),
            f*d*sine(r)/2)


def loop(alpha, beta, n, order, variables):
    A, B, P, Q = variables
    r, f = beta*alpha**n, alpha**(n*order)
    answer = 0
    for s, t in product((1, -1), repeat=2):
        ang = s*r**s*f
        ru, rv = r**(2*s), alpha**(2*t)
        dr = s*((1+ru)*(B+n*A)+ang*(Q+n*P))/2
        du = t*(1+rv)*A/2
        left = dr+ru*du+t*ang*P
        right = du+rv*dr
        answer += s*t*(left-right-ang*(1-rv)*(s*(Q+n*P)+t*P))
    return answer


def linear_symbol():
    count = 0
    for alpha, beta, order in product((F(2), F(3, 5)), (F(1), F(-1), F(4, 3)), (1, -1)):
        rows = []
        for n in range(1, 7):
            values = formula(alpha, beta, n, order)
            assert values == tuple(loop(alpha, beta, n, order, e) for e in I)
            rows.append(values+(F(1),))
            count += 1
        assert any(det(tuple(rows[i] for i in indices)) for indices in combinations(range(6), 5))
    print("direct affine loops vs y-symbol", count, "rows   four coefficients plus constant independent")


def check_single_shift():
    available = {words for tag, words, _ in encodings() if tag == "y"}
    tested = 0
    for u, b in ((1, 2), (2, 1), (2, 3), (3, 2)):
        for i in set(range(1, 5)) - {u, b}:
            d, = set(range(1, 5)) - {u, b, i}
            dual = []
            for pivot, extra in ((i, False), (i, True), (b, False)):
                a = [(k,) for k in range(1, 5)]
                a[pivot-1] = tuple(sorted((u, i, b)))
                if extra:
                    a[d-1] = tuple(sorted((d, i)))
                assert tuple(a) in available
                row = linear(I[pivot-1], I[d-1], -int(extra))
                assert tuple(sum(row[k-1] for k in v) for v in a) == I[pivot-1]
                dual.append(row)
            assert abs(det(tuple(dual)+(I[u-1],))) == 1
            tested += 1
    print("single n=1 mixed word   pivot and complement reconstructions", tested)


def active_graph():
    # Значения 2 и 3 дают два представителя фаз вне +-1.
    # Правило переноса нуля подставляет только активные ребра.
    cases = free = 0
    for z in product((F(1), F(-1), F(2), F(1, 2), F(3), F(1, 3)), repeat=4):
        zero = {i for i in range(4) if z[i] not in (1, -1)}
        if not zero:
            continue
        cases += 1
        def phase(a):
            v = z[abs(a)-1]
            return v if a > 0 else 1/v
        for _ in range(4):
            for a, b, p in WORDS.values():
                if phase(a)*phase(b) != 1:
                    ends = {abs(a)-1, abs(b)-1}
                    if ends & zero:
                        zero.update(ends)
        assert len(zero) >= 3
        if len(zero) == 3:
            free += 1
            b = next(i for i in range(4) if i not in zero)
            assert b in (0, 1) and z[b] == z[2] == z[3] and z[1-b] not in (1, -1)
    print("phase graph representative cases", cases, "single possible free direction", free)


def manifest(emit):
    # Внутри скрипта оси 1...4, в протоколе 0...3, как в тексте.
    base = tuple((i,) for i in range(1, 5))
    marked = {}
    for tag, words, angle in encodings():
        row = marked.setdefault(words, set())
        if tag in ("parity", "y"):
            row.add("y")
        if angle is not None:
            assert words[angle-1] == (angle,)
            row.add("K"+str(angle-1))
    if emit:
        print("A   K0 K1 K2 K3   marks")
    for words, marks in sorted(marked.items()):
        if emit:
            print("base" if words == base else "new",
                  *("".join(str(a-1) for a in word) for word in words),
                  ",".join(sorted(marks)))
    extra = {key: v for key, v in marked.items() if key != base}
    y = sum("y" in v for v in extra.values())
    k = sum(len(v-{"y"}) for v in extra.values())
    if not emit:
        print("extra bases, y-blocks, angular blocks, individual signed probes on two measures",
              len(extra), y, k, 4*(4*y+6*k))


if __name__ == "__main__" and sys.argv[1:] == ["--list"]:
    manifest(True)
elif __name__ == "__main__":
    test_null_column()
    test_interpolation()
    test_words()
    null_star()
    test_reading()
    substitutions()
    manifest(False)
    linear_symbol()
    active_graph()
    check_single_shift()
