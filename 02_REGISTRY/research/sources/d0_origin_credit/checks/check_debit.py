"""Integer receipts for the mandatory part of a payment. Standard library only.

The tail proof uses a three-by-two rectangle. The replay of a receipt does
not trust the origin of the candidate, a floating point ratio, a payment
chosen by an observer or an arbitrary truncation of the set of deadlines.
"""
from bisect import bisect_left
from collections import Counter
from functools import lru_cache
import json
from math import isqrt

from check_shared import JOINT, ZONES, check

# Obtain all future prices, if necessary, by the order-three recurrence.
# The first three numbers are fixed by the 718 directed name transitions.
WORDS = {"a": [1, 24, 502], "b": [1, 22, 476], "c": [1, 20, 458]}
LEAVES = [0, 1]


def words(s, n):
    row = WORDS[s]
    while len(row) <= n:
        row.append(359*row[-2] + 2574*row[-3])
    return row[n]


def fib(n):
    while len(LEAVES) <= n:
        LEAVES.append(LEAVES[-1]+LEAVES[-2])
    return LEAVES[n]


@lru_cache(None)
def price(s, n):
    pairs = words(s, n)**2
    while LEAVES[-1] < pairs or len(LEAVES) <= 3:
        fib(len(LEAVES))
    return bisect_left(LEAVES, pairs, lo=3)-3


def block(s, t, length, bound, n):
    return all(words(s, length+a)**2 * fib(q+3) <= words(t, a)**2 * fib(q+3+bound)
               for a in range(n, n+3) for q in (n, n+1))


def validates(s, t, length, bound, answer, n):
    if length < 1 or bound < 0 or n < 0:
        return False
    if not answer:
        return price(s, length+n) > bound + price(t, n)
    return (all(price(s, length+m) <= bound + price(t, m) for m in range(n))
            and block(s, t, length, bound, n))


@lru_cache(None)
def decide(s, t, length, bound):
    """StopBill. Test the first possible failure before advancing."""
    check(length > 0 and bound >= 0, "shift must be positive")
    n = 0
    while True:
        if price(s, length+n) > bound + price(t, n):
            answer = False
            break
        if block(s, t, length, bound, n):
            answer = True
            break
        n += 1
    check(validates(s, t, length, bound, answer, n), "invalid receipt")
    return answer, n


def quote(y, paid, n):
    """Use the entire earlier tape, without an update formula."""
    i = len(paid)-1
    return max(a + price(y[t], i-t+n) for t, a in enumerate(paid)) - paid[i]


def select(y, paid):
    """Only previous names, earlier balances and one reserved opening."""
    i = len(paid)-1
    check(len(y) == len(paid) and paid[0] == 0 and quote(y, paid, 0) == 0, "past")
    fee = quote(y, paid, 1)
    maxfee = {}
    for u in ZONES:
        count = 1
        for t, amount in enumerate(paid):
            stop, n = decide(y[t], u, i-t+1, paid[i]+fee+1-amount)
            if not stop:
                count = 2
                break
        maxfee[u] = fee + count
    # Independently look for the first common probe after classifying the
    # zones. StopCommon proves that the loop terminates for every tape.
    n = 0
    while True:
        old = quote(y, paid, n+1)
        if all(old == price(u, n)+maxfee[u] for u in ZONES):
            return n, old, maxfee
        n += 1


def stages(z, depth):
    if depth == 0:
        yield z, [0]
        return
    for y, paid in stages(z, depth-1):
        for u in ZONES:
            if u != y[-1]:
                for e in range(4):
                    yield y+u, paid+[paid[-1]+quote(y, paid, 1)+e]


def pasts(z):
    for depth in range(4):
        yield from stages(z, depth)
    # Include the first old level 12/359 for each initial zone.
    i = {"a": 26, "b": 30, "c": 34}[z]
    u = next(t for t in ZONES if t != z)
    yield (z+u)*(i//2)+z, JOINT[z][:i+1]


def per_cut():
    cases = Counter()
    stops = Counter()
    panels = Counter()
    masks = Counter()
    for z in ZONES:
        for y, paid in pasts(z):
            n, old, maxfee = select(y, paid)
            q = lambda t: quote(y, paid, t)
            short, total = q(1), q(28)
            check((short, total) in ((12, 358), (12, 359), (13, 359)), "two levels")
            cap = 346 if short <= 12 and total > 358 else 345
            check(total-short-1 == cap, "selection")
            panels[short, total] += 1
            stops[n] += 1
            for u in ZONES:
                if y[-1] == u:
                    continue
                check(maxfee[u]-short in (1, 2), "service advance")
                for extra in range(4):
                    amount = short+extra
                    left = paid+[paid[-1]+amount]
                    post = lambda t: quote(y+u, left, t)
                    read = post(27)
                    check((read <= cap) == (extra > 0), "three reads")
                    check((read + short >= total) == (not extra), "blunt composition")
                    floor = old-post(n)
                    check(floor == min(amount, maxfee[u]), "one common witness")
                    cases[extra, floor-short, amount-floor] += 1
                    # Individual thresholds are recomputed at fresh prefixes.
                    # Compare all four Boolean inputs to the exact 1-step price.
                    bits = short <= 12, total <= 358, read <= 345, read <= 346
                    masks[bits, bool(extra)] += 1
                    check(post(0) == 0, "new tape not funded")
    for col in range(4):
        projected = {(b[:col]+b[col+1:], v) for b, v in masks}
        check(any((b, not v) in projected for b, v in projected), "unused query", col)
    return {"states": sum(panels.values()), "transitions": sum(cases.values()),
            "cases": {",".join(map(str, k)): v for k, v in sorted(cases.items())},
            "preselected": dict(sorted(stops.items())),
            "thresholds": {"%s/%s" % k: v for k, v in sorted(panels.items())}}


def sharp_windows():
    y = "ab"*8
    out = {}
    for u, expect in zip(ZONES, (27, 4, 3)):
        if y[-1] == u:
            y = y[:-1]+"c"
        if y[-1] == u:
            y = y[:-1]+"b"
        check(all(t != v for t, v in zip(y, y[1:])) and y[-1] != u, "directions")
        p = JOINT["a"][:16]
        n, old, costs = select(y, p)
        check(quote(y, p, 1) == 13 and n == 27 and old == 359, "first fifteen")
        a, b = (p+[n] for n in (205, 206))
        first = next(t for t in range(28) if quote(y+u, a, t) != quote(y+u, b, t))
        check(first == expect, "sharp length", u, first)
        out[u] = [first, quote(y+u, a, first), quote(y+u, b, first)]
    return out


def later_horizon():
    y, paid = "ac"*17, JOINT["a"][:34]
    n, before, ceilings = select(y, paid)
    check((n, before) == (281, 3615), "earliest exposure")
    fees = [14, 15, 16]
    post = lambda k, m: quote(y+"b", paid+[paid[-1]+k], m)
    for t in range(n):
        check(post(14, t) == post(15, t), "false early distinction")
    at = [post(k, n) for k in fees]
    check(at == [3601, 3600, 3600] and ceilings["b"] == 15, "first witness")
    check(not validates("a", "b", 34, 436, False, n-1), "false witness")
    check(not validates("a", "b", 34, 436, True, n-1), "false tail")
    check(not validates("a", "b", 34, 436, True, n+1), "failed prefix")
    check(decide("a", "b", 34, 437) == (True, 0), "stronger upper comparison")
    return {"first_witness": n, "joint": before, "next": at,
            "spent": fees, "needed": [before-a for a in at], "ceilings": ceilings}



def sparse_rights():
    """Reconstruct minimum balances from a single yes at each new cut.

    Work directly from all earlier balances. Two positive one-step moves fix
    the zone at a strict interior cut. The last zone can be arbitrary.
    """
    yes = Counter()
    for z in ZONES:
        for y, paid in stages(z, 3):
            clipped = [0]
            required = [0]
            for j in range(1, len(y)):
                s, x = y[:j], paid[:j]
                n, old, ceilings = select(s, x)
                prefix, balances = y[:j+1], paid[:j+1]
                cost = quote(prefix, balances, n)
                ceiling = ceilings[y[j]]
                part = min(paid[j]-paid[j-1], ceiling)
                check(old-cost == part, "required part")
                clipped.append(clipped[-1]+part)
                required.append(max(required[-1],
                                    max(t+price(y[h], j-h+n) for h, t in enumerate(required))-cost))
                check(clipped == required, "lower bound from single requests")
                for m in (*range(29), n):
                    check(quote(prefix, balances, m) == quote(prefix, clipped, m),
                          "moved cut", j, m)
                if j < len(y)-1:
                    offered = set(ZONES)-{y[j]}
                    check([u for u in ZONES if u not in offered] == [y[j]], "wrong zone")
            yes[paid[-1]-clipped[-1]] += 1
    return {"paths": sum(yes.values()), "returns": dict(sorted(yes.items()))}


def drop_direction():
    """Leave one positive move unprotected. The losing direction matters."""
    cases = {}
    for start, mid in (("b", "c"), ("c", "b")):
        y, w = start+"a"+start, start+mid+start
        p, q = [0, 13, 27], [0, 13, 26]
        check(price(start, 2) <= q[2] and price(mid, 1) <= q[2]-q[1], "end")
        check(quote(w[:2], q[:2], 0) == quote(w, q, 0) == 0, "unfunded rival")
        check(set(ZONES)-{"a", mid} == {start}, "remaining move")
        # Both rivals can still perform the remaining ordinary move.
        check(words(mid, 1) <= fib(6+3) and words("a", 1) > fib(5+3), "tariff")
        requests = []
        for i in (0, 1):
            t, old, ceiling = select(y[:i+1], p[:i+1])
            ask = quote(y[:i+2], p[:i+2], t)
            rival = quote(w[:i+2], q[:i+2], t)
            check(rival <= ask and p[i+1]-p[i] == old-ask == ceiling[y[i+1]], "probe")
            requests.append([t, ask, rival])
        cases[y] = {"rival": w, "probes": requests, "omitted": mid}
    return cases


def internal_runs():
    """Price-controlled steps. No random choices or empirical law assumed."""
    counts = {}
    for z in ZONES:
        other = [u for u in ZONES if u != z]
        y = z + "".join(other*40)
        p = JOINT[z][:len(y)]
        h = [isqrt(13*i-v) for i, v in enumerate(p)]
        out = {k: [v+k*r for v, r in zip(p, h)] for k in (1, 3, 4)}
        cut = [0]
        changed = []
        for j in range(1, len(y)):
            if h[j] != h[j-1]:
                check(p[j]-p[j-1] == 12, "not triggered by the old price")
                changed.append(j)
            k4, k3, k1 = (out[k][j]-out[k][j-1] for k in (4, 3, 1))
            short = quote(y[:j], out[4][:j], 1)
            check(k1 >= quote(y[:j], out[1][:j], 1) and k1 <= 13, "no overpayment")
            if k4 > short:
                _, _, ceilings = select(y[:j], out[4][:j])
                top = ceilings[y[j]]
                check(min(k4, top) == min(k3, top), "rights under two charges")
                part = min(k4, top)
            else:
                check(k4 == short == k3, "short price")
                part = k4
            cut.append(cut[-1]+part)
            for m in (0, 1, 27, 28):
                cases = [quote(y[:j+1], f[:j+1], m) for f in (cut, out[4], out[3])]
                check(len(set(cases)) == 1, "menu")
            check(out[4][j]-cut[j] >= h[j] and cut[j]-p[j] >= h[j], "two gaps")
        counts[z] = {"triggers": changed, "totals": [p[-1], cut[-1], out[4][-1]]}
    return counts


def run():
    for z, seq in JOINT.items():
        check(seq == [price(z, n) for n in range(len(seq))], "direct counting", z)
    return {"sharp_windows": sharp_windows(), "later": later_horizon(),
            "per_cut": per_cut(), "sparse": sparse_rights(),
            "directions": drop_direction(), "sample": internal_runs()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
