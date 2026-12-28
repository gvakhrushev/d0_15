"""Д19. Разностные фильтры, двустороннее продолжение и перенос одного центра."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, gcd

axes = range(3)
lines = tuple(a for a in product((-1, 0, 1), repeat=3)
              if next((x for x in a if x), 0) == 1)
assert len(lines) == 13


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return tuple(a[i-2]*b[i-1] - a[i-1]*b[i-2] for i in axes)


def scale(n, a):
    return tuple(n*x for x in a)


def shift(a, b):
    return tuple(x+y for x, y in zip(a, b))


def add_term(poly, exponent, value):
    poly[exponent] = poly.get(exponent, 0) + value
    if not poly[exponent]:
        del poly[exponent]


def multiply(a, b):
    out = {}
    for i, x in a.items():
        for j, y in b.items():
            add_term(out, shift(i, j), x*y)
    return out


def factored(factors):
    out = {(0,): 1}
    for factor in factors:
        out = multiply(out, factor)
    return out


def difference(d):
    if not d:
        return {}
    return {(d,): 1, (0,): -1}


def separator(a, b):
    choices = []
    for i, j in combinations(axes, 2):
        v = [0]*3
        v[i], v[j] = b[j], -b[i]
        k = dot(a, v)
        if k:
            choices.append((abs(k), scale(1 if k > 0 else -1, v)))
    return min(choices)[1]


def solve(P, data, seed, lo, hi):
    # P(T)f=data, последние уравнения имеют отрицательные номера.
    n = len(seed)
    assert P[(0,)] == P[(n,)] == 1
    f = dict(enumerate(seed))
    for t in range(hi-n+1):
        f[t+n] = data(t) - sum(c*f[t+k] for (k,), c in P.items() if k != n)
    for t in range(-1, lo-1, -1):
        f[t] = data(t) - sum(c*f[t+k] for (k,), c in P.items() if k)
    return f


def apply(P, f, t):
    return sum(c*f(t+k) for (k,), c in P.items())


def filters():
    power = factored([difference(2)]*12)
    assert power == {(2*k,): (-1)**k*comb(12, k) for k in range(13)}
    degrees = Counter()
    for number, a in enumerate(lines):
        vectors = [separator(a, b) for b in lines if b != a]
        assert all(dot(b, v) == 0 and max(map(abs, v)) == 1
                   for b, v in zip((b for b in lines if b != a), vectors))
        degrees_a = [dot(a, v) for v in vectors]
        assert set(degrees_a) <= {1, 2}
        n = sum(degrees_a)
        degrees[n] += 1
        P = factored(difference(d) for d in degrees_a)
        for b in lines:
            test = factored(difference(dot(b, v)) for v in vectors)
            assert test == (P if a == b else {})
        for i in axes:
            if not a[i]:
                continue
            quotient = factored(({(0,): 1, (1,): 1} if d == 1 else {(0,): 1})
                                for d in degrees_a)
            if a[i] == -1:
                quotient = multiply({(-24,): 1}, quotient)
            assert multiply(quotient, P) == factored([difference(2*a[i])]*12)

        def f(t):
            return (t**5 - 3*t**2 + number*t + 7) % 101 - 50

        def data(t):
            return apply(P, f, t)

        forced = solve(P, data, [0]*n, -120, 120)
        free = solve(P, lambda t: 0, [f(t) for t in range(n)], -120, 120)
        assert all(f(t) == forced[t]+free[t] for t in range(-120, 121))
        assert all(apply(power, free.__getitem__, t) == 0 for t in range(-120, 97))
    assert degrees == {12: 3, 13: 6, 15: 4}
    print("13 separators, exact restrictions, degrees", sorted(degrees.items()))
    print("two-sided recurrence and parity polynomial: OK")


def central(a, b, n, step):
    # 2 B без множителя внешнего произведения, аргументы профилей целые.
    out = {}
    for i in axes:
        for sign in (1, -1):
            add_term(out, scale(sign*step, (a[i], b[i])), sign*n[i])
    return out


def transfer(a, b, n):
    out = {}
    for i in axes:
        for sign in (1, -1):
            add_term(out, scale(sign, (a[i], b[i])), abs(n[i]))
    if max(map(abs, n)) == 1:
        add_term(out, (0, 0), 2)
    return out


def canonical(n):
    d = gcd(*n)
    return tuple((1 if n[0] > 0 else -1)*x//d for x in n)


def det3(rows):
    return dot(rows[0], cross(rows[1], rows[2]))


def rank_two(mask):
    # Проверяем факторизацию всего оператора, затем насыщение на двух профилях.
    (p, q), pivot = next(iter(mask.items()))
    values_i = {i for i, _ in mask}
    values_j = {j for _, j in mask}
    assert all(pivot*mask.get((i, j), 0) ==
               mask.get((i, q), 0)*mask.get((p, j), 0)
               for i, j in product(values_i, values_j))

    def wedge(x, y):
        return (x**3+3*x)*(y**4+y) - (x**4+x)*(y**3+3*y)

    table = [[sum(c*wedge(x+i, y+j) for (i, j), c in mask.items())
              for y in range(-2, 3)] for x in range(-2, 3)]
    assert any(table[i][p]*table[j][q] != table[j][p]*table[i][q]
               for i, j in combinations(range(5), 2)
               for p, q in combinations(range(5), 2))
    assert all(det3([[table[i][j] for j in cols] for i in rows]) == 0
               for rows in combinations(range(5), 3)
               for cols in combinations(range(5), 3))


def planes():
    groups = defaultdict(list)
    for a, b in combinations(lines, 2):
        n = cross(a, b)
        fine = central(a, b, n, 1)
        if 0 in n:
            assert fine == {}
            continue
        assert gcd(*n) == 1 and sorted(map(abs, n)) in ([1, 1, 1], [1, 1, 2])
        groups[canonical(n)].append((a, b))
        assert fine and dot(a, n) == dot(b, n) == 0
        assert multiply(fine, transfer(a, b, n)) == central(a, b, n, 2)
        if max(map(abs, n)) == 2:
            rank_two(fine)
    assert len(groups) == 16
    assert all(len(pairs) == (1 if max(map(abs, n)) == 2 else 3)
               for n, pairs in groups.items())
    print("all 78 pairs: exact transfer on 4 planes 111 and 12 planes 211")
    print("one pair per 211, mask rank 1, wedge rank 2 attained")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("checks require assertions")
    filters()
    planes()
