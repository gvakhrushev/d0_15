#!/usr/bin/env python3
"""Distinguish observed and possible future prices, then check whole optimal suffixes."""
from fractions import Fraction as F
from math import floor
from check_carry import check, LO, HI
from check_controls import prices
from check_joint import cap


def step_count(n):
    ways = [1, 1, 1]
    for _ in range(n):
        a, b, c = ways
        ways = [11*b+13*c, 9*a+13*c, 9*a+11*b]
    return ways


def initial():
    ways = step_count(28)[2]
    check(cap(179) < ways <= cap(180), "zone c, charge 178 plus two")
    check(27*LO - 173 > F(2, 125), "seven plus the lower reserve beats the next upper reserve")
    check(7 < LO+F(3, 4) and HI + 1 < 8, "positive phase interval for seven")
    print("zone c, first step 7, 28-step offer 178, residual > 2/125")


def simulate(theta, a, horizon, tariff):
    paid = [floor(theta+n*LO) for n in range(horizon+1)]
    check(paid == [floor(theta+n*HI) for n in range(horizon+1)], "clock ambiguity")
    check(paid[1] == 7 and paid[28] == 180, "actual payments")
    check(paid[a] <= theta + a*LO <= theta + a*HI <= paid[a]+F(1, 2000), "paid cut")
    # Fixed vertex sequence c,a,c,a,... . Each alternative starts with the
    # original history. No second grant at a date of its choosing.
    path = [20 if i % 2 == 0 else 0 for i in range(horizon+1)]
    offers = {}
    for i in range(horizon+1):
        best = paid[:i+1]
        offers[i, i] = 0
        for j in range(i+1, horizon+1):
            best.append(max(best[t]+tariff[j-t][path[t]] for t in range(j)))
            price = best[j]-paid[i]
            check(price <= paid[j]-paid[i], "admission of actual choice")
            check(best[j] == max(paid[t]+tariff[j-t][path[t]] for t in range(i+1)),
                  "full history and fixed path agree")
            offers[i, j] = price
    check(offers[0, 28] == 178 and paid[28]-offers[0, 28] == 2, "first offer")
    for i in range(horizon):
        for j in range(i+1, horizon+1):
            check(offers[i, j] <= paid[i+1]-paid[i]+offers[i+1, j], "pasting")
    good = set()
    for j in range(a+8, horizon+1):
        n = j-a
        m = floor(LO*n + F(1, 2000))
        if HI*n + F(1, 2000) < m+1 and min(step_count(n)) > cap(m+1):
            check(paid[j]-paid[a] == m, "integer cell")
            for i in range(a, j+1):
                check(paid[j]-paid[i] == offers[i, j], "lost an optimal suffix")
            good.add(j)
    return good


def synchronized():
    horizon = 112
    tariff = prices(horizon)
    check(tariff[28][20] == 178, "independent 33-vertex count")
    a, b = 1, 5
    left = simulate(F(5922, 10000), a, horizon, tariff)
    right = simulate(F(96, 100), b, horizon, tariff)

    def masks(t, good):
        return [{k for k in range(17) if i+k in good} for i in range(t+8, horizon-15)]

    x, y = masks(a, left), masks(b, right)
    check(min(map(len, x+y)) >= 9, "nine deadlines required")
    check(all(l & r for l in x for r in y), "no simultaneous duration")
    print("two clocks, all suffixes tested at", len(left), len(right),
          "endpoints,", len(x)*len(y), "overlapping deadline tests")


if __name__ == "__main__":
    initial()
    synchronized()
