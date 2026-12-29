"""Д18. Одно скалярное назначение репера, два места полной суммы."""
from functools import lru_cache
from itertools import product
from math import isqrt

import sympy as sp

from check_calibrated import O, center, signed
from check_parity import issuer, iv, primitive, integral, b_pair

Q = sp.Rational
gamma = iv.sqrt(iv.mpf(3)/2)/16
j = 8
n, M, T = 4**j, 2**(12*j), 2**(25*j)


def poly():
    x = sp.Symbol("x")
    p = sp.Integer(1)
    for k in range(1, 9):
        prev = p
        p = ((1-x*x)*sp.diff(p, x)-x*p).expand()
        assert sp.degree(p) == k and sp.gcd(p, prev) == 1
        assert sp.Poly(p).count_roots(-1, 1) == k
    print("sech: polynomials of orders 1..8, simple real roots inside (-1,1)")


def num(a):
    # Одна рациональная оценка с запасом на ширину интервала.
    den = n
    lo = int((den*a).a)
    assert abs(a*den-lo) < 2
    return Q(lo, den)


def rounding(x, parity):
    return 2*int(sp.floor((x-parity+1)/2))+parity


def sech(u):
    d = iv.exp(gamma*u)
    return 2*d/(1+d*d), -gamma*(d*d-1)/(d*d+1)


def select():
    cand = []
    for i in range(n//32, n//32+isqrt(n), 2):
        x = num(M*sech(iv.mpf(i)/n)[0])
        a = rounding(x, 0)
        cand.append((abs(x-a), i, a))
    d, i, a = min(cand)
    assert d+Q(2, n) < Q(1, 8)
    assert i % 2 == a % 2 == 0
    print("cell beginning at 1/32: chosen even layer", i, "distance < 1/8")
    return i, a


def stencils(i, a, height):
    anchor = primitive() if height else None

    @lru_cache(None)
    def data(t):
        u = (iv.mpf(i)+iv.mpf(t)/2)/n
        r, q = sech(u)
        def odd(x):
            return rounding(num(M*x), 1)
        old = [0]*74
        old[0:16:5] = [odd(r)]*4
        if t == 0:
            assert max(abs(M*r-a-1), abs(M*r-a+1)) < iv.mpf(9)/8
        if height:
            z = 128*u-1
            assert 3 < z < 4
            slope = b_pair(z, 2)
            phi = [v+w+iv.mpf([-1, 1])/2**125
                   for v, w in zip(anchor, integral(iv.mpf(3), z, 1, 2))]
        else:
            slope, phi = (iv.mpf(1)/16, iv.mpf(0)), (u/16, iv.mpf(0))
        for mark in range(2):
            p = rounding(num(M*iv.exp(phi[mark])), (1+t//2) % 2)
            k = odd((q+slope[mark])/n)
            y = odd(4*slope[mark]/r)
            old[64+mark] = p
            old[66+4*mark:68+4*mark] = [y, -y]
            for off in (0, 6, 13, 15, 20, 22):
                old[16+24*mark+off] = k
        return tuple(old)

    def stencil(side, bias):
        def read(x):
            t = x[0]+x[1]+2*bias
            raw = list(data(t))
            if t == 0:
                sign = side or (1 if x[3] >= 0 else -1)
                raw[0:16:5] = [a+sign]*4
            return tuple(raw)
        return read
    return stencil


def run():
    rec = issuer()
    markers = rec.late_marker_table()
    budget = 16*192*3*(16*T)**3*(n//16)**4
    i, a = select()
    for height in (0, 1):
        make = stencils(i, a, height)
        rows = {}
        tags = [(-1, 0), (1, 0), (0, 0), (0, 1), (0, -1)]
        for tag in tags:
            read = make(*tag)
            for mark in range(2):
                center(rec, n, read, mark)
            numbers = rec.issued_differences(n, read, markers, widths=(M, T))
            assert len(numbers) == 74 and all(len(row) == 2 for row in numbers)
            assert max(abs(z) for row in numbers for z in row) < budget
            rows[tag] = numbers
        r = Q(a-1, M)
        err = 0
        for mark, s in product(range(2), (-1, 1)):
            idx = 29+24*mark
            left, right = (rows[t, 0][idx][int(s > 0)] for t in (-1, 1))
            z = signed(Q(s*(right-left), 16*T**3*r**3))
            estimate = -r*r*z*isqrt(n)/96
            true_t = Q(n*make(-1, 0)(O)[36+24*mark], M)
            assert abs(z) < Q(1, 4)
            assert abs(estimate-true_t) < Q(1, n)
            err = max(err, abs(estimate-true_t))
        print("height", height, "five stencils, 2 x 48 central words, zero totals,",
              "148/148 each; error in either orientation x 10^9 rounded up", sp.ceiling(err*10**9))


if __name__ == "__main__":
    poly()
    run()
