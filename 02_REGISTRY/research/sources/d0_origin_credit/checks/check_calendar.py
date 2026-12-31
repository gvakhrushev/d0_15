"""Independent exact audit of prices and deadlines for the calendar law."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json

from check_continuation import PRICE, SIZE, NEXT, ZONES, check

BASE = 10**10
SLOW = 64080372294
FAST = 64080372297


def log_bounds(x, terms=20):
    """Two bounds from the integral of the geometric series for 2/(1-u^2)."""
    u = (x - 1) / (x + 1)
    check(0 < u < 1, "interval")
    low = 2 * sum(u**(2*j+1) / (2*j+1) for j in range(terms))
    tail = 2 * u**(2*terms+1) / ((2*terms+1) * (1-u**2))
    return low, low + tail


def sharp():
    two = log_bounds(F(2))
    den = 10**11
    a, b = F(161803398874, den), F(161803398875, den)
    c, d = F(2183738240112, den), F(2183738240113, den)
    check(a > 1 and a*a < a+1 and b*b > b+1, "gold")
    check(c > 21 and c**3 < 359*c+2574 and d**3 > 359*d+2574, "graph")
    low = (log_bounds(c/16)[0] + 4*two[0]) / log_bounds(b)[1]
    high = (log_bounds(d/16)[1] + 4*two[1]) / log_bounds(a)[0]
    check(SLOW < BASE*low < BASE*high < FAST, "enclosure")


@lru_cache(None)
def plain(phase, n):
    lo = (SLOW*n + phase*(BASE//100))//BASE
    hi = (FAST*n + phase*(BASE//100))//BASE
    check(lo == hi, "ambiguous", phase, n)
    return lo


def prices(n):
    """Walk only zone populations and the two adjacent Fibonacci capacities."""
    words = dict.fromkeys(ZONES, 1)
    paid = 0
    prev, on = 1, 2
    a = [paid]
    for j in range(1, n+1):
        words = {s: sum(SIZE[t]*words[t] for t in ZONES if t != s) for s in ZONES}
        while on < words["a"]:
            paid += 1
            prev, on = on, prev+on
        check(prev < words["a"] <= on, "crossing")
        check(10*paid*BASE + BASE < 10*SLOW*j and 11*FAST*j < (11*paid + 16)*BASE, "rate")
        a.append(paid)
    check(a[:len(PRICE["a"])] == PRICE["a"], "named count")
    return a


def size(d):
    return d**3 * 2**d


def plan(n, w, table):
    """Search the finite set, without assuming that dictionary charges are monotone."""
    best = 0
    d = 1
    while size(d) <= n:
        if (3+w+table(d))*size(d) < n:
            best = d
        d += 1
    return best


def calendars(values):
    periods = list(range(2, 93)) + [117, 120, 319, 320, 321, 639, 640, 641,
                                     959, 960, 961, 2159, 2160, 2161, 4321, 6481,
                                     10239, 10240, 10241]
    costs = [(0, lambda d: 0), (1, lambda d: 1), (3, lambda d: d),
             (0, lambda d: 1000000 if d % 2 else 0)]
    depths = set()
    count = positive = off = restored = replies = boundary = 0
    gap = None
    for n, (w, table) in product(periods, costs):
        count += 1
        d = plan(n, w, table)
        depths.add(d)
        if not d:
            continue
        positive += 1
        k = size(d)
        tax = w + table(d)
        check((3+tax)*k < n and k >= 2, "maximum")
        # The high pair saves exactly one tick each 6n physical steps.
        for phase, surcharge in ((61, 0), (80, 2), (80, 3)):
            def paid(j):
                return plain(phase, j) + surcharge*((j+n)//(6*n))

            previous = -1
            m = saved = 0
            for j in range(1, 8):
                # Compute directly from the cumulative length. In particular
                # no remainder is discarded after a nondivisible deadline.
                gross = paid(n*(j+1)) - values[n] + 2
                available = gross - tax*j
                check(previous < available and n*j <= available, "negative or frozen")
                previous = available
                before = m
                while (m+1)*k <= n*j:
                    if m > before:
                        saved += 2
                    m += 1
                    replies += 1
                    check(saved == 2*(m - j), "tag carry")
                    check(0 <= n*j-k*m < n and j == (k*m-1)//n+1, "date", n, k, j, m)
                    # One processing tick for EVERY answer, even the first.
                    signs = available - m
                    old = paid(k*(m+1)) - values[k] + 2
                    delta = signs + saved - old
                    check(signs >= 0 and delta >= 0, "old deadline", n, k, j, m)
                    check(n*j-k*m+saved >= tax*j + m + 2, "shortfall bound")
                    upper = SLOW*(k*m+2*n) + BASE*(4+tax+m)
                    check(BASE*(signs+saved) <= upper, "survival bound")
                    gap = delta if gap is None else min(gap, delta)
                    off += n*j != k*m
                    boundary += n*j == k*m
                check(m == n*j//k, "skipped answer")
                restored += m-before > n//k
            check(paid(6*n) == plain(phase, 6*n)+surcharge, "period cost")
    check(restored and gap >= 0 and depths == set(range(5)), "coverage")
    return {"periods": len(periods), "policies": count, "funded": positive,
            "depths": sorted(depths), "replies": replies, "unaligned": off,
            "aligned": boundary, "extra_after_carry": restored, "smallest_surplus": gap}


def leaves(n):
    if n < 2:
        yield ""
    else:
        for x in leaves(n-1):
            yield "0"+x
        for x in leaves(n-2):
            yield "10"+x


def read_leaf(text, n):
    word = ""
    while n >= 2:
        if text.startswith("0"):
            sign = "0"
        elif text.startswith("10"):
            sign = "10"
        else:
            raise ValueError("unfinished answer")
        word += sign
        n -= len(sign)
        text = text[len(sign):]
    return word, text


def one_receipt():
    """A full finite tree. The same issued word returns to a each time."""
    names = [(v, t) for v in NEXT["a", 0] for t in NEXT[v]]
    level = plan(61, 1, lambda d: 1)
    k = size(level)
    tree = list(leaves(PRICE["a"][k]+6))
    check(len(names) == 502 and len(tree) == 4181 and k == 2 and level == 1, "reader")
    # Unused leaves can carry a constant false predicate. Each issued
    # predicate has just one spelling. The first one is b0,a0.
    book = dict(zip(tree, names))
    check(len(book) == len(names) and names[0] == (("b", 0), ("a", 0)), "first")
    for token, item in book.items():
        key, suffix = read_leaf(token+"1010", 18)
        check(book[key] == item and suffix == "1010", "wrong dictionary")
    a = plain(80, 122)
    room = a - PRICE["a"][61] + 2 - 2
    check(a == 782 and room == 392, "time")
    prefix = ""
    history = []
    for i in range(30):
        if i == 0:
            prefix += "10"
        prefix += tree[0]
        tape = prefix + "10010"
        for h in range(i+1):
            if h == 0:
                check(tape.startswith("10"), "missing marker")
                tape = tape[2:]
            key, tape = read_leaf(tape, 18)
            check(book[key] == names[0], "name")
        check(tape == "10010", "read beyond stop")
        history.append(len(prefix)+i+1)
    stop = next(i+1 for i, value in enumerate(history) if value > room)
    check(stop == 22 and history[20:22] == [380, 398], "comparison boundary")
    # Changing strict comparison to >= or forgetting one handling tick
    # is exposed at the same finite preparation with a shifted slot.
    check(history[20] <= 380 < history[21] and history[21]-1 <= 397 < history[21],
          "off by one")
    check(history[21]-22 <= room < history[21], "processing is material")
    fours = [price + 2*(i//4) for i, price in enumerate(history)]
    check(fours[20:22] == [390, 408], "four per tag")
    due = [(k*m-1)//61+1 for m in (30, 31, 60, 61, 62)]
    check(due == [1, 2, 2, 2, 3] and 2*(61//k) < 61, "lost remainder")
    check(plan(10, 1, lambda d: 1) == 0 and plan(11, 1, lambda d: 1) == 1, "strict")
    return {"four_per_tag": fours[20:22], "deadlines": due, "N": 61, "K": k, "level": level, "leaves": len(tree), "orders": len(names),
            "first_word": names[0], "old_spelling": tree[0], "ticks": a, "room": room,
            "last_affordable": history[20], "first_late": history[21], "stop": stop}


if __name__ == "__main__":
    sharp()
    print(json.dumps({"clock_bounds": [SLOW, FAST, BASE], "calendar": calendars(prices(10241)),
                      "finite": one_receipt()}, sort_keys=True, indent=2))
