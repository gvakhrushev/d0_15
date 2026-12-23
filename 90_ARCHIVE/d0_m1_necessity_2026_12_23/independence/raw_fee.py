"""Use exact Z[p] arithmetic on both signals. Exercise real P-to-Q inputs
in two physically different socket cycles. Reapply the SAME fee table to
the whole record. Only the display of the logarithm uses decimal numbers.
"""
import json
from decimal import Decimal, localcontext
from itertools import combinations, product
from math import gcd

import numpy as np

from late import need


def power(i, j, k):
    return i+2*j+5*k, -i-3*j-8*k


def norm(u, v):
    return u*u-u*v-v*v


def multiply(x, y):
    a, b = x
    c, d = y
    return a*c+b*d, a*d+b*c-b*d


def factor_check():
    m = 2**20
    f = [norm(m-a, -b) for a, b in ((1, -1), (2, -3), (5, -8))]
    need(all(min(i, j) > 1 and gcd(i, j) == 1 for i, j in combinations(f, 2)),
         "pairwise coprime integral norms")
    for i, k in product(range(-31, 32), repeat=2):
        j = -i-k
        left = power(i, j, k)
        right = power(k, j, i)
        n = norm(*left)
        need(multiply(left, right) == (13*n, -21*n), "actual product is p^8 times norm")
        need((n == 0) == (i == k == 0), "no false equalities")
        u, v = left
        need((5*u+3*v, -7*u-4*v, 2*u+v) == (i, j, k), "inverse without rounding")
    return f


def labels(index):
    a = b = 1
    for _ in range(index):
        a, b = b, 3*b-a
    return a, -a-b, b


def display(n):
    height = labels(n)
    u, v = power(*height)
    need(norm(u, v) == 1, "norm-one discrepancy")
    with localcontext() as ctx:
        ctx.prec = 80 + 2*n
        p = (Decimal(5).sqrt()-1)/2
        first, second = [s + t*p for s, t in [power(*height), power(*height[::-1])]]
        j = [-(1 - p**k / (2**20)).ln() for k in (2, 4, 6)]
        price = sum(x*y for x, y in zip(j, height))
        even = (j[0]+j[2])/2-j[1]
        odd = (j[0]-j[2])/2
        approx = (even*(first+second)+odd*(first-second)/(1+2*p))/p**4
        size = -2*height[1]
        need(abs(approx-price) < Decimal("1e-62"), "two readings at actual scale")
        need(abs(first*second - p**8) < Decimal("1e-62"), "stable two readings")
        need(Decimal(1)/8 <= first*size <= 4*p**4, "inverse-height order")
        need(price > Decimal("1e-15")*size, "price direction survives")
        return dict(level=n, height=str(size), entry="%.12e" % first,
                    remainder="%.12e" % second, price="%.12e" % price)


def sockets():
    """One pair indicates a physical socket, a second one gives capacity.
    In the first order 0 feeds 1, in the second neither direction does.
    All test labels are physical coordinates. All lists may be offered.
    """
    width, count = 4, 16**4
    ix = np.arange(count, dtype=np.int64)
    numbers = 16**np.arange(width)
    b = (ix[:, None] // numbers) % 16
    aa = b % 4 == 0
    selected = ix[aa[:, 0] & (aa.sum(axis=1) == 1)]
    need(len(selected) == 4**width * 3**(width-1), "all occupied marker labels")
    original = np.roll(b, 1, axis=1) @ numbers
    swap = b[:, (0, 2, 1, 3)] @ numbers
    alternative = swap[original[swap]]
    need(np.array_equal(swap[swap], ix), "whole-word involution")
    need(all((p == ix).sum() == 16 for p in (original, alternative)),
         "same fixed count, same logical rotation")
    for p in (original, alternative):
        need(np.array_equal(p[p[p[p]]], ix), "same paid open names")
    n = 8
    a, middle, c = labels(n)
    need(a+c <= len(selected), "finite masks fit")
    f = np.zeros(count, dtype=int)
    f[selected[:a]] = -1
    f[selected[a:a+c]] = 1

    def table(p, g):
        # Sum the exact three coefficients for both directions. A common
        # change of code is undone on the wires after the actual payment.
        out = np.zeros((2, 3), dtype=np.int64)
        for direction, move in enumerate((p, np.argsort(p))):
            x, y = g[move], g
            toll = np.where(aa[x, 1], f[y], 0)
            need(np.all(toll[x == y] == 0), "f vanishes on P")
            out[direction] = np.bincount(toll[x != y]+1, minlength=3)
        return out

    original_cost, alt_cost = table(original, ix), table(alternative, ix)
    net = original_cost-alt_cost
    need(np.array_equal(net[0], (a, middle, c)) and np.all(net[1] == 0), "same two powers")
    need(np.array_equal(table(original, swap), alt_cost) and
         np.array_equal(table(alternative, swap), original_cost), "all three counters exchanged")
    # At both open entrances every ordered off-diagonal pair occurs once.
    # No term can be dropped by assuming the proper format at entry.
    for p in (original, alternative):
        need(np.array_equal(np.sort(p), ix), "complete open inputs")
    return dict(lists=count, open=count*(count-1), marked=len(selected), interior=net.tolist(),
                after_swap=(table(original, swap)-table(alternative, swap)).tolist())


if __name__ == "__main__":
    print(json.dumps(dict(norms=factor_check(), sockets=sockets(),
                          witnesses=[display(n) for n in (0, 8, 16, 40, 100)])))
