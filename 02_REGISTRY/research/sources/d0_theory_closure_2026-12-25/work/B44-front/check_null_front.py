"""A2/B2. Bounded curvature jump with fixed nonzero null matter.
No floating-point numbers in the data, price or decisions.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import factorial, isqrt

from check_gain import basis, recorder, s, unit

SLOPES = (Q(1, 4), Q(-1, 8))
R = 3 * sum(t**2 for t in SLOPES)
ORIGIN = (0,) * 4
PLAIN = (1, 0, 0, 1)
SHEAR = (2, 1, 1, 1)


def nearest(x):
    return (2*x.numerator + x.denominator) // (2*x.denominator)


def series(m, x, stride):
    """Exp(x) or sum x^k/(2k)! with a certified remainder, rounded at m."""
    term = acc = Q(1)
    assert abs(x) <= 1
    for k in range(1, 100):
        term *= x * Q(factorial((k-1)*stride), factorial(k*stride))
        acc += term
        err = 2 * abs(term*x) / (k + 1)
        a = nearest(m * (acc - err))
        if a == nearest(m * (acc + err)):
            return a
    raise ArithmeticError("increase series precision")


def family(n, layer, change=PLAIN, jump=1, source=R, central=True):
    c, d, r, v = change
    assert c*v-d*r == 1 and c in (1, 2) and d in (0, 1)
    m = n**6

    @lru_cache(None)
    def node(t):
        u = Q(t, n)
        j = jump if t > 0 else 0
        return (series(m, j*u*u, 2), series(m, -(source+j)*u*u, 2),
                *(series(m, l*u, 1) for l in SLOPES))

    @lru_cache(None)
    def read(x):
        t = layer + (c*x[0]+d*x[1])//2
        a, b, l0, l1 = node(t)
        data = [0]*74
        u = m//2
        data[0:2] = ((2*c+r)*u, (2*d+v)*u)
        data[4:6] = ((-2*c+r)*u, (-2*d+v)*u)
        data[10], data[15] = a, b
        data[64], data[65] = l0, l1
        for k, slope in enumerate(SLOPES):
            # Conjugation by the fixed null basis. The 0-link is constant.
            begin = 16+24*k
            x0 = slope/n
            for j, count in enumerate((c, d)):
                val = (0, x0, 2*x0/(1+x0*x0/4))[count]
                data[begin+6*j] = nearest(-m * val)
            for j in (2, 3):
                diff = Q(node(t+1)[j-2]-node(t-1)[j-2], 2)
                if not central and not t:
                    diff = 0
                raw = (diff + x0*node(t)[j-2])/2
                pos = begin + 6*j + j-1
                data[pos], data[pos+2] = nearest(raw), nearest(-raw)
            data[66+4*k:68+4*k] = (nearest(2*m*slope),)*2
        assert all(type(a) is int and abs(a)+1 < 8*m for a in data)
        return tuple(data)
    return read


def compare(n, marks, read):
    m, t = n**6, n**12 * isqrt(n)
    slots = 16 * 192 * 3 * (16*t)**3 * (n//16)**4
    gain = 32 * (2*t)**4 // n**8
    assert Q(slots, gain) == Q(9, 8*isqrt(n))
    rows = recorder.issued_differences(n, read, marks, widths=(m, t))
    assert len(rows) == 74 and all(len(r) == 2 for r in rows)
    return [tuple(Q((-1)**(i+1)*v, gain) for i, v in enumerate(row)) for row in rows]


def predicate(n, rows):
    return [{j for j, r in enumerate(rows) if abs(r[s])*8*isqrt(n)>9}
            for s in (0, 1)]


def transport(n, read):
    m = n**6

    @lru_cache(None)
    def node(x, a):
        b = read(x)
        return s.Matrix(4, 4, b[:16]) * s.Rational(b[64+a], m*m)

    @lru_cache(None)
    def edge(x, a, i, sign):
        y = x[:i] + (x[i]+2*sign,) + x[i+1:]
        mid = x[:i] + (x[i]+sign,) + x[i+1:]
        p = 16+24*a+6*i
        K = sum((z*b for z, b in zip(read(mid)[p:p+6], basis)), s.zeros(4))
        U = (2*m*unit-sign*K).inv() * (2*m*unit+sign*K)
        return node(x, a).inv()*U*node(y, a), y

    def word(a, path):
        M, x = unit, ORIGIN
        for i, sign in path:
            J, x = edge(x, a, i, sign)
            M = M*J
        return M
    return word


def delivery(n, t, source=R):
    m1 = transport(n, family(n, t, source=source))
    m2 = transport(n*4, family(n*4, 4*t, source=source))
    bound = 0
    for a in (0, 1):
        for i, j in permutations(range(4), 2):
            for u, v in product((-1, 1), repeat=2):
                S = m1(a, ((i, u), (j, v))) + m1(a, ((j, -v), (i, -u))) - 2*unit
                bound = max(bound, n*n * max(map(abs, S)))
        for i in range(4):
            path = ((i, 1),)
            store = m1(a, path) - m2(a, 4*path)
            assert n*n * max(map(abs, store)) < 4
    assert bound < 16


def identity():
    # c=2,d=1. No value of any field is prescribed.
    f = Counter()
    for i, j in product((1, -1), repeat=2):
        f[2*i+j] += i*j
        f[i+j] -= 2*i*j
    b = Counter()
    for i, x in ((-1, 1), (0, -2), (1, 1)):
        for j, y in ((-2, 1), (0, -2), (2, 1)):
            b[i+j] += x*y
    assert b == f
    assert sum(k * max(0, j+1)**2 for j, k in b.items()) == -2
    z = Counter()
    for i in range(4):
        for j in range(4):
            z[2*(i-j)] += 1
    p = Counter()
    for k, v in z.items():
        for i, a in ((-2, 1), (0, -2), (2, 1)):
            p[k+i] += v*a
    assert {k: v for k, v in p.items() if v} == {-8: 1, 0: -2, 8: 1}
    print("D2 D1 - 2 D1² and refinement 4 verified. One-sided quadratic at t=1 gives -1/4.")


def verify_basis():
    F = s.Matrix([
        [1, s.Rational(1, 2), 0, 0],
        [-1, s.Rational(1, 2), 0, 0],
        [0, 0, 1, 0],
        [0, 0, 0, 1]])
    assert F.det() == 1
    assert F*s.diag(1, -1, 0, 0)*F.inv() == -basis[0]
    for i in (2, 3):
        N = unit[:, i]*unit[0, :] + unit[:, 1]*unit[i, :]
        assert F*N*F.inv() == (basis[i-1]-basis[i+1])/2
    print(f"Two lightlike gradients {SLOPES[0]}, {SLOPES[1]}. T_00={R}.")


def check_level(n, marks):
    tests = sorted({-n//8, n//8, *range(-4, 5)})
    sides = [compare(n, marks, family(n, t)) for t in tests]
    empty = [set(), set()]
    assert all(predicate(n, rows) == empty for rows in sides)
    worst = max(abs(v) for rows in sides for row in rows for v in row)
    assert n*worst < 1
    for t in (0, 1, n//8):
        delivery(n, t)
    print(f"n={n}, {len(tests)} layers x 148 below h, |S| < 16 h², four-child error < 4 h².")
    new = compare(n, marks, family(n, 1, SHEAR))
    assert all(15 in m for m in predicate(n, new))
    assert all(n*abs(v+Q(1, 4)) < 1 for v in new[15])
    smooth = compare(n, marks, family(n, 1, SHEAR, jump=0))
    assert predicate(n, smooth) == empty
    print(f"  shifted step, layer +1. Both edits of e33 reject, |D+1/4| < h. Smooth control passes.")
    for k in (-3, 2):
        delivery(n, 0, k*R)
        wrong = compare(n, marks, family(n, 0, source=k*R))
        assert all(abs(v-(1-k)*R/2) < Q(1, n) for v in wrong[1])
        assert all(abs(v+(1-k)*R/2) < Q(1, n) for v in wrong[5])
        misses = {1, 5} if k < 0 or n > 64 else set()
        assert predicate(n, wrong) == [misses, misses]
        print(f"  full S, k={k}, both signs reject original indices {sorted(misses)}.")
    if n == 4096:
        direct = compare(n, marks, family(n, 0, central=False))
        assert predicate(n, direct) == [{29, 31, 36, 38, 53, 55, 60, 62}]*2
        print("  omitting the central difference at the jump breaks eight raw K rows.")


if __name__ == "__main__":
    identity()
    verify_basis()
    markers = recorder.late_marker_table()
    for n in (64, 256, 4096):
        check_level(n, markers)
