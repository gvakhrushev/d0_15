#!/usr/bin/env python3
"""One prefix reader. Tiny exhaustive trees and exact joint deadline tests."""
from functools import lru_cache
from itertools import product
from fractions import Fraction as F
from check_carry import check
from check_joint import bills, cap, paths


@lru_cache(None)
def outcomes(i, j, b):
    # A leaf, or an internal node with edges of length 1 and 2.
    stop = {(int(i >= 0), int(j >= 0), 1)}
    if b < 2:
        return stop
    left, right = outcomes(i-1, j-1, b-1), outcomes(i-2, j-2, b-2)
    return stop | {(x+u, y+v, z+w) for (x, y, z), (u, v, w) in product(left, right)}


def fits(i, j, b, both, either, total):
    one, late = either - both, total - either
    return (both <= cap(i) and one + both*cap(j-i) <= cap(j)
            and late + one*cap(b-j) + both*cap(b-i) <= cap(b))


def tiny():
    count = 0
    for b in range(8):
        for j in range(b+1):
            for i in range(j+1):
                best = {}
                for x, y, z in outcomes(i, j, b):
                    for either in range(y+1):
                        for both in range(min(x, either)+1):
                            k = (both, either)
                            best[k] = max(z, best.get(k, 0))
                for m in range(1, cap(b)+2):
                    for either in range(m+1):
                        for both in range(either+1):
                            exact = best.get((both, either), 0) >= m
                            check(exact == fits(i, j, b, both, either, m), "tiny reader")
                            count += 1
    print(count, "tree capacity comparisons, deadlines through 7")


def frontier(t, n, expected):
    # At most n of the t orders on one side enter the selected subset.
    # A set of exactly n is used for an upper envelope, with all pairs.
    m, a, e = t*t, n*n, 2*t*n-n*n
    def first(s):
        return next(i for i in range(182) if fits(i, i, 181, s, s, m))

    b, c = first(a), first(e)
    check(a <= cap(b-1) and e <= cap(c-1), "each earlier set alone fits")
    pairs = []
    for i in range(b, c+1):
        j = next(k for k in range(c, 182) if fits(i, k, 181, a, e, m))
        if not pairs or j < pairs[-1][1]:
            pairs.append((i, j))
    check(pairs == expected and not fits(b, c, 181, a, e, m), "common reader")
    print("selected", n, "separate deadlines", b, c, "one reader", pairs)


def joint():
    walks = paths(14)
    t = walks[14][0]
    check(t == 5986628124149309434 and cap(180) < t*t <= cap(181), "whole table")
    check(max(walks[2]) - 1 <= cap(14), "long suffixes")
    for phase in (F(3,4), F(21,25), F(93,100)):
        r = bills(phase)
        check((r[1], r[3]) == (12, 38), "same first two deadlines")
        check(3 <= 6 < 18 and 3+3 <= 19 < 3+18, "only the two named returns survive")
    n = walks[9][1]  # start 0, fixed first 9, two specified returns ending at 9
    check(n == 1132283704288, "named tail")
    frontier(t, n, [(119, 154), (120, 153), (123, 152)])
    check(n < walks[10][0] == 26324532942586, "coarser bound")
    frontier(t, walks[10][0], [(132, 161), (133, 160), (134, 159)])
    # With 24 possible first edges and at most five possible pairs per edge
    # (the mandatory two-tick tag leaves four ticks), ignore the second test.
    check(cap(6-2) == 5 and max(walks[11]) == walks[11][0], "broad early set")
    frontier(t, 24*5*max(walks[11]), [(164, 180), (165, 177), (166, 176), (167, 175)])


if __name__ == "__main__":
    tiny()
    joint()
