"""Replay the two decoders on one flat old input, with no division of work."""
from collections import Counter
from itertools import product
import json

from check_calendar import leaves, read_leaf, plain, sharp, size
from check_continuation import NEXT, check
from check_shared import JOINT, FIB, WORDS, bill


def date(m, k=2, n=61):
    return (k*m-1)//n+1


def bands(n=61, w=2):
    """Check actual work and minimal reservation rather than an assigned rate."""
    fixed = JOINT["a"][n]+2
    possibilities = WORDS["a"][n]**2
    check(FIB[fixed] < possibilities <= FIB[fixed+1], "ticket")
    return [plain(80, 2*n*(j+1))+2-fixed-w*j for j in range(1, 13)]


def mark(m, k=2, n=61):
    return "10" if date(m, k, n) > date(m-1, k, n) else ""


def actual():
    names = [(x, y) for x in NEXT["a", 0] for y in NEXT[x]]
    tree = list(leaves(18))
    books = [dict(zip(names, code)) for code in (tree, tree[::-1])]
    who = names[0]
    check(len(names) == 502 and who == (("b", 0), ("a", 0)), "order")
    check([len(t[who]) for t in books] == [17, 18], "two spellings")
    # Different orders on the old tape are allowed. Only the diagonal is fresh.
    pair = Counter()
    for p, q in product(names, repeat=2):
        text = "10"+books[0][p]+books[1][q]+"100"
        x, tail = read_leaf(text[2:], 18)
        y, rest = read_leaf(tail, 18)
        check((x, y, rest) == (books[0][p], books[1][q], "100"), "second address")
        pair[len(text)-3+2] += 1
    times = bands()
    check(times[:3] == [781, 1561, 2340], "entire physical balance")
    rows = []
    for first, second in product(range(2), repeat=2):
        # Two independent words on tape. There is no second tag or delimiter.
        code = books[first][who]+books[second][who]
        text = "".join(mark(i)+code for i in range(1, 92))+"10010"
        total = len(text)
        read = []
        for m in range(1, 92):
            prefix = mark(m)
            check(text.startswith(prefix), "marker")
            left, tail = read_leaf(text[len(prefix):], 18)
            right, text = read_leaf(tail, 18)
            check((left, right) == (books[first][who], books[second][who]), "order changed")
            cost = total-len(text)+2*m
            check(cost == m*(len(code)+4)-2*(m-date(m)), "two handling ticks")
            read.append(cost)
        check(text == "10010", "suffix")
        for b in (0, 3, 100):
            # A burst at every fourth reply. Its average over any initial
            # segment stays at or below b, even at the bursts.
            used = [paid+4*b*(m//4) for m, paid in enumerate(read, 1)]
            failed = next(m for m, price in enumerate(used, 1) if price > times[date(m)-1])
            check(failed > 1 and used[failed-2] <= times[0] < used[failed-1], "first miss")
            rows.append([first, second, b, failed, used[failed-2], used[failed-1]])
    check(rows[0][3:] == [22, 758, 794] and rows[3][3:] == [22, 779, 816], "deadline")
    check(rows[9][3:] == [21, 762, 800], "later alphabet")
    check(779 <= times[0] < 779+4, "double maintenance and mark")
    check(816-2*22 <= times[0] < 816, "handling matters")
    return {"P61": JOINT["a"][61], "kept_ticket": JOINT["a"][61]+2,
            "first_three": times[:3], "rows": rows, "pairs": sum(pair.values()),
            "charge_distribution": dict(pair)}


def all_preparations():
    """Different finite trees, both with aliases. Enumerate the old source first."""
    left = {"0": 0, "100": 1, "1010": 0}
    right = {"00": 1, "010": 0, "10": 1}
    books = left, right
    best = [{a: min(len(s) for s in t if t[s] == a) for a in (0, 1)} for t in books]
    def decode(w, t):
        words = [s for s in t if w.startswith(s)]
        check(len(words) == 1, "bad tree")
        code = words[0]
        return t[code], w[len(code):]
    states = {}
    aliases = mixed = 0
    for n in range(1, 5):
        for seed in product(tuple(product(*books)), repeat=n):
            tape = "".join(mark(i, 2, 4)+l+r for i, (l, r) in enumerate(seed, 1))
            text = tape+"100"
            steps = []
            for i in range(1, n+1):
                tag = mark(i, 2, 4)
                check(text.startswith(tag), "tag")
                l, tail = decode(text[len(tag):], left)
                r, text = decode(tail, right)
                steps.append((l, r))
            check(text == "100", "unpaid suffix")
            aliases += tuple(steps) in states
            mixed += any(l != r for l, r in steps)
            states.setdefault(tuple(steps), set()).add(len(tape)+2*n)
    for history, prices in states.items():
        due = 2*date(len(history), 2, 4)
        due += sum(best[0][l]+best[1][r]+2 for l, r in history)
        check(due == min(prices), "joint minimum")
    # All 0/10 prefixes of at most twelve physical symbols, from the
    # same nonempty seed and without choosing a history-specific law.
    seen = {"": "100"}
    for _ in range(12):
        seen.update({s+h: s+t for h, t in seen.items() for s in ("0", "10") if len(s+h) <= 12})
    check(all(v == k+"100" for k, v in seen.items()) and len(seen) == 609, "writer")
    check(len(states) == sum(4**i for i in range(1, 5)), "histories")
    return {"histories": len(states), "aliases": aliases, "mixed": mixed,
            "preparations": len(states)+aliases, "old_prefixes": len(seen)}


def transfer():
    receipts = prefixes = recovered = 0
    least = None
    for n, d, w, period in ((10, 1, 0, 60), (20, 1, 1, 60), (40, 1, 3, 60),
                             (61, 1, 2, 128), (161, 2, 2, 512), (509, 2, 1, 2048)):
        k = size(d)
        check(6*n <= period*(1+w) and (3+w)*k < n, "scales")
        for u, phase, offset in product((0, 5, 6), (5, 80), (0, period-1)):
            paid = lambda l: bill(phase, u, period, offset, l)
            m = previous = tags = 0
            for j in range(1, 10):
                free = paid(n*(j+1))+2-(JOINT["a"][n]+2)-w*j
                if previous:
                    check(free-previous == paid(n*(j+1))-paid(n*j)-w, "payment chain")
                    recovered += (previous%2 == 1 and free%2 == 0)
                previous = free
                receipts += 1
                while k*(m+1) <= n*j:
                    m += 1
                    tags += len(mark(m, k, n))
                    check(date(m, k, n) == j and tags == 2*j, "header count")
                    saved = 2*m-tags
                    surplus = free+saved-paid(k*m)
                    check(55*surplus > 16, "direct transfer")
                    least = surplus if least is None else min(least, surplus)
                    prefixes += 1
            for cap in range(80):
                stop = n*(cap+1)+1
                check(2*date(stop, k, n) > cap, "bounded writer")
    check(recovered > 0, "odd carry")
    return {"receipts": receipts, "prefixes": prefixes, "minimum_surplus": least,
            "odd_to_even": recovered, "capacity_cases": 80*receipts//9}


if __name__ == "__main__":
    sharp()
    print(json.dumps({"actual": actual(), "independent": all_preparations(),
                      "clocks": transfer()}, sort_keys=True, indent=2))
