#!/usr/bin/env python3
"""Two independent scalar fields on a nonstationary Brinkmann background.

This sample is generated directly from the continuum coframe and its connection.
It does not solve a fitted finite system. Compare the paid integer responses for
both signs of every coordinate. The controls remove one scalar at a time and
recompute its auxiliary vector and connection, holding the metric fixed.
"""
from functools import lru_cache
from math import isqrt
from review_474 import Q, check, independent

SLOPES = Q(1, 4), Q(-1, 5)


def solution(n, keep):
    m = n**6

    def rnd(v):
        return (m*v+Q(1, 2))//1

    @lru_cache(None)
    def raw(point):
        # Independent of v. The tested node is u=0, x=3/(2n), y=-1/(2n).
        # The metric uses both intended sources even on the controls.
        u, _, x, y = (Q(i+j, 2*n) for i, j in zip(point, (0, 0, 3, -1)))
        w = [a/(1+a*u) for a in SLOPES]
        q = Q(3, 4)*sum(b*b for b in w)
        f = 4*x*y+q*(x*x+y*y)
        fx, fy = 4*y+2*q*x, 4*x+2*q*y
        z = [0]*74
        z[0], z[4] = rnd(Q(1, 2)+f), rnd(-Q(1, 2)+f)
        for i in (1, 5, 10, 15):
            z[i] = m
        for i in (0, 1):
            a, t = (SLOPES[i], w[i]) if keep[i] else (Q(0), Q(0))
            z[64+i] = rnd(1+a*u)
            z[66+4*i] = z[67+4*i] = rnd(4*t)
            b = 16+24*i
            # omega_u = L(grad f) - t B, omega_v=0, omega_I=L(t E_I)
            z[b:b+6] = [rnd(v/n) for v in (-t, fx, fy, -fx, -fy, Q(0))]
            z[b+13], z[b+15] = rnd(t/n), rnd(-t/n)
            z[b+20], z[b+22] = rnd(t/n), rnd(-t/n)
        return tuple(z)
    return raw


def main():
    for keep in ((True, True), (False, True), (True, False), (False, False)):
        defect = sum((3*a*a for a, enabled in zip(SLOPES, keep) if not enabled), Q(0))
        for n in (64, 256, 1024, 4096):
            T = n**12*isqrt(n)
            cap = Q(9, 8*isqrt(n))
            rows, = independent(n, solution(n, keep), (T,))
            errors = [max(abs(v-{1:-defect, 5:defect}.get(k, 0)) for v in pair)
                      for k, pair in enumerate(rows)]
            other = max(errors[:16]+errors[64:])
            links = max(errors[16:64])
            bad = [(k, s) for k, row in enumerate(rows)
                   for v, s in zip(row, (-1, 1)) if abs(v) > cap]
            print(f'n={n} keep={keep} defect={defect} cap={cap} '
                  f'node_err={float(other):.6g} link_err={float(links):.6g} '
                  f'fails={bad}', flush=True)
            check(len(rows)==74 and other*n**2 < 100 and links*n < 100, 'convergence test')
            check(bad == ([(k, s) for k in (1, 5) for s in (-1, 1)] if defect > cap else []),
                  'scalar control')


if __name__ == '__main__':
    main()
