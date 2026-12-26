"""C1. Односторонние секущие (Ск21–23,35,38), только рациональные числа.

Один свободный узел и все исходящие положительные рёбра в четырёх
измерениях. Зависимость фона от двух координат не ограничивает пробы.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, permutations, product
from math import isqrt

D = range(4)
ETA = (1, -1, -1, -1)
PLANES = tuple(combinations(D, 2))
ORIGIN = (0,) * 4
I = tuple(tuple(Q(i == j) for j in D) for i in D)
ZERO = tuple((Q(0),) * 4 for _ in D)


def tr(a):
    return tuple(zip(*a))


def dot(v, w):
    assert len(v) == len(w)
    return sum((x*y for x, y in zip(v, w) if x and y), Q(0))


def mul(a, b):
    columns = tr(b)
    return tuple(tuple(dot(row, col) for col in columns) for row in a)


def add(a, b, c=1):
    return tuple(tuple(x+c*y for x, y in zip(v, w)) for v, w in zip(a, b))


def scale(a, c):
    return tuple(tuple(c*x for x in row) for row in a)


@lru_cache(maxsize=8192)
def inverse(a):
    tab = [list(row + unit) for row, unit in zip(a, I)]
    det = Q(1)
    for i in D:
        t = next(k for k in range(i, 4) if tab[k][i])
        if t != i:
            tab[i], tab[t] = tab[t], tab[i]
            det = -det
        d = tab[i][i]
        det *= d
        tab[i] = [x/d for x in tab[i]]
        for k in D:
            if k != i and tab[k][i]:
                m = tab[k][i]
                tab[k] = [x-m*y for x, y in zip(tab[k], tab[i])]
    return det, tuple(tuple(row[4:]) for row in tab)


def cayley(k):
    return mul(inverse(add(I, k, Q(-1, 2)))[1], add(I, k, Q(1, 2)))


def change(x, r, sign):
    return tuple(v+sign*(i == r) for i, v in enumerate(x))


def snap(x, n):
    return Q((2*n*x.numerator+x.denominator)//(2*x.denominator), n)


def cusp(x):
    """Нечётная, линейна между соседними узлами 2**(-j)."""
    if not x:
        return Q(0)
    u, j = abs(x), 0
    while u < Q(1, 2):
        u *= 2
        j += 1

    def b(i):
        return Q(1, 2**(5+(2*i+4)//5))

    return (1 if x > 0 else -1)*((2*u-1)*b(j)+(2-2*u)*b(j+1))


def frame(t, rotate=False):
    a, b = (1, 2) if rotate else (0, 3)
    s = -ETA[a]*ETA[b]
    den = 1-s*t*t
    out = [list(row) for row in I]
    out[a][a] = out[b][b] = (1+s*t*t)/den
    out[a][b], out[b][a] = 2*t/den, 2*s*t/den
    return tuple(map(tuple, out))


def base_e(a):
    return ((Q(0), Q(0), a, Q(0)), (a*a, Q(0), Q(0), Q(0)),
            (a, a, Q(0), Q(0)), (Q(0), Q(0), Q(0), a))


def reading(n, case, offset=(0, 0)):
    """Фон до и после однократного округления. Индексы строк e внутренние."""
    h, m = Q(1, n), n**6

    def size(u):
        return 1+u/3 if case == 'matter' else Q(1)

    @lru_cache(None)
    def gauge(x):
        if case in ('names', 'checker'):
            return I
        return frame(cusp(h*(x[0]+offset[0]))+h*(x[1]+offset[1])/64, case == 'rotation')

    @lru_cache(None)
    def node(x):
        a = size((x[0]+offset[0])*h)
        # У плоского и неплоского примеров разные продольные столбцы.
        base = base_e(a) if case == 'matter' else tr((I[1], (Q(0), Q(1), Q(1), Q(0)), I[0], I[3]))
        e = mul(gauge(x), base)
        if case == 'names':
            f, g = cusp(h*(x[0]+offset[0])), cusp(h*(x[0]+x[1]+sum(offset)))
            e = add(e, (ZERO[0], (f+g, g, Q(0), Q(0)), ZERO[2], ZERO[3]))
        y = tuple(-4*v/(3*a**3) if case == 'matter' else Q(0) for v in I[1])
        ell = 1+Q((-1)**((x[0]+offset[0]) % 2), isqrt(n)) if case == 'checker' else a
        return tuple(snap(u, m) for row in e for u in row) + (snap(ell, m),) + tuple(snap(u, m) for u in y)

    @lru_cache(None)
    def link(x, r):
        other = change(x, r, 1)
        k = ZERO
        if case == 'matter':
            a = size(h*(x[0]+offset[0]+Q(r == 0, 2)))
            col = tr(base_e(a))[r]
            k = tuple(tuple(2*h*(col[i]*I[1][j]+I[1][i]*col[j]*ETA[j])/(3*a**3)
                            for j in D) for i in D)
        rot = mul(mul(gauge(x), cayley(k)), inverse(gauge(other))[1])
        k = scale(mul(add(rot, I, -1), inverse(add(rot, I))[1]), 2)
        assert all(k[i][j]*ETA[i]+k[j][i]*ETA[j] == 0 for i in D for j in D)
        return tuple(snap(k[i][j], m) for i, j in PLANES)

    return node, link


def stencil():
    """Все вхождения узла или его рёбер. Никаких периодических копий пробы."""
    for r, t in permutations(D, 2):
        for s, u in product((-1, 1), repeat=2):
            for a, b in product((0, 1), repeat=2):
                start = change(change(ORIGIN, r, -a*s), t, -b*u)
                x = start
                route = []
                for axis, move in ((r, s), (t, u), (r, -s), (t, -u)):
                    z = change(x, axis, move)
                    route.append((x, z, axis, move, x if move == 1 else z))
                    x = z
                assert x == start
                yield start, r, t, s*u, tuple(route)


def unpack(node):
    return tuple(node[i:i+4] for i in range(0, 16, 4)), node[16], node[17:]


def skew(values):
    a = [list(v) for v in ZERO]
    for (i, j), w in zip(PLANES, values):
        a[i][j], a[j][i] = w, -ETA[i]*ETA[j]*w
    return tuple(map(tuple, a))


def probe(n, case, defect=False, offset=(0, 0)):
    """Считаем h^{-4}(Ŵ(x+δ)-Ŵ(x))/δ. Знак цены противоположен."""
    h, m, threshold = Q(1, n), n**6, n**12
    node, link = reading(n, case, offset)

    @lru_cache(None)
    def edge(left, right, r, move, k):
        e, ell, _ = unpack(left)
        f, unit, _ = unpack(right)
        b = scale(cayley(scale(skew(k), move)), unit/ell)
        v = tr(mul(b, f))[r]
        return tuple(b[i]+(move*h*(e[i][r]+v[i])/2,) for i in D)+((0, 0, 0, 0, 1),)

    @lru_cache(maxsize=32768)
    def circuit(edges):
        return mul(mul(edges[0], edges[1]), mul(edges[2], edges[3]))[:4]

    @lru_cache(None)
    def data(source):
        e, _, y = unpack(source)
        det, inv = inverse(e)
        assert det > 0
        z = tuple(tuple(v*sgn for v, sgn in zip(row, ETA))+(dot(y, row),) for row in inv)
        # Здесь хранятся столбцы Z. Первые четыре компоненты имеют знаки η.
        return det, inv, z

    @lru_cache(maxsize=32768)
    def cost(source, r, t, top):
        det, inv, z = data(source)

        def component(i, j):
            v = tuple(dot(row, z[j]) for row in top)
            assert max(map(abs, v)) < 8
            return dot(inv[i], tuple(snap(x, threshold) for x in v))

        return det*(component(r, t)-component(t, r))

    def shifted(values, idx, amount):
        return values[:idx]+(values[idx]+amount,)+values[idx+1:]

    def term(w, a, test=None, delta=0):
        start, r, t, parity, path = w

        def local(x):
            v = node(x)
            if test is not None and x == ORIGIN:
                kind, label, idx = test
                if kind == 'e' or (kind == 'node' and label == a):
                    v = shifted(v, idx, delta)
            return v

        def wire(x, axis):
            v = link(x, axis)
            if defect and a == 0 and x == ORIGIN and axis == 1:
                v = shifted(v, 0, h)
            if test is not None and x == ORIGIN and test[:2] == ('K', a) and test[2]//6 == axis:
                v = shifted(v, test[2] % 6, delta)
            return v

        edges = tuple(edge(local(x), local(z), axis, move, wire(base, axis))
                      for x, z, axis, move, base in path)
        return parity*cost(local(start), r, t, circuit(edges))

    paths = list(stencil())
    assert len(paths) == 4*48
    tests = [('e', None, i) for i in range(16)]
    for a in (0, 15):
        tests.extend(('node', a, i) for i in range(16, 21))
        tests.extend(('K', a, i) for i in range(24))
    initial = {(idx, a): term(w, a) for idx, w in enumerate(paths) for a in (0, 15)}
    out = {}
    for test in tests:
        kind, label, idx = test
        scope = []
        for k, w in enumerate(paths):
            if kind == 'K' and not any(origin == ORIGIN and axis == idx//6
                                       for _, _, axis, _, origin in w[-1]):
                continue
            if kind == 'node' and idx > 16 and w[0] != ORIGIN:
                continue
            for a in ((0, 15) if kind == 'e' else (label,)):
                scope.append((w, a, initial[k, a]))
        assert len(scope) == (384 if kind == 'e' else 192 if kind == 'node' and idx == 16 else 48)
        for sign in (-1, 1):
            delta = Q(sign, m)
            diff = sum(term(w, a, test, delta)-c for w, a, c in scope)
            out[test, sign] = diff/(32*h*h*delta)
    assert len(out) == 148
    return out


if __name__ == '__main__':
    print('max |ΔŴ/(h^4 Δ)| at the origin, 74 coordinates, both signs, M=n^6, T=n^12')
    print('case          n      e(32)       ell,y(20)    K(96)       all(148)')
    for case in ('boost', 'matter', 'rotation', 'names', 'checker', 'defect'):
        maxima = []
        for n in ((16, 64, 256) if case in ('boost', 'matter') else (64,)):
            rows = probe(n, 'boost' if case == 'defect' else case, case == 'defect')
            peak = max(map(abs, rows.values()))
            maxima.append(peak)
            groups = [max(abs(v) for (test, _), v in rows.items() if test[0] == kind)
                      for kind in ('e', 'node', 'K')]
            print(f'{case:10} {n:4}   ' + '   '.join(f'{float(v):.6e}' for v in groups+[peak]), flush=True)
        if case == 'defect':
            assert peak > Q(1, 10)
        elif case == 'matter':
            assert maxima[0] > maxima[1] > maxima[2] > 0
        else:
            assert max(val*size**4 for val, size in zip(maxima, (16, 64, 256) if len(maxima) == 3 else (64,))) < 100

    print('matter at u=1/8, v=1/16, all 148 comparisons')
    previous = None
    for n in (16, 64, 256):
        sample = probe(n, 'matter', offset=(n//8, n//16))
        peak = max(map(abs, sample.values()))
        assert 0 < peak and (previous is None or peak < previous)
        previous = peak
        print(f'n={n:3}  {float(peak):.6e}', flush=True)
