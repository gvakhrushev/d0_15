"""Д18. Проекция двух мерок, поправка метрики и исходные 74 пары целых цен."""
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import factorial, isqrt
from pathlib import Path
import sys

import sympy as sp

SOURCE = Path(__file__).resolve().parents[4] / "d0_gr_2026-11-18/followups/2026-12-18"
sys.path.insert(0, str(SOURCE))
import check_gr_execution as old  # noqa: E402

BASES = [sp.Matrix(b.astype(int).tolist()) for b in old.scene.old.bases]
MARKS = old.late_marker_table()
IDENT = sp.eye(4)
C, MEAN = Q(1, 32), Q(1, 3)
A = Q(4, 3)
assert A*A == 2*(1-MEAN**2)
RHO = 3*C*C/2
UNIT = (Q(3, 5), Q(4, 5))
FIRST = (Q(1), Q(0))
SCALE = 2**320


def identities():
    u = sp.Symbol("u")
    b, f, F = (sp.Function(x)(u) for x in ("b", "f", "F"))
    q, rho = sp.symbols("q rho")
    a = b+b*f-2*b.diff(u)*F
    r = a.diff(u, 2)+(rho+q)*a
    r = r.subs({b.diff(u, 3): -rho*b.diff(u), b.diff(u, 2): -rho*b,
                f.diff(u, 2): -q, F.diff(u, 2): f.diff(u), F.diff(u): f},
               simultaneous=True)
    assert sp.expand(r-4*rho*b*f-q*(a-b)) == 0
    print("Radius correction leaves exactly 4 rho b f + q (b_j-b).")


def coefficients(k, v, weights):
    assert sum(x*x for x in v) == sum(x*x for x in weights) == 1
    w = -v[1], v[0]
    sig = []
    q = defaultdict(Q)
    for a in range(2):
        wave = {0: C*MEAN*UNIT[a], k: C*A*w[a]*weights[0], 2*k: C*A*w[a]*weights[1]}
        sig.append(wave)
        for i, s in wave.items():
            for j, t in wave.items():
                q[i+j] += 3*s*t/4
                q[abs(i-j)] += 3*s*t/4
    assert q.pop(0) == RHO and all(k <= i <= 4*k for i in q)
    assert sum(map(abs, q.values())) < 1
    assert all(sum(v[a]*sig[a][i] for a in range(2)) == 0 for i in (k, 2*k))
    assert sum(v[a]*sig[a][0] for a in range(2)) == C*MEAN*sum(x*y for x, y in zip(v, UNIT))
    return sig, dict(q)


def nearest(x):
    return (2*x.numerator+x.denominator)//(2*x.denominator)


def fixed(x):
    return Q(nearest(x*SCALE), SCALE)


@lru_cache(None)
def series(x, stride, offset=0):
    # cos sqrt(-x), sin sqrt(-x)/sqrt(-x), exp x on the indicated intervals.
    assert abs(x) <= Q(1, 4) and stride in (1, 2) and offset in (0, 1)
    total, term = Q(1), Q(1)
    for i in range(1, 72):
        term *= x*Q(factorial((i-1)*stride+offset), factorial(i*stride+offset))
        total += term
    assert 2*abs(term*x) < Q(1, 2**330)
    return fixed(total)


def reader(n, k, v, weights, center, corrected=True):
    wave, q = coefficients(k, v, weights)
    m = n**6

    @lru_cache(None)
    def profile(j):
        u = Q(j, n)
        assert abs(u) <= Q(1, 8)
        cos = lambda i: series(-(i*u)**2, 2)
        sinc = lambda i: series(-(i*u)**2, 2, 1)
        slopes = [sum(s*cos(i) for i, s in a.items()) for a in wave]
        phi = [sum(s*u*sinc(i) for i, s in a.items()) for a in wave]
        b = series(-RHO*u*u, 2)
        db = -RHO*u*series(-RHO*u*u, 2, 1)
        if corrected:
            f = sum(s*cos(i)/i**2 for i, s in q.items())
            F = sum(s*u*sinc(i)/i**2 for i, s in q.items())
            b = b*(1+f)-2*db*F
        return slopes, phi, fixed(b)

    def rounded(z):
        # Ошибка всех входов по рядам и арифметике до финального округления < 2^-290.
        err = Q(1, 2**290)
        assert nearest(m*(z+err)) == nearest(m*(z-err))
        return nearest(m*z)

    @lru_cache(None)
    def read(x):
        j = center+x[0]//2
        slopes, phi, b = profile(j)
        row = [0]*74
        row[:2] = m, m//2
        row[4:6] = -m, m//2
        row[10] = row[15] = rounded(b)
        for a in (0, 1):
            def slope(t):
                return profile(t)[0][a]

            def diff(t):
                return slope(t+1)+slope(t-1)-2*slope(t)

            row[64+a] = rounded(series(fixed(phi[a]), 1))
            row[66+4*a:68+4*a] = (rounded(2*slopes[a]),)*2
            start = 16+24*a
            long = (slope(j)+slope(j+1))/2-3*(diff(j)+diff(j+1))/8
            row[start] = rounded(-long/n)
            db = (profile(j+1)[2]-profile(j-1)[2])/2
            cross = (db+b*(slope(j+1)+slope(j-1))/(2*n))/2
            for i in (2, 3):
                pos = start+6*i+i-1
                row[pos] = rounded(cross)
                row[pos+2] = rounded(-cross)
        assert all(type(z) is int and abs(z)+1 < 8*m for z in row)
        return tuple(row)
    return read


def price(n, read):
    t = n**12*isqrt(n)
    rows = old.issued_differences(n, read, MARKS, widths=(n**6, t))
    assert len(rows) == 74 and all(len(r) == 2 for r in rows)
    gain = 32*(2*t)**4//n**8
    last = 16*2*288*(16*t)**3*(n//16)**4
    assert Q(last, gain) == Q(9, 8*isqrt(n))
    return [tuple(i for i, row in enumerate(rows) if abs(row[s]) > last) for s in range(2)]


def transport(n, read):
    m = n**6

    @lru_cache(None)
    def node(x, a):
        r = read((x, 0, 0, 0))
        return sp.Matrix(4, 4, r[:16])*sp.Rational(r[64+a], m*m)

    @lru_cache(None)
    def edge(x, a, i, sign):
        p = 16+24*a+6*i
        step = sign*int(i == 0)
        letters = read((x+step, 0, 0, 0))[p:p+6]
        angle = sum((v*g for v, g in zip(letters, BASES)), sp.zeros(4))
        link = (2*m*IDENT-sign*angle).inv()*(2*m*IDENT+sign*angle)
        return node(x, a).inv()*link*node(x+2*step, a), x+2*step

    def word(a, path):
        u, x = IDENT, 0
        for i, sign in path:
            v, x = edge(x, a, i, sign)
            u = u*v
        return u
    return word


def run(n, k):
    for v, weights, center in ((FIRST, FIRST, 0), (UNIT, UNIT, n//(32*k))):
        read = reader(n, k, v, weights, center)
        finer = reader(4*n, k, v, weights, 4*center)
        assert price(n, read) == [(), ()]
        first, child = transport(n, read), transport(4*n, finer)
        for a in range(2):
            for i, l in permutations(range(4), 2):
                for s, t in product((1, -1), repeat=2):
                    z = first(a, ((i, s), (l, t)))+first(a, ((l, -t), (i, -s)))-2*IDENT
                    assert n**2*max(map(abs, z)) < 4*k
            for i in range(4):
                path = ((i, 1),)
                err = first(a, path)-child(a, 4*path)
                assert n**2*max(map(abs, err)) < 4*k
    print(f"n={n}, k={k}: 2x148 sides, 2x96 S, 2x8 child products at fixed profile.")
    if n == 4**12:
        rejected = price(n, reader(n, k, FIRST, FIRST, 0, False))
        print("No metric correction:", rejected)
        assert rejected == [(1, 5), (1, 5)]


if __name__ == "__main__":
    identities()
    assert 1/MEAN**2 == 9
    print(f"Ric_uu={3*C*C} T_uu={3*(C*MEAN)**2} C_uu={C*C*(1-MEAN**2)} kappa=9.")
    for level, freq in ((4**6, 8), (4**9, 32), (4**12, 128)):
        run(level, freq)
