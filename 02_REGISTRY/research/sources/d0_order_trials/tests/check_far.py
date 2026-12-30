#!/usr/bin/env python3
"""Exact controls for FAR_RU.md. Python standard library only."""
from fractions import Fraction as F
from math import floor
from itertools import product
from check_carry import check, LO, HI
from check_scene_price import price, N
from check_joint import fib, R1, P

D = F(1, 10)
ZERO = (0, F(0))
END = (0, F(1))


def estimate(pair):
    a, b = pair
    return min(a*LO+b, a*HI+b), max(a*LO+b, a*HI+b)


def corners(last):
    knots = {ZERO, END}
    for i in range(last+1):
        for t in (0, D):
            val = (-i, t-floor(t-i*LO))
            l, h = estimate(val)
            check(0 <= l <= h < 1, "cut")
            knots.add(val)
    seq = sorted(knots, key=estimate)
    for a, b in zip(seq, seq[1:]):
        check(estimate(a)[1] < estimate(b)[0], "disjoint phase bounds")
        yield a, b


def marks(a, last):
    def read(pair, rate):
        t = pair[0]*rate+pair[1]
        return tuple((floor(t+i*rate), (t+i*rate) % 1 < D)
                     for i in range(last+1))
    left, right = a
    middle = (0, (estimate(left)[1]+estimate(right)[0])/2)
    values = {read(pt, rate) for pt, rate in product([left, middle], [LO, HI])}
    check(len(values) == 1, "endpoints of the half-open cell")
    return values.pop()


def advance(v, L):
    """Explore all allowed clock actions; one edge at every move.
    Each age can be reached by a different activation time. The chosen
    run is idle. Future replays do not assume that their caller will wait.
    """
    states = {(0, 0, 0)}
    prices = [0]
    for i, (amt, permit) in enumerate(v[1:], start=1):
        states1 = set()
        diff = amt-v[i-1][0]
        for age, old, cost in states:
            ages = (0, 1) if age == 0 else (min(age+1, L),)
            for new in ages:
                for debt in ((0, 1) if new == L and permit else (0,)):
                    tick = diff+old-debt
                    check(5 <= tick <= 8, "charged transition")
                    states1.add((new, debt, cost+tick))
        states = states1
        check(all(w == amt-v[0][0]-q for _, q, w in states), "accumulated work")
        cheapest = min(w for _, _, w in states)
        check(cheapest == amt-v[0][0]-int(i >= L and permit), "computed quote")
        prices.append(cheapest)
    return prices


def contract(last):
    charges = [max(price(s, n) for s in range(3)) for n in range(last+1)]
    for i, need in enumerate(charges[1:], start=1):
        check(need+D < LO*i, "strict gap on the finite control")
    sizes = [1, 2, 5, 17, 53]
    loss = {L: [[0, F(0)] for _ in range(last)] for L in sizes}
    count = 0
    for x, y in corners(last):
        count += 1
        v = marks((x, y), last)
        for end in range(1, last+1):
            # Initial debt, if present, can only increase a window bill.
            paid = v[end][0]-int(v[end][1])
            for start in range(end):
                check(charges[end-start] <= paid-v[start][0], "cross-cut test")
        for L in sizes:
            start = advance(v, L)
            later = advance(v[1:], L)
            for n in range(last):
                gone = v[1][0]+later[n]-start[n+1]
                check(gone == int(n == L-1 and v[n+1][1]), "lost appointment")
                if gone:
                    loss[L][n][0] += y[0]-x[0]
                    loss[L][n][1] += y[1]-x[1]
    for L in sizes:
        check(all(a == 0 and b == (D if n == L-1 else 0)
                  for n, (a,b) in enumerate(loss[L])), "event measure")
    print("actual idle run and all clock choices:", count, "phase cells,", last,
          "steps. Exception exactly at L-1, mass 1/10, for L =", sizes)


def width():
    check(6408 < 1000*LO < 1000*HI < 6409, "rotation")
    check(F(17,38)+F(1,2000) < F(448,1000), "shift")
    check(min(min(N[n])/R1**n for n in [8,9,10]) > F("0.9445"), "counts")
    check(all(fib(m+2) <= F("1.1712")*P**m for m in (10,11)), "capacity")
    check(F("1.2401")**38 < P**17 and F("0.9445")*F("1.2401") > F("1.1712"), "power")
    def forbidden(i, j):
        a,b = sorted((6408*(j-i), 6409*(j-i)))
        return a-448 < 1000*(b//1000)
    bad = [{j for j in range(17) if forbidden(i,j)} for i in range(17)]
    check(max(map(len,bad)) == 8 and max(len(l|r) for l,r in product(bad,repeat=2)) == 16,
          "lap bound")
    # Two actual rotations can miss 16 dates under the numerical rule.
    # This is a control for the argument, not a lower bound for physical delays.
    rates = [LO,HI]
    def blind(length, start):
        return {j for j in range(length) if all((k*(j-start)) % 1 < F(17,38)
                                               for k in rates)}
    witnesses = [(i,j) for i,j in product(range(16), repeat=2)
                 if len(blind(16,i)|blind(16,j))==16]
    check(witnesses, "shorter rotation bound")
    print("17 positions, missed upper counts", list(map(len,bad)),
          "16-position mask control",witnesses[0])


def separate():
    # Same starting state for each paired alternative. A fresh all-window
    # device can issue the lower tariff; the fixed phase need not reach it.
    gap = F(19,20)
    for n in range(1,700):
        check(floor(LO*n+gap) == floor(HI*n+gap) > price(0,n), "fresh phase")
    # Non-stationary actual step or quotes; exact and sublinear deficits.
    for n in range(801):
        check(2+n-(n+1)==1, "single overcharge")
        check(1+n-((n+1)-1)==1,"expiring coupon")
        cost = lambda t: F(t)-1+F(1,t+1)
        check(1+cost(n)-cost(n+1)==F(1,(n+1)*(n+2)), "no positive quantum")
        from math import isqrt
        check(isqrt(n+1)-isqrt(n) == int(isqrt(n+1)**2 == n+1), "missing constant")
    print("negative controls: stationarity, initial preparation, quantum, bounded deficit")


if __name__ == '__main__':
    width()
    contract(64)
    separate()
