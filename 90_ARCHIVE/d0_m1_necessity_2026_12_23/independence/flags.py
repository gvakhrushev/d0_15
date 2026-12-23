"""Enumerate *every* binary decision on two lists of two old positions.

Use the complete joint table. Choosing a new position does not change
the physical bijection. No decisions (including refusals) are discarded.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json

from check_access import need


def sign(v):
    return 1-2*(bin(v).count("1") % 2)


def certify():
    pairs = set()
    checked = 0
    for layout in range(16):
        # Both old ranks visible to the receiver. Two physical orientations
        # per input, a different chosen version at each of the two ports.
        same, opposite = Counter(), Counter()
        safe = 0
        for r in range(4):
            bad = sum(((layout >> (2*j+((r >> j) & 1))) & 1) << j for j in (0, 1))
            safe += int(not bad)
            spelling = (2*r+1) % 4
            for old, version in product(range(4), repeat=2):
                received = (r << 2) + (old ^ spelling ^ (bad & version))
                (same if sign(old) == 1 else opposite)[received] += 1
        d = [bin(layout & m).count("1") for m in (3, 12)]
        need(safe == (2-d[0])*(2-d[1]), "exact free proportion")
        need(2*(4-safe) <= sum(d)*4 and safe*sum(d) <= 2*(4-safe), "product bounds")
        need(sum(same.values()) == sum(opposite.values()) == 32, "both orientations")
        span = 0
        # Tabulate the sums of positive answers over the decision mask.
        front = [(0, 0)]
        for j in range(16):
            front += [(a+same[j], b+opposite[j]) for a, b in front]
        for i, j in front:
            b, c = i+j-32, i-j
            need(abs(b)+abs(c) <= 32, "binary channel")
            span = max(span, abs(c))
            pairs.add((b, c))
        need(span == 8*safe, "joint arbitrary decoder and optimal rule")
        checked += len(front)
    # Every pair of attainable channels on different releases.
    for (b, c), (d, f) in product(pairs, repeat=2):
        base = 32**2-b*d
        cost = base-c*f
        # Also compute via explicit agreement counts at fixed endpoints.
        direct = 0
        for t in (-1, 1):
            i, j = 32+b+t*c, 32+d+t*f
            direct += i*(64-j)+j*(64-i)
        need(direct == 4*cost, "conditional independent challenges")
        need(base*(32-abs(f)) <= 32*cost, "independent reference lower bound")
        need(32*abs(b-d) <= cost, "mean cannot drift")
        need((32-abs(b))*(32-abs(f)) <= cost, "nonconstant old answer")
        need((cost == 0) == (b*d == 1024 or c*f == 1024), "limit alternatives")
    return checked, len(pairs)**2


def attacks():
    # Fair summaries, an extra common record, no information on the endpoint.
    for i, j in product(range(2), repeat=2):
        same_marker = i, i
        need(same_marker[0] == same_marker[1], "unregistered shared bit")
        need((i ^ j) ^ j == i, "direct return of the version")
        need((i ^ 1) ^ (j ^ 1) == (i ^ j), "two positions tied to one version")
    # Every position sampled uniformly, but all bad events perfectly correlated.
    for L in (2, 4, 16, 128, 1024):
        need(sum(any(i == 0 for _ in range(L)) for i in range(L)) == 1,
             "one bad tuple out of L")
        need(Q(1, L) < Q(1, 2) or L == 2, "uniform marginals do not give the product")
    # One projected question, alpha recurrence. A rounded summable
    # shortfall survives, while 1/(n+1) does not survive every step.
    a, b = Q(1), Q(1)
    for j in range(1, 501):
        a *= 1-Q(1, (j+1)**2)
        b *= 1-Q(1, j+1)
        need(a == Q(j+2, 2*(j+1)) and b == Q(1, j+1), "telescoping laws")
    return [float(a), float(b)]


def window(load, high):
    need(high < 18 and 0 < load < 1, "all sorted discrepancies fit in final list")
    # Disagreement on a repeat of the same endpoint in independent preparations,
    # for the actual parity decoder with fair marginal.
    out = [1-load, (1-(1-load)**2)/2, load/(1+load)]
    need(out[2] <= 2*out[1] <= 2*load, "actual one-list versus uniform bound")
    return list(map(float, out))


def report():
    checked, count = certify()
    return {"complete_decision_tables": checked, "distinct_pairs": count,
            "two_projection_products": attacks()}


if __name__ == "__main__":
    print(json.dumps(report()))
