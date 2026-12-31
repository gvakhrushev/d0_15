"""Rational certificate for the finite parts of the exact ceiling argument.

The estimates for n >= 10**32 use Theorem 9.4 quoted in ROUNDING_RU.md.
This program does not prove that external theorem. It verifies the
constants, a simultaneous integer separation, and the remaining indices.
"""
from fractions import Fraction as F
from functools import lru_cache
import json

from check_continuation import SIZE, ZONES, check
from check_debit import fib, price, words
from check_shared import JOINT


GRID = 10**125
TERMS = 150
M = 10**32
START = 512
Q = 219408590305435814398587131681988259
A = 2811956830305797181476405423504470808


def isolate(poly, start):
    """Adjacent rational endpoints. Monotonicity is shown in the proof."""
    a, b = GRID*start, GRID*(start+1)
    check(poly(a) < 0 < poly(b), "initial signs")
    while a+1 < b:
        t = (a+b)//2
        if poly(t) < 0:
            a = t
        else:
            b = t
    check(poly(a) < 0 < poly(b), "final signs")
    return F(a, GRID), F(b, GRID)


@lru_cache(None)
def unit_log(x):
    """Bound log(x) by summing 2*atanh((x-1)/(x+1)) outwards."""
    check(1 <= x <= 2 and isinstance(x, F), "unit argument")
    u = (x-1)/(x+1)
    check(0 <= u <= F(1, 3), "series parameter")
    lo, hi = int(GRID*u), -((-GRID*u)//1)
    a, b, s, t = lo, hi, 0, 0
    for j in range(TERMS):
        k = 2*j+1
        s += 2*a//k
        t += -((-2*b)//k)
        a = a*lo*lo//(GRID**2)
        b = -((-b*hi*hi)//(GRID**2))
    check(3*GRID < 3**(2*TERMS+1), "tail under one grid point")
    return F(s, GRID), F(t+1, GRID)


def log(x):
    check(x >= 1, "positive reduced log")
    k = 0
    while x > 2:
        k, x = k+1, x/2
    l, h = unit_log(x)
    l2, h2 = unit_log(F(2))
    return l+k*l2, h+k*h2


def constants():
    p, ph = isolate(lambda v: v*v-v*GRID-GRID**2, 1)
    r, rh = isolate(lambda v: v**3-359*v*GRID**2-2574*GRID**3, 21)
    pl, pu = log(p)[0], log(ph)[1]
    check(pl > F(2, 5) and pu < 1, "log base")
    beta = 2*log(r)[0]/pu, 2*log(rh)[1]/pl
    bands = {}
    for z in ZONES:
        def num(x):
            return x*x-359+(33-SIZE[z])*x+words(z, 2)
        amp = num(r)/(3*rh*rh-359)
        high = num(rh)/(3*r*r-359)
        check(F(1, 2) < amp < high < 2, "amplitude")
        c, ch = (2*p-1)*amp**2, (2*ph-1)*high**2
        check(1 < c < ch < 10, "log of amplitude")
        l, h = log(c)[0]/pu-3, log(ch)[1]/pl-3
        check(-2 < l < h < -1 and h-l < F(1, 10**119), "band bracket")
        bands[z] = l, h
    check(12 < beta[0] < beta[1] < 13 and beta[1]-beta[0] < F(1, 10**119), "slope")
    return beta, bands


def large_constants():
    # D<=6, 1+log 6 < 3 and h'_j <= 1000 are justified in the text.
    c = 3*30**7*4**5*2*6**2*3*1000**3
    check(c < 10**26, "Matveev coefficient")
    check(10**26*(1+34*3)+12 < M//3, "large range")
    check(48*M < 10**34 and F(2, 3) < 1 and START < M, "cutoffs")
    check(200*F(2, 3)**START < F(1, 10), "relative error")
    check(2000*F(2, 3)**START < F(1, 2), "log comparison")
    return c


def middle(beta, bands):
    eps = F(1, 10**35)
    check(0 < Q < 10**36 and -eps < Q*beta[0]-A < Q*beta[1]-A < eps,
          "slope residue")
    check(M*eps+Q*10**5*F(2, 3)**START < F(1, 100), "uniform separation")
    floors = {}
    for z, (l, h) in bands.items():
        m = Q*l//1
        check(m+F(1, 10) < Q*l < Q*h < m+F(9, 10), "offset residue")
        floors[z] = m
    return floors


def small(beta, bands):
    count = 0
    for z, (l, h) in bands.items():
        check(price(z, 0) == 0 and h < -1, "zero is exceptional")
        for n in range(1, START):
            v = price(z, n)
            check(v == JOINT[z][n], "direct count vs recurrence")
            check(fib(v+2) < words(z, n)**2 <= fib(v+3), "Fibonacci threshold")
            check(v-1 < n*beta[0]+l < n*beta[1]+h < v, "ceiling at small depth", z, n)
            count += 1
    return count


def run():
    beta, bands = constants()
    return {"small_cases": small(beta, bands), "start": START, "middle_below": M,
            "q": Q, "numerator": A, "floors": middle(beta, bands),
            "matveev_prefactor_bound": large_constants()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
