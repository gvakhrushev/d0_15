"""Coincidences of two late, independent readings. Exact arithmetic."""

from fractions import Fraction as F
from itertools import combinations, product, permutations

from check_name_bit import I, X, Z, scale, add, trace, multiply, weight


def mean(items):
    items = list(items)
    return F(sum(items), len(items))


def inner(x, y):
    return mean(a*b for a, b in zip(x, y))


def norm2(x):
    return inner(x, x)


def table(states, operators):
    # All ensembles here have average I/2, so E_j=2 rho_j/M.
    m = len(states)
    assert scale(F(1, m), add(*states)) == scale(F(1, 2), I)
    assert all(multiply(q, q) == I for q in operators)
    values = [[trace(multiply(s, q)) for q in operators] for s in states]
    pairs = [[2*F(trace(multiply(s, t)), m*m) for t in states] for s in states]
    assert all(sum(row) == F(1, m) for row in pairs)
    assert all(pairs[u][v] == pairs[v][u] >= 0 for u in range(m) for v in range(m))
    return values, pairs


def check(a, b, ca, cb):
    m = len(a)
    idx = range(m)
    cases = tuple(product(idx, repeat=2))
    r = [[(x+y)/2 for x, y in zip(l, k)] for l, k in zip(a, b)]
    w = [[(x-y)/2 for x, y in zip(l, k)] for l, k in zip(a, b)]
    c = [[(ca[u][v]+cb[u][v])/2 for v in idx] for u in idx]

    def form(measure, f, g):
        return sum(measure[u][v]*inner(f[u], g[v]) for u, v in cases)

    for line, response in [(ca, a), (cb, b)]:
        for test in (r, w, a, b):
            assert form(line, test, test) >= mean(inner(response[i], test[i])
                                                     for i in idx)**2
    p = [[(1+inner(a[u], b[v]))/2 for v in idx] for u in idx]
    tr = trace(c)
    gap = {(u, v): (p[u][u]+p[v][v]-p[u][v]-p[v][u])/2 for u, v in cases}
    d = min(gap[u, v] for u, v in cases if u != v)
    s = 2*mean(p[i][i] for i in idx)-1
    x = mean(norm2(ri) for ri in r)
    delta = 2*sum(c[u][v]*gap[u, v] for u, v in cases)
    assert form(c, a, b) == form(c, r, r)-form(c, w, w)
    assert 2*d*(1-tr) <= delta == s-form(c, a, b)
    top = F(1, 4) if s <= F(1, 2) else s*(1-s)
    assert delta <= x*(1-x) <= top
    if d > 0:
        assert tr >= 1-top/(2*d)
    if m == 4:
        # (5) including permutations leaving some positions unchanged.
        threshold = F(1, 4)
        eps = max(mean(threshold*(i != p0[i])-gap[i, p0[i]] for i in idx)
                  for p0 in permutations(idx))
        assert tr >= 1-(top+2*eps)/(2*threshold)
    return s, d, tr, delta


def quantum():
    assert multiply(X, Z) != multiply(Z, X)
    states = [scale(F(1, 2), add(I, scale(i*F(3, 5), Z), scale(j*F(4, 5), X)))
              for i, j in product((1, -1), repeat=2)]
    a, ca = table(states, (Z, X))
    assert check(a, a, ca, ca)[:3] == (F(1, 2), F(9, 50), F(1, 2))
    second = [scale(F(1, 2), add(I, scale(i*F(5, 13), Z), scale(j*F(12, 13), X)))
              for i, j in product((1, -1), repeat=2)]
    for order in permutations(second):
        b, cb = table(order, (Z, X))
        check(a, b, ca, cb)
    print("unequal noncommuting readings and all 24 permutations")
    assert 1-F(9, 10)*F(1, 10)/(2*F(1, 10)) == F(11, 20)


def pairs():
    for n in (3, 4, 8):
        names = list(combinations(range(n), 2))
        m = len(names)
        size = 1 << (n-1).bit_length()
        signs = [[(-1)**weight(z & q) for q in range(size)] for z in range(n)]
        a = [[F(l+r, 2) for l, r in zip(signs[i], signs[j])] for i, j in names]
        overlap = [[len(set(u) & set(v)) for v in names] for u in names]
        ca = [[F(t, 2*m*(n-1)) for t in row] for row in overlap]
        assert all(sum(row) == F(1, m) for row in ca)
        assert all(inner(a[i], a[j]) == F(overlap[i][j], 4)
                   for i, j in product(range(m), repeat=2))
        s, d, tr, delta = check(a, a, ca, ca)
        assert (s, d, tr) == (F(1, 2), F(1, 8), F(1, n-1))
        assert delta == (1-tr)/4
        # The actual best guessing budget can be L/2, below L.
        assert tr == F(n, 2*m)
    print("independent draws from pairs, sharp threshold 1/8 and diagonal 3/4")


def controls():
    m = 16
    sign = [[(-1)**weight(a & q) for q in range(m)] for a in range(m)]
    assert all(inner(sign[u], sign[v]) == (u == v)
               for u, v in product(range(m), repeat=2))
    assert 2 < m   # If q is known, one bit at each end suffices.
    diff = [F((u % 4) != (v % 4), 2)
            for u, v in product(range(m), repeat=2) if u != v]
    assert mean(diff) == F(2, 5) and min(diff) == 0
    for j in (4, 7, 64):
        n = 4**j
        radix = 2**(25*j)
        for fill in (1, 2**(75*j)):
            budget = fill*radix//n
            entries = fill*(n//32)*radix
            assert 2*entries <= budget*(budget-1)
    print("early query, random stranger and actual qT sizes with and without fill")


if __name__ == "__main__":
    quantum()
    pairs()
    controls()
