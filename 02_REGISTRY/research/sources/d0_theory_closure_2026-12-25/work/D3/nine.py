"""Д3. Девять показаний в исходной таблице tr(uv).
Проверяем обе стороны всех 749 букв в одном месте и два разбиения адресов.
Все конечные показания, Кэли, выдача и пороги считаются целыми числами.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import factorial, gcd, isqrt

import numpy as np


N = 9
AX = range(N)
PAIRS = tuple(combinations(AX, 2))
ROT = len(PAIRS)
ORIGIN = (0,)*N
UNIT = np.eye(N, dtype=object)
# 01 00 10 11 12 22 21 02 20
NAMES = ("01", "00", "10", "11", "12", "22", "21", "02", "20")
REV = (2, 1, 0, 3, 6, 5, 4, 8, 7)
ETA = UNIT[list(REV)]
V = UNIT.copy()
for i, j in ((0, 2), (4, 6), (7, 8)):
    V[j, i] = -1
    V[i, j] = 1
TIMES = (0, 4)
POWER = (0, 14, 1, 0, 0, 14, 1, 0, 0)
BASE = (0, 0, 0, 0, 4, 4, 4, 0, 0)
assert (V.T@ETA@V == np.diag((-2, 1, 2, 1, -2, 1, 2, -2, 2))).all()


def root15(x):
    lo, hi = 0, 1 << ((x.bit_length()+14)//15)
    while lo+1 < hi:
        m = (lo+hi)//2
        if m**15 <= x:
            lo = m
        else:
            hi = m
    assert lo**15 <= x < (lo+1)**15
    return lo


@lru_cache(None)
def rnd(c, t=Q(1), k=0):
    # floor(c * t**(k/15) + 1/2). Negative half goes up, too.
    if not c or not k:
        return (2*c.numerator+c.denominator)//(2*c.denominator)
    u = (2*abs(c))**15*t**k
    r = root15(u.numerator//u.denominator)
    if c < 0:
        r = -r-int(r**15 != u)
    return (r+1)//2


def det_adj(x):
    # Newton identities, the last matrix before det is adj(x).
    b = UNIT
    for i in range(1, N+1):
        v = x@b
        c, rem = divmod(sum(v.diagonal()), i)
        assert rem == 0
        if i == N:
            return c, b
        b = c*UNIT-v


def reduce_pair(a, d):
    assert d > 0
    g = gcd(d, *a.flat)
    return a//g, d//g


def shift(x, r, s):
    z = list(x)
    z[r] += s
    return tuple(z)


def loops():
    # Four corners, both orders, four incident faces for each pair.
    for i, j in PAIRS:
        for a, b in product((1, -1), repeat=2):
            v = [ORIGIN, shift(ORIGIN, i, a), None, shift(ORIGIN, j, b)]
            v[2] = shift(v[1], j, b)
            for start, order in product(range(4), (1, -1)):
                path = []
                for u in range(4):
                    x, y = [v[(start+order*w)%4] for w in (u, u+1)]
                    r, = [r for r in AX if y[r] != x[r]]
                    path.append((x, r, y[r]-x[r]))
                yield tuple(path)


LOOPS = tuple(loops())
assert len(set(LOOPS)) == len(LOOPS) == 1152
assert det_adj(V)[0] == 8


def incident(path, r):
    return any(j == r and x == (ORIGIN if sign == 1 else shift(ORIGIN, j, 1))
               for x, j, sign in path)


ANGLES = [tuple(p for p in LOOPS if incident(p, r)) for r in AX]
START = tuple(p for p in LOOPS if p[0][0] == ORIGIN)
assert all(len(v) == 128 for v in ANGLES) and len(START) == 288


def experiment(n, short=False):
    M = n**6
    T = 2835*n**17*isqrt(n)
    L = 16*T
    nD = (n//16)**N
    cut = Q(9, 8*isqrt(n))
    assert n % 16 == 0 and isqrt(n)**2 == n
    c = N*(N-1)*factorial(N)*8**(N-1)//2
    assert cut == Q(c*nD*n**8, T)
    # One aggregate of d=f addresses, with c=f and with c=-f.
    groups = 2
    G = 16*N*(N-1)*factorial(N)*L**(N-1)*nD
    empty = ('_', 0, 0)

    def time(x, j):
        return Q(n+x[j], n)

    @lru_cache(None)
    def node(x, a):
        e, tt = V.copy(), TIMES[a]
        for j in AX:
            e[:, j] *= rnd(M, time(x, BASE[j]), POWER[j])
        u = rnd(M, time(x, tt), 1)
        y = V[:, tt]*rnd(-Q(7*M, 15)/time(x, tt))
        return e, u, y

    @lru_cache(None)
    def vertex(x, a, edit):
        if x != ORIGIN and edit != empty:
            return vertex(x, a, empty)
        e, u, y = node(x, a)
        e, y = e.copy(), y.copy()
        kind, index, sign = edit
        if kind == 'e':
            e.flat[index] += sign
        elif kind == 'l' and a == index:
            u += sign
        elif kind == 'y' and a == index//N:
            y[index % N] += sign
        assert 0 < u < 8*M and max(abs(e).flat) < 8*M and max(abs(y)) < 8*M
        d, adj = det_adj(e)
        assert d > 0
        z = np.vstack((M*ETA, y)) @ adj.T
        return e, u, adj, reduce_pair(z, d)

    @lru_cache(None)
    def angular(x, a, r):
        # K eta = h times a_r times skew(v_r, ...); no coefficient
        # depends on the r-coordinate when its wedge factor is nonzero.
        z = V[:, TIMES[a]]*(-Q(1, 30*n)/time(x, TIMES[a]))
        z += V[:, BASE[r]]*(-Q(POWER[r], 30*n)/time(x, BASE[r]))
        p = np.outer(V[:, r], z)
        raw = p-p.T
        return tuple(rnd(M*raw[i, j], time(x, BASE[r]), POWER[r]) for i, j in PAIRS)

    @lru_cache(None)
    def cayley(angles, s):
        assert max(map(abs, angles)) < 8*M
        k = np.zeros((N, N), dtype=object)
        for (i, j), value in zip(PAIRS, angles):
            k[i, REV[j]], k[j, REV[i]] = s*value, -s*value
        d, b = det_adj((2*M)*UNIT-k)
        return reduce_pair(b@((2*M)*UNIT+k), d)

    @lru_cache(None)
    def edge(x, r, s, a, edit):
        base = x if s == 1 else shift(x, r, -1)
        y = shift(x, r, s)
        kind, index, sign = edit
        vary = kind == 'K' and index//ROT == N*a+r and base == ORIGIN
        if edit != empty and not vary and not (kind in ('e', 'l') and ORIGIN in (x, y)):
            return edge(x, r, s, a, empty)
        angles = list(angular(base, a, r))
        if vary:
            angles[index % ROT] += sign
        R, d = cayley(tuple(angles), s)
        ex, lx = vertex(x, a, edit)[:2]
        ey, ly = vertex(y, a, edit)[:2]
        g = np.zeros((N+1, N+1), dtype=object)
        g[:N, :N] = 2*n*M*ly*R
        g[:N, N] = s*(d*lx*ex[:, r]+ly*(R@ey[:, r]))
        g[N, N] = 2*n*M*lx*d
        return reduce_pair(g, g[N, N])

    def loop(path, a, edit):
        x, r, s = path[0]
        _, t, u = path[1]
        _, _, adj, (z, d) = vertex(x, a, edit)
        # Both participating columns are checked before orientation.
        z = z[:, [r, t]]
        for v in reversed(path):
            g, den = edge(*v, a, edit)
            z, d = g@z, d*den
        assert max(abs(z[:N]).flat) < 8*d
        v = (2*T*z[:N]+d)//(2*d)
        score = s*u*(adj[r]@v[:, 1] - adj[t]@v[:, 0])
        assert type(score) is int
        return score

    @lru_cache(None)
    def baseline(path, a):
        return loop(path, a, empty)

    def label(step):
        _, j, side = step
        return NAMES[j][::side]

    def slopes(kind, index, sign):
        edit = (kind, index, sign)
        meters = (0, 1) if kind == 'e' else (index//{'K': N*ROT, 'l': 1, 'y': N}[kind],)
        paths = {'e': LOOPS, 'l': LOOPS, 'K': ANGLES[(index//ROT) % N], 'y': START}[kind]
        diff = marked = linked = 0
        for w in paths:
            for a in meters:
                add = loop(w, a, edit)-baseline(w, a)
                diff += add
                if len(set(NAMES[w[0][1]]+NAMES[w[1][1]])) == 2:
                    marked += add
                if label(w[0])[1] == label(w[1])[0]:
                    linked += add

        def row(d):
            return Q(sign*n*n*d, 32*T*M**(N-2))

        # Difference of integer counts before the common route factor.
        def count(d):
            k = 2**N*(T//M)**(N-1)*d
            assert k % groups == 0
            assert (abs(row(d)) <= cut) == (abs(k) <= groups*G)
            return k//groups

        total, part = count(diff), count(linked)
        need = 2*((max(0, abs(part)+abs(total-part)-G)+1)//2)
        norm = Q(need*groups*M*n, (2*T)**N)
        return row(diff), row(linked), norm, row(marked)

    def kindex(a, r, i, j):
        return (N*a+r)*ROT+PAIRS.index((i, j))

    seen = {}
    special = [kindex(a, 2, 0, 2) for a in (0, 1)]
    for kind, count in [('e', N*N), ('l', 2), ('K', 2*N*ROT), ('y', 2*N)]:
        indices = (special if kind == 'K' else []) if short else range(count)
        for index in indices:
            for s in (1, -1):
                seen[kind, index, s] = slopes(kind, index, s)
            edge.cache_clear()
            vertex.cache_clear()
        if not short:
            print('n', n, kind, 2*count, 'max %.8g' % float(max(
                abs(x[0]) for key, x in seen.items() if key[0] == kind)), flush=True)

    expected = 4 if short else 1498
    assert len(seen) == expected
    bad = sum(abs(x[0]) > cut for x in seen.values())
    assert not bad, (n, bad)
    for sign in (1, -1):
        # D^{02}=+1/2 in the basis of e: v_0 wedge v_2 divided by two
        # gives exactly one internal skew entry +1 at position 02.
        chosen = [seen['K', i, sign] for i in special]
        joint = (chosen[0][1]-chosen[1][1])/n
        two = (chosen[0][3]-chosen[1][3])/n
        assert abs(two+Q(2, 3)) < Q(1, n)
        assert abs(joint+Q(1, 5)) < Q(1, n)
        need = max(x[2] for x in chosen)
        assert need > 1 and max(abs(x[1]) for x in chosen) > cut
        print(n, 'sign', sign, 'bound', cut, 'passed', len(seen),
              'two %.10f' % float(two), 'linked %.10f' % float(joint), 'crossings %.8f' % float(need), flush=True)
    for func in (node, vertex, edge, angular, cayley, baseline, rnd):
        func.cache_clear()


if __name__ == "__main__":
    for n in (16, 64, 256, 1024):
        experiment(n, short=n != 64)
