"""One bill and one opening. Replay all old constraints with integer arithmetic."""
from bisect import bisect_left
from collections import Counter
from itertools import product
import json

from check_calendar import BASE, FAST, SLOW, leaves, plain, plan, sharp, size
from check_continuation import NEXT, PRICE, SIZE, ZONES, check

LIMIT = 512


def populations():
    words = {s: [1] for s in ZONES}
    for i in range(3*LIMIT + 10):
        for s in ZONES:
            words[s].append(sum(SIZE[t]*words[t][i] for t in ZONES if t != s))
    fib = [0, 1]
    while fib[-1] < max(row[-1] for row in words.values()):
        fib.append(fib[-2]+fib[-1])
    return words, fib


WORDS, FIB = populations()


def fee(count):
    b = bisect_left(FIB, count, lo=3) - 3
    check(count <= FIB[b+3] and (b == 0 or FIB[b+2] < count), "shortest ticket")
    return b


ORDINARY = {s: [fee(n) for n in WORDS[s][:LIMIT+1]] for s in ZONES}
JOINT = {s: [fee(n*n) for n in WORDS[s][:LIMIT+1]] for s in ZONES}


def tables():
    excess = Counter()
    for s in ZONES:
        check(ORDINARY[s][:len(PRICE[s])] == PRICE[s], "named arrows")
        for n in range(1, LIMIT+1):
            p = JOINT[s][n]
            check(11*FAST*2*n < (11*p+32)*BASE and p*BASE < SLOW*2*n, "joint bounds")
            for t in ZONES:
                q = fee(WORDS[s][n]*WORDS[t][n])
                excess[q-ORDINARY[s][n]-ORDINARY[t][n]] += 1
    check(set(excess) == {0, 1, 2}, "not two separate bills")
    # Holding both answers equal changes the actual task.
    paths = [(x, y) for x in NEXT["a", 0] for y in NEXT[x]]
    pairs = set(product(paths, repeat=2))
    check(len(pairs) == 502**2 and fee(len(pairs)) == 25, "all pairs")
    equal = sum(x == y for x, y in pairs)
    check(equal == 502 and fee(equal) == 12, "only diagonal")
    return {"extra_over_separate": dict(excess), "lengths": LIMIT,
            "pairs": len(pairs), "equal": equal, "fees": [fee(len(pairs)), fee(equal)]}


def bill(phase, u, period, offset, n):
    return plain(phase, 2*n) + u*((offset+n)//period)


def line(n, w, j, total):
    return total - (JOINT["a"][n]-2) - 2*w*j


def first():
    n, w, phase = 61, 2, 80
    code = next(leaves(ORDINARY["a"][2]+6))
    used = [len("10"+code*m)+m for m in range(1, n//2+1)]
    paid = [plain(phase, 2*n*(j+1)) for j in range(1, 4)]
    room = [line(n, w, j+1, p) for j, p in enumerate(paid)]
    service = [divmod(r, 2) for r in room]
    lost = room[0]//2 + sum((b-a)//2 for a, b in zip(room, room[1:]))
    stop = next(i+1 for i, c in enumerate(used) if c > service[0][0])
    check(paid[0] == 1564 and service == [(390, 1), (779, 1), (1168, 0)], "carry")
    check(stop == 22 and used[20:22] == [380, 398], "late")
    check(lost+1 == service[-1][0] and 2*lost < room[-1], "discarded tick")
    # Resetting the opening at each deadline also changes an observable answer.
    extra = (room[-1]+2*(len(room)-1))//2
    check(lost < service[-1][0] < extra, "new grant")
    return {"N": n, "P61": JOINT["a"][n], "payments": paid, "room": room,
            "slots_and_carry": service, "replies_due": [n*j//2 for j in (1, 2, 3)],
            "used": used[20:22], "stop": stop, "discarded": lost, "reopened": extra}


def calendars():
    tested = replies = restored = odd = 0
    minimum = None
    # N/(1+W) <= 10 for the three schedules using the same period 60.
    for n, w0, f, period in ((10, 0, 0, 60), (20, 1, 1, 60), (40, 3, 0, 60),
                              (61, 1, 1, 128), (161, 1, 1, 512), (509, 1, 0, 1024)):
        d = plan(n, w0, lambda _: f)
        k, w = size(d), w0+f
        check(d > 0 and (3+w)*k < n and 6*n <= period*(1+2*w0), "service")
        for phase, u, offset in product((0, 80), (0, 5, 6), (0, period//2, period-1)):
            paid = lambda t: bill(phase, u, period, offset, t)
            before = e = slots = m = 0
            for j in range(1, 10):
                r = line(n, w, j, paid(n*(j+1)))
                gain, carry = divmod(e + r-before, 2)
                check(gain > 0 and n*j <= slots+gain == r//2, "increment")
                restored += gain > (r-before)//2
                odd += carry
                tested += 1
                before, e, slots = r, carry, slots+gain
                check((2*slots-2*(5+w)-j)*BASE <= 2*SLOW*n*(j+1), "service bound")
                while k*(m+1) <= n*j:
                    m += 1
                    saved = 2*(m-j)
                    check(j == (k*m-1)//n+1 and n*j-k*m+saved >= w*j+m+2, "date")
                    margin = r - 1 + 2*saved - paid(k*m) - 2*m
                    check(55*margin > 16 and r <= 2*slots+1, "one clock")
                    minimum = margin if minimum is None else min(margin, minimum)
                    replies += 1
    check(odd and restored, "unpaired ticks")
    return {"deadlines": tested, "replies": replies, "odd": odd,
            "recovered": restored, "minimum_before_subtracting_16_over_55": minimum}


def remaining(row, names, prices, j, n):
    """How much more is required at the current cut? Keep even superseded tests."""
    return max(row[i]+prices[names[i]][j-i+n] for i in range(j+1))-row[j]


def action_result(row, names, actions):
    legal = True
    for s, cost in actions:
        legal &= names[-1] != s and remaining(row, names, ORDINARY, len(row)-1, 1) <= cost
        names += s
        row += (row[-1]+cost,)
    goal = remaining(row, names, JOINT, len(row)-1, 0) <= 0
    return legal, sum(c for _, c in actions), goal


def comparison():
    checked = cuts = 0
    for period in (7, 12, 60):
        for phase, offset in product((5, 80), range(period)):
            names = ("abcbac"*(period+1))[offset:offset+2*period+1]
            rows = [tuple(bill(phase, u, period, offset, i) for i in range(2*period+1))
                    for u in (5, 6)]
            for j in range(2*period+1):
                check(rows[1][j]-rows[0][j] == (j+offset)//period, "past payments")
                cuts += 1
                for table, n in product((ORDINARY, JOINT), range(10)):
                    a, b = [remaining(row, names, table, j, n) for row in rows]
                    check(a == b and (n or not a), "future", j, n)
                    checked += 1
    # Cross a change of tariff, and then allow arbitrary cheap or expensive moves.
    pool = tuple(product(ZONES, (5, 6, 7, 11, 12, 13, 14)))
    kind = Counter()
    for j in (6, 7, 8):
        rows = [tuple(bill(80, u, 7, 0, i) for i in range(j+1)) for u in (5, 6)]
        for acts in product(pool, repeat=3):
            left, right = [action_result(row, "abcabcabc"[:j+1], acts) for row in rows]
            check(left == right, "future list")
            legal, _, goal = left
            kind[str(int(legal))+str(int(goal))] += 1
    check(len(kind) == 4, "need failures of both kinds")
    return {"cuts": cuts, "deadlines": checked, "lists_by_permission_and_goal": dict(kind),
            "lists": sum(kind.values())}


def address(s, t, m, n):
    target, seats = WORDS[s][3*n+m], WORDS[t][n]**2
    b = bisect_left(FIB, (target+seats-1)//seats, lo=1)-1
    check(FIB[b]*seats < target <= FIB[b+1]*seats, "old order")
    return b


def windows():
    """Pay actual work once. Reconstruct the old continuation from both quotations."""
    count = 0
    for s, t in product(ZONES, repeat=2):
        if s == t:
            continue
        start = next(o for o in ZONES if o not in (s, t))
        for m in (0, 1, 5):
            total = delta = credit = 0
            # Depth one to depth two, same terminal length and same physical phase.
            for n in range(1, LIMIT+1):
                def item(j, z):
                    raw = plain(80, 2*(n+j))-plain(80, 2*n)
                    issued = address(start, z, m+2, n)
                    gross = raw + issued - address(start, start, m+2, n)
                    info = issued - address(z, z, m+2-j, n)
                    check(info >= 0, "refund")
                    return gross, info
                before, held = item(1, s)
                after, released = item(2, t)
                total += after-before
                credit += released-held
                delta += address(t, t, m, n)-address(s, s, m+1, n)
                actual = plain(80, 2*(n+2))-plain(80, 4)
                check(total-credit == actual+delta, "same window")
                check(total-credit != 2*actual+delta, "duplicated work")
                count += 1
    return {"edges": 6, "lengths": LIMIT, "exact": count}


if __name__ == "__main__":
    sharp()
    print(json.dumps({"joint": tables(), "example": first(), "service": calendars(),
                      "counter": comparison(), "settlement": windows()}, sort_keys=True, indent=2))
