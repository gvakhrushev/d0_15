#!/usr/bin/env python3
"""Finite replay. Outward bounds for the conditional first and exponential moments."""
import json
from fractions import Fraction as F
from math import factorial
from itertools import combinations

import check_common_cost as old
from check_paired import check, prior, I

HEAD = "e98dfccd619a21a2b5125110573afccb9034804c"
N = 32000000
D = F(".0012")
E = F(1, 10**8)
check(prior.blob(prior.HERE/'check_common_cost.py') ==
      'd344e5a8a3b2c4c29ac6e11e7d72c400a4fd3a8d', 'wrong source')


def ex_lower(x, terms=65):
    check(x > 0, 'positive argument')
    return sum(x**i/factorial(i) for i in range(terms))


def info(row, table, a):
    t = old.pressure(table, row, a)
    return [c+a*l-t for c, l in zip(table, row[1])]


def bounds(data, a):
    real, integer = old.least_real(data, a), old.least_integer(data, a)
    slack = [v+(0 if i in old.heavy else F(".01")) for i, v in enumerate(real)]
    sat = [info(row, real, a) for row in data]
    check(sat[5][0].lo <= 0 <= sat[5][0].hi and sat[0][0].lo > F(".34"),
          'saturated endpoint vs interior')
    for row, nominal in zip(data, sat):
        B = row[0][2]+row[0][5]
        for i, (new, before) in enumerate(zip(info(row, slack, a), nominal)):
            diff = (new-before)-F(".01")*(B-(1 if i in old.heavy else 0))
            check(diff.lo <= 0 <= diff.hi, 'slack identity')
        t = old.pressure(slack, row, a)-old.pressure(real, row, a)
        check(t.lo > 0 and t.hi < F(".0011"), 'actual price increase')
    for tab, low in ((integer, F(".65")), (slack, F(".0088"))):
        for row in data:
            f = info(row, tab, a)
            check(min(t.lo for t in f) > low and max(t.hi for t in f) < F("3.1"),
                  'common bounds')
            test = sum(s*t for s, t in zip(row[0], f))-row[2]
            check(test.lo <= 0 <= test.hi, 'unchanged GAIN')
    contrast = (data[-1][1][0]-data[-1][1][2])-(data[0][1][0]-data[0][1][2])
    check(contrast.hi < -F(".45"), 'full-history contrast')
    return [int(c.lo) for c in integer]


def inverse_bounds():
    # A finite binomial experiment, without floating-point 32M-fold products.
    check(4/ex_lower(N*D**2/2) < E, 'misclassification bound, doubled')
    lm = old.ell
    check(lm.lo > F(".48") and 2*lm.hi < F(".963"), 'both rates')
    # 2 exp(lambda f) <= 2 phi^7. Inverse perturbs both targets by <= input*eta.
    eta = E/(1-E)
    check(2*(1+old.ct.p.hi)**7 < 60, 'exponential ceiling')
    check(60*eta < F("1e-6") and F("3.1")*eta < F("4e-8"), 'Neumann bound')
    check((2-60*eta)*(1-F("4e-8")) > 1, 'positive Jensen reserve')
    for count, min_score, denom, ceiling in ((5, F(".64"), 33, 103),
                                             (12, F(".008"), 4200, 13021)):
        q = old.w[1]**count
        check(F(1, denom) < q.lo and q.hi <= F(1, 2**count), 'internal coin')
        check(ex_lower(F(".48")*min_score*2**count)/denom > 61, 'upper chord')
        check((F("3.1")+F("4e-8"))*denom < ceiling, 'bounded factual score')


if __name__ == '__main__':
    data = [old.inputs(1, 1160*j) for j in range(6)]
    mu = [sum(t for t, (x, y, _) in zip(row[0], old.bits) if x != y) for row in data]
    check(min((b-a).lo for a, b in combinations(mu, 2)) > D, 'separated archives')
    # X is independent of the mismatch on each of the additional tapes.
    for row, event in zip(data, mu):
        for bit in (0, 1):
            joint = sum(t for t, (x, y, _) in zip(row[0], old.bits) if x == bit and x != y)
            diff = joint-old.w[bit]*event
            check(diff.lo <= 0 <= diff.hi, 'independent coin')
    tables = {str(a): bounds(data, a) for a in (F(1), F(1, 2))}
    inverse_bounds()
    print(json.dumps(dict(draft=HEAD, names=6, integer_tables_by_alpha=tables,
                          strict_mu_gap_gt="0.0012", fresh_records=N, ledger_trials=N+1,
                          doubled_error_lt="1e-8", common_exponential_factor=2,
                          integer_coin_bits=5, integer_max_score_lt=103,
                          slack="0.01", slack_price_increase_lt="0.0011",
                          slack_coin_bits=12, slack_max_score_lt=13021,
                          saturated_nonnegative_classical_score=False,
                          full_string_contrast_per_alpha_gt="0.45",
                          product_BORN_selected=False, GR_closed=False),
                     sort_keys=True, indent=2))
