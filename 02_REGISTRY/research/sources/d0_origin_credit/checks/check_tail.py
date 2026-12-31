"""Check one-tick comparisons and terminal permissions by integer arithmetic.

No decision uses rounded logarithms or the Lean output. Old rows are
ordered by rational root brackets. A second calculation bounds the
infinite tail by integer rectangles from the actual spelling rules.
"""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import json

from check_continuation import SIZE, ZONES, check
from check_debit import fib, pasts, price, quote, select, words
from check_shared import ORDINARY, JOINT


DEN = 10**24
P = Fraction(1618033988749894848204586, DEN)
R = Fraction(21837382401125152982130638, DEN)
PH, RH = P + Fraction(1, DEN), R + Fraction(1, DEN)


def brackets():
    check(1 < P < PH and P**2-P-1 < 0 < PH**2-PH-1, "golden root")
    check(21 < R < RH and R**3-359*R-2574 < 0 < RH**3-359*RH-2574, "root")
    for s, u in combinations(SIZE.values(), 2):
        check(PH < ((R+u)/(RH+s))**10 < ((RH+u)/(R+s))**10 < P**4, "spacing")


@lru_cache(None)
def outranks(s, t, length, paid):
    """A later row has higher unrounded intercept precisely for this sign."""
    check(length > 0 and paid > 0, "oriented heights")
    low = (R**length * (R+SIZE[t]) / (RH+SIZE[s]))**2
    high = (RH**length * (RH+SIZE[t]) / (R+SIZE[s]))**2
    check(P**paid > high or PH**paid < low, "brackets do not separate")
    return P**paid > high


@lru_cache(None)
def tail_order(s, t, length, paid):
    """Certify the winning direction for every n past a finite cut.

    Compare the old row (offset length) and the fresh row (plus paid).
    A 3 by 2 rectangle propagates in the word and Fibonacci indices.
    If the old row dominates, q = P_s(n+length)-paid must also be
    within the rectangle's continuation. Check this before accepting.
    """
    n = 1
    while True:
        forward = backward = True
        for m in range(n, n+3):
            left, right = words(s, length+m)**2, words(t, m)**2
            for q in (n, n+1):
                a, b = left*fib(q+3), right*fib(q+3+paid)
                forward &= a <= b
                backward &= a >= b
        if (forward and price(t, n) >= n) or (backward and price(s, n+length) >= n+paid):
            check(forward != backward, "tie of two rectangles")
            check(forward == outranks(s, t, length, paid), "receipt vs root")
            return forward, n
        n += 1


def winner(y, paid):
    t = 0
    for j in range(1, len(y)):
        if outranks(y[t], y[j], j-t, paid[j]-paid[t]):
            t = j
    return t


def closing_cut(y, paid, t):
    """A common future depth where the winning row supplies every bill."""
    last = len(y)-1
    start = 0
    for j in range(last+1):
        if j == t:
            continue
        a, b = sorted((t, j))
        right, n = tail_order(y[a], y[b], b-a, paid[b]-paid[a])
        check(right == (t == b), "leader")
        start = max(start, n-(last-b))
    return start


def one_step(y, paid, u, amount, n):
    after = paid+[paid[-1]+amount]
    one = quote(y+u, after, n)
    two = quote(y+u, after[:-1]+[after[-1]+1], n)
    check(one >= price(u, n) and two == max(one-1, price(u, n)), "one-tick experiment")
    check((two < one) == (one > price(u, n)), "same answer")
    before = quote(y, paid, n+1)
    check((two < one) == (amount < before-price(u, n)), "prefix test")
    return one, two, before


def comparison(y, paid, u, amount, short, cap):
    """Use every earlier row and an actual pair of opposite answers."""
    after = paid+[paid[-1]+amount]
    v = y+u
    t = winner(v, after)
    start = closing_cut(v, after, t)
    still = t < len(y)
    for n in (0, 1, 27, 28, start, start+1):
        one, _, before = one_step(y, paid, u, amount, n)
        if n >= start:
            check(one+after[-1] == after[t]+price(v[t], len(y)-t+n), "winner price")
            check((one+amount == before) if still else (one == price(u, n)), "late price")
    check(amount != short or still, "minimal bill cannot displace old rows")
    check(not still or (amount <= short+1 and amount < cap), "savings")
    if still:
        n = start
        while price(v[t], len(y)-t+n) <= after[-1]-after[t]+price(u, n):
            n += 1
        one, two, before = one_step(y, paid, u, amount, n)
        check(two < one and one+amount == before, "late separating budget")
    else:
        n = start
        while quote(y, paid, n+1) >= amount+price(u, n):
            n += 1
        one, two, before = one_step(y, paid, u, amount, n)
        check(one == two and one+amount > before, "lost old price")
    return still, start, n


def all_cuts():
    counts = Counter()
    longest = far = seen = 0
    for z in ZONES:
        for y, paid in pasts(z):
            seen += 1
            short = quote(y, paid, 1)
            _, _, limits = select(y, paid)
            for u in ZONES:
                if y[-1] == u:
                    continue
                for x in range(4):
                    yes, begin, witness = comparison(y, paid, u, short+x, short, limits[u])
                    longest, far = max(longest, begin), max(far, witness)
                    counts[x, yes, short+x <= limits[u]] += 1
    check(counts[1, True, True] and counts[1, False, True] and counts[3, False, False],
          "missing alternative")
    return {"tapes": seen, "transitions": sum(counts.values()), "max_start": longest,
            "max_witness": far, "receipts": tail_order.cache_info().currsize,
            "by_extra_visible_kept": {f"{x},{int(v)},{int(k)}": value
                                     for (x, v, k), value in sorted(counts.items())}}


def primitive(y, paid):
    """Minimum permitted amount. The pair price is not a permission test."""
    return max(b+ORDINARY[z][len(y)-t] for t, (z, b) in enumerate(zip(y, paid)))-paid[-1]


def all_moves(y, paid, d, ceiling):
    """Ordinary action lists up to a total, allowing intermediate pair deficits."""
    if d == 0:
        yield y, paid
        return
    for a in range(primitive(y, paid), ceiling-paid[-1]+1):
        for u in ZONES:
            if u != y[-1]:
                yield from all_moves(y+u, paid+[paid[-1]+a], d-1, ceiling)


def answers(y, paid, n):
    """Old rows force this lower bound. Exhibit an ordinary list paying it."""
    target = quote(y, paid, n)
    total = paid[-1]+target
    for j in range(n):
        u = next(z for z in ZONES if z != y[-1])
        low = primitive(y, paid)
        part = total-paid[-1] if j+1 == n else low
        check(part >= low, "inadmissible witness")
        y, paid = y+u, paid+[paid[-1]+part]
    check(paid[-1] == total and quote(y, paid, 0) == 0, "wrong terminal bill")
    return target


def terminal():
    """Search against ordinary short competitors of every zone route."""
    lists = successful = mid = panels = 0
    price_offsets = Counter()
    for z in ZONES:
        v = next(u for u in ZONES if u != z)
        # Each old prefix is funded at every earlier cut.
        j = {"a": 26, "b": 30, "c": 34}[z]
        for y, paid in ((z, [0]), (z+v, [0, 13]), ((z+v)*3, JOINT[z][:6]),
                        ((z+v)*(j//2)+z, JOINT[z][:j+1])):
            late = 2 if len(y) < 7 else 27
            for d in ((1, 2, 3) if late == 2 else (1,)):
                short = quote(y, paid, d)
                right = [quote(y, paid, d+n) for n in (1, late)]
                # A concrete route at each amount gives admissible requests.
                route = y
                for _ in range(d):
                    route += next(u for u in ZONES if u != route[-1])
                fresh = [price(route[-1], n) for n in (1, late)]
                offers = [(a, b) for a in range(fresh[0], fresh[0]+3)
                          for b in range(fresh[1], fresh[1]+3)]
                observed = {}
                for path, out in all_moves(y, paid, d, paid[-1]+short+2):
                    lists += 1
                    if quote(path, out, 0) != 0:
                        continue
                    successful += 1
                    mid += any(quote(path[:t], out[:t], 0) > 0
                               for t in range(len(y)+1, len(path)))
                    a, b = answers(path, out, 1), answers(path, out, late)
                    for x, w in offers:
                        if a <= x and b <= w:
                            observed[x, w] = min(observed.get((x, w), short+3), out[-1]-paid[-1])
                for a, b in offers:
                    predicted = max(short, right[0]-a, right[1]-b)
                    panels += 1
                    check(predicted <= short+2 and observed[a, b] == predicted, "terminal task")
                    price_offsets[predicted-short] += 1
    check(set(price_offsets) == {0, 1, 2}, "all three terminal prices")
    check(mid > 0, "all rivals were already funded")
    return {"tried": lists, "qualified": successful, "intermediate_deficit": mid,
            "two_requests": panels, "premiums": dict(sorted(price_offsets.items()))}


def long_receipt():
    y, paid = "ac"*17, JOINT["a"][:34]
    short = quote(y, paid, 1)
    rows = []
    for charge in range(short, short+4):
        after = paid+[paid[-1]+charge]
        t = winner(y+"b", after)
        start = closing_cut(y+"b", after, t)
        visible = [n for n in range(1, 1025) if one_step(y, paid, "b", charge, n)[1]
                   < quote(y+"b", after, n)]
        rows.append({"paid": charge, "winner": t, "start": start,
                     "first": visible[0] if visible else None, "count_1024": len(visible)})
    check(rows[1]["first"] == 281 and rows[1]["winner"] == 0, "one-step gain")
    check(rows[2]["winner"] == rows[3]["winner"] == 34, "same terminal state of prices")
    return rows


def run():
    brackets()
    return {"reveal": all_cuts(), "terminal": terminal(), "delayed": long_receipt()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
