"""Exact finite checks for the continuation proof, independent of the Lean tables.

All decisions about ticks, word populations, alternatives and counterexamples are exact.
Use with Python 3.9+ and the standard library.
"""
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json


def check(ok, *why):
    if not ok:
        raise ValueError(why)


ZONES = "abc"
SIZE = dict(zip(ZONES, (9, 11, 13)))
NAMES = tuple((z, i) for z in ZONES for i in range(SIZE[z]))
NEXT = {u: tuple(v for v in NAMES if v[0] != u[0]) for u in NAMES}
LIMIT = 128
DEPTH = 14
LAST = 3 * LIMIT + DEPTH + 9


def count():
    """Count at all 33 vertices using 718 individual, named arrows."""
    check(sum(map(len, NEXT.values())) == 718, "arrows")
    words = {z: [] for z in ZONES}
    totals = {u: 1 for u in NAMES}
    for n in range(LAST + 1):
        for z in ZONES:
            a = totals[(z, 0)]
            check(all(totals[(z, i)] == a for i in range(SIZE[z])), "start", n, z)
            if n >= 3:
                check(a == 359 * words[z][-2] + 2574 * words[z][-3], "recurrence", n, z)
            words[z].append(a)
        totals = {u: sum(totals[v] for v in NEXT[u]) for u in NAMES}
    return words


WORDS = count()
FIB = [0, 1]
while FIB[-1] <= max(v[-1] for v in WORDS.values()):
    FIB.append(FIB[-1] + FIB[-2])
PRICE = {z: [max(0, bisect_left(FIB, a) - 3) for a in v] for z, v in WORDS.items()}


def remaining(z, paid, n):
    """Maximum deadline over the whole ledger, including its latest cut."""
    j = len(paid) - 1
    return max(paid[h] + PRICE[z[h]][j - h + n] for h in range(j + 1)) - paid[j]


def answer(zone, amount):
    check(31 <= amount <= 33, "five-step offer", zone, amount)
    return ((zone != "b" and amount <= 31) + 2 * (zone != "c" and amount <= 31)
            + 4 * (amount <= 32))


def extend(z, paid, to, fee):
    check(z[-1] != to and fee >= remaining(z, paid, 1), "illegal move", z, paid, to, fee)
    return z + to, paid + (paid[-1] + fee,)


def legal(z, paid):
    check(len(z) == len(paid) and paid[0] == 0, "origin")
    offers = []
    for j in range(1, len(paid)):
        check(z[j - 1] != z[j], "zone")
        for i in range(j):
            check(paid[j] - paid[i] >= PRICE[z[i]][j - i], "old debt", i, j, z, paid)
        offers.append(remaining(z, paid[:j + 1], 5))
    return offers


def histories(start, depth, capped):
    """At most 7 per trial step, or all cheaper total prices, with no step cap."""
    def walk(z, paid, mask):
        i = len(paid)
        if i > depth:
            yield z, paid, mask
            return
        # Every later step costs at least five. A longer rival can stop at depth.
        maximum = 7 if capped else 7 * depth - 1 - paid[-1] - 5 * (depth - i)
        for j in range(remaining(z, paid, 1), maximum + 1):
            for to in ZONES:
                if to != z[-1]:
                    more, after = extend(z, paid, to, j)
                    bits = answer(to, remaining(more, after, 5))
                    yield from walk(more, after, (mask << 3) | bits)
    yield from walk(start, (0,), 0)


def exhaustive(depth=5):
    """Minimize over supersets of positive answers, independently of the proof invariant."""
    rows = {}
    lost = [0, 0, 0]
    span = 3 * depth
    for start in ZONES:
        minimum = [10**6] * (1 << span)
        rivals = actual = 0
        for _, a, mask in histories(start, depth, False):
            rivals += 1
            minimum[mask] = min(minimum[mask], a[-1])
        for j in range(span):
            b = 1 << j
            for mask in range(1 << span):
                if not mask & b:
                    minimum[mask] = min(minimum[mask], minimum[mask | b])
        drop = [sum(1 << (3 * i + j) for i in range(depth)) for j in range(3)]
        for z, a, mask in histories(start, depth, True):
            actual += 1
            check(minimum[mask] >= a[-1], "cheaper with all yes", z, a, mask)
            for j in range(3):
                lost[j] += minimum[mask & ~drop[j]] < a[-1]
        rows[start] = {"capped": actual, "uncapped_below_total": rivals}
    check(all(lost), "redundant query", lost)
    return {"depth": depth, "by_start": rows, "missed_if_removed": lost}


def direct_checks():
    """Purchase the next five moves one at a time. No six-step identity is used here."""
    def paths(z, a, n):
        if not n:
            yield a[-1]
            return
        for u in ZONES:
            if u != z[-1]:
                level = remaining(z, a, 1)
                yield from paths(*extend(z, a, u, level), n - 1)

    plans = moves = rebates = 0
    for start in ZONES:
        for z, a, _ in histories(start, 3, True):
            for total in paths(z, a, 5):
                check(total - a[-1] == remaining(z, a, 5), "purchased", z, a)
                plans += 1
            base = remaining(z, a, 6)
            lo = remaining(z, a, 1)
            for u in ZONES:
                if u == z[-1]:
                    continue
                achievable = []
                for cost in range(lo, 12):
                    z1, a1 = extend(z, a, u, cost)
                    v = remaining(z1, a1, 5)
                    achievable.append((cost, answer(u, v)))
                    moves += 1
                    refund = max(0, cost + 31 - base)
                    rights = achievable[-1][1]
                    least = min(x for x, mask in achievable if mask & rights == rights)
                    check(cost - least == refund == cost + v - base, "credit", z, a, u, cost)
                    check(cost > 7 or refund == 0, "observed step", z, a)
                    rebates += refund > 0
    check(rebates and plans, "control path")
    return {"greedy_completions": plans, "individual_moves": moves, "recoverable": rebates}


# The clock comparisons below use two rational bounds, proved by comparing
# positive integer powers at rational enclosures of the two algebraic roots.
LOW = F(4146, 647)
HIGH = F(5261, 821)


def clock_proof():
    p = F(161803398874, 10**11)
    r = F(2183738240112, 10**11)
    e = F(1, 10**11)
    check(p > 1 and p * p < p + 1 and (p + e)**2 > p + e + 1, "golden root")
    check(r > 21 and r**3 < 359 * r + 2574 and
          (r + e)**3 > 359 * (r + e) + 2574, "scene root")
    check((p + e)**LOW.numerator < r**LOW.denominator and
          p**HIGH.numerator > (r + e)**HIGH.denominator, "clock bounds")
    for z in ZONES:
        for i in range(1, LAST + 1):
            a = PRICE[z][i]
            check(FIB[a + 2] < WORDS[z][i] <= FIB[a + 3], "neighbours")
            check(a + F(1, 10) < LOW * i and HIGH * i < a + F(16, 11), "envelope", z, i)
    return [str(LOW), str(HIGH)]


def clock(t, horizon):
    a = tuple((F(t, 100) + i * LOW) // 1 for i in range(horizon + 1))
    check(all((F(t, 100) + i * HIGH) // 1 == value for i, value in enumerate(a)),
          "increase precision", t)
    return a


def lower_bound():
    # Build the main histories directly from a paid phase. The alternative
    # always spends one tick less at the last move and changes at most one zone.
    cases = [("ca", "ca", 0), ("ca", "ca", 61), ("cb", "ca", 61), ("bc", "ba", 61),
             ("cacac", "cbcac", 61), ("babab", "bcbab", 61),
             ("abababcbabababa", "acababcbabababa", 61)]
    edges = []
    for z, w, phase in cases:
        paid = clock(phase, len(z) - 1)
        alt = paid[:-1] + (paid[-1] - 1,)
        x = list(zip(z[1:], legal(z, paid)))
        y = list(zip(w[1:], legal(w, alt)))
        check(z[0] == w[0] and x[1:] == y[1:], "hidden second change")
        check(answer(*x[0]) & ~answer(*y[0]), "no lost yes")
        edges.append((x[0], y[0]))
    vertices = sorted({u for edge in edges for u in edge})
    check(len(vertices) == 5, "offers")
    survivors = 0
    for masks in product(range(4), repeat=len(vertices)):
        code = dict(zip(vertices, masks))
        survivors += all(code[a] & ~code[b] for a, b in edges)
    check(survivors == 0, "two bits")
    return {"pairs": edges, "two_bit_maps": 4**len(vertices), "survivors": survivors,
            "delayed": {"first": z, "second": w, "old": paid, "new": alt,
                        "same_offers": [v for _, v in x]}}


def three():
    z = "caba"
    rows = []
    for paid in [(0, 5, 12, 18), (0, 6, 12, 19), (0, 7, 13, 20)]:
        offers = legal(z, paid)
        rows.append({"bills": paid, "offers": offers,
                     "rights": [answer(u, n) for u, n in zip(z[1:], offers)],
                     "one_more": remaining(z, paid, 1)})
    check(rows[-1]["bills"] == clock(80, 3), "actual phase")
    check([r["one_more"] for r in rows] == [7, 6, 6], "18,19,20")
    for n in range(LIMIT + 1):
        check(remaining(z, rows[1]["bills"], n) == remaining(z, rows[2]["bills"], n),
              "same future", n)
    short = [[remaining("ca", (0, c), n) for c in (6, 7)] for n in range(6)]
    check(all(x == y for x, y in short[:5]) and short[-1] == [32, 31], "length five")
    return {"history": z, "rows": rows, "horizons_zero_to_five": short}


def price(z, u, stop, n):
    """One old address: smallest b with count <= places times F[b+1]."""
    required = WORDS[z][3 * n + stop]
    positions = WORDS[u][n]**2
    m = (required + positions - 1) // positions
    b = bisect_left(FIB, m) - 1
    check(FIB[b] * positions < required <= FIB[b + 1] * positions, "address")
    return b


def panels():
    size = LIMIT + DEPTH + 2
    full = [clock(a, size) for a in (61, 80)]
    z = ("caba" * size)[:size + 1]
    # The transition a -> c at each join remains legal.
    fee = {(s, t, horizon): [price(s, t, horizon, n) for n in range(1, LIMIT + 1)]
           for s in ZONES for t in ZONES for horizon in range(DEPTH + 8)}
    high = []
    for paid in full:
        legal(z, paid)
        five = [remaining(z, paid[:j + 1], 5) for j in range(size + 1)]
        six = [remaining(z, paid[:j + 1], 6) for j in range(size + 1)]
        marginal = [a - b for a, b in zip(six, five)]
        check(set(marginal) == {6, 7}, "marginals")
        high.append(marginal[:LIMIT].count(7))
        for j in range(size):
            check(paid[j + 1] - paid[j] == six[j] - five[j + 1], "boundary")
            n7 = 0
            for h in range(j + 1, size + 1):
                n7 += marginal[h - 1] == 7
                check(paid[h] - paid[j] + five[h] - five[j] == 6 * (h - j) + n7, "carry")
                check(abs(n7 - (LOW - 6) * (h - j)) <= F(38, 11) and
                      abs(n7 - (HIGH - 6) * (h - j)) <= F(38, 11), "frequency")

    def total(s, t, d, stop, n):
        raw = sum(a[d] + (a[d + n] - a[d]) - a[n] for a in full)
        charge = fee[s, t, stop][n - 1]
        move = charge - fee[s, s, stop][n - 1]
        released = charge - fee[t, t, stop - d][n - 1]
        check(released >= 0, "cannot release")
        return raw + move - released

    saved = Counter()
    samples = 0
    for d in range(DEPTH + 1):
        s, u, v = z[0], z[d], z[d + 1]
        for m in (0, 1, 6):
            stop = d + 1 + m
            cumulative = endpoint = 0
            for n in range(1, LIMIT + 1):
                cumulative += total(s, v, d + 1, stop, n) - total(s, u, d, stop, n)
                endpoint += fee[v, v, m][n - 1] - fee[u, u, m + 1][n - 1]
                work = sum(a[d + 1 + n] - a[d + 1] for a in full)
                check(cumulative == work + endpoint, "panel", d, m, n)
                minimum = sum(remaining(z, a[:d + 2], n) for a in full)
                check(0 <= work - minimum <= 4, "free saving", d, n)
                saved[work - minimum] += 1
                samples += 1
    # An off-by-one formula is genuinely rejected by an actual pair.
    check(any(sum(a[n] for a in full) != sum(a[n + 1] - a[1] for a in full)
              for n in range(1, LIMIT + 1)), "unobservable start")
    return {"panels": samples, "missed": dict(sorted(saved.items())), "seven_in_first_128": high}


def alarms(start, depth, length, packet):
    """Use only integer counts, including unobserved words of each end zone."""
    m = length**2 * 2**length
    check(len(packet) == m * depth + 1 and
          all(v in NEXT[u] for u, v in zip(packet, packet[1:])), "packet path")
    out = []
    for j in range(depth):
        q = j or depth
        counts = Counter(packet[t + 1:t + 1 + q] for t in range(0, m * depth, depth)
                         if packet[t][0] == start)
        words = [(start, ())]
        for _ in range(q):
            words = [(v[0], w + (v,)) for z, w in words for v in NEXT[(z, 0)]]
        for end in ZONES:
            values = [counts[w] for z, w in words if z == end]
            if values and length * (max(values) - min(values)) >= 2 * (j + 1) * m:
                out.append([j, end])
    return out


def one_table():
    """Count the exact short set for D=L=2 without enumerating 24^32 tapes."""
    d = length = 2
    m = length**2 * 2**length
    counts = {}
    for z in ZONES:
        # The threshold is m for full words, 2m for one-step prefixes.
        # The repeated word must therefore return to z at every group boundary.
        repeated = [((z, 0),) + (v, t) * m for v in NEXT[z, 0] for t in NEXT[v] if t[0] == z]
        check(len(repeated) == SIZE[z] * (33 - SIZE[z]), "returns")
        check(all(alarms(z, d, length, a) == [[0, z]] for a in repeated), "short")
        w = list(repeated[0])
        w[-1] = (z, 1)
        check(alarms(z, d, length, tuple(w)) == [], "one change")
        for s in ZONES:
            rare = len(repeated) if z == s else 0
            pop = WORDS[s][d * m]
            h = PRICE[s][d * m] + 6
            cap = FIB[h + 1]
            check(2 * pop <= cap and 2 * rare * 2**length <= cap and
                  pop + rare * (FIB[length + 1] - 1) <= cap, "space", s, z)
            counts[z + s] = rare
    # Every first letter is b0, the nine terminal names rotate. The proper
    # prefix alone must trigger the reduced price at D=2, L=4.
    n = 4**2 * 2**4
    tape = (("a", 0),) + tuple(v for i in range(n) for v in (("b", 0), ("a", i % 9)))
    prefix = alarms("a", 2, 4, tape)
    check(prefix == [[1, "b"]], "missed prefix")
    check(not alarms("b", 2, 4, tape), "wrong initial zone")
    return {"discounted_by_reader_and_start": counts, "prefix_only": prefix,
            "groups": m, "short_packet_fee": {z: PRICE[z][d * m] + 6 for z in ZONES}}


def no_selection():
    """Uniform next-neighbour rule with its own invariant preparation."""
    pi = {u: F(len(NEXT[u]), 718) for u in NAMES}
    check(sum(pi.values()) == 1, "normalization")
    for v in NAMES:
        check(sum(pi[u] / len(NEXT[u]) for u in NEXT[v]) == pi[v], "invariance")
    zone = sum(pi[u] for u in NAMES if u[0] == "a")
    b = F(1, len(NEXT["a", 0]) * len(NEXT["b", 0]))
    c = F(1, len(NEXT["a", 0]) * len(NEXT["c", 0]))
    diff = zone * (c - b)
    check(diff > 0, "different return probabilities")
    # At D=2 it is the full word (j=0). For D>2 the prefix has j=2.
    limits = {}
    for j in (0, 2):
        budget = F(79, 10) + 2 * (j + 1)
        large = budget // diff + 1
        check((large - 1) * diff <= budget < large * diff, "first exclusion by bound", j)
        limits["D_eq_2" if j == 0 else "D_gt_2"] = large
    return {"through_b": str(b), "through_c": str(c), "joint_contrast": str(diff),
            "first_L_excluded_by_bound": limits}


def future(z, paid, extra):
    """Advance each remaining offer by a max recurrence, checking old payments."""
    short = legal(z, paid)
    row = PRICE[z[0]][:len(paid) + extra]
    yield row[:extra + 1]
    for j in range(1, len(paid)):
        tick = paid[j] - paid[j - 1]
        row = [max(old - tick, new) for old, new in zip(row[1:], PRICE[z[j]])]
        check(row[5] == short[j - 1] and row[0] == 0, "missed balance", j)
        for n in (1, extra):
            check(row[n] == remaining(z, paid[:j + 1], n), "ledger", j, n)
        yield row[:extra + 1]


def six():
    pop = {s: WORDS[s][6] for s in ZONES}
    check(all(FIB[40] < n <= FIB[41] for n in pop.values()), "flat tree")
    # Full binary 0/10 tree with budget 40. Stop exactly at budget 0 or 1.
    leaves = [Counter({0: 1}), Counter({0: 1})]
    for i in range(2, 41):
        leaves.append(Counter({k + 1: n for k, n in leaves[i - 1].items()})
                      + Counter({k + 2: n for k, n in leaves[i - 2].items()}))
    check(set(leaves[40]) == {39, 40} and sum(leaves[40].values()) == FIB[41], "leaves")
    depth = 96
    z = "ab" * (depth // 2) + "a"
    offers = {}
    slots = {}
    for key, moves in [(39, [6, 6, 7, 6, 7, 7]), (40, [6, 6, 7, 6, 7, 8]),
                       (42, [7] * 6), (48, [8] * 6)]:
        a = [0]
        for value in moves * (depth // 6):
            a.append(a[-1] + value)
        check(a[-1] == key * (depth // 6), "payment", key)
        offers[key] = list(future(z, a, 48))
        slots[key] = [a[i] - 36 for i in range(12, depth + 1, 6)]
        if key >= 42:
            check(all(t >= 42 * (i + 1) for i, t in enumerate(slots[key])), "late witness")
    check(offers[39] == offers[40] and offers[42] == offers[48], "loss of future")
    check(slots[39][4] == 198 and slots[40][4] == 204 and 205 == 5 * (min(leaves[40]) + 2),
          "fifth receipt")
    return {"words": pop, "fib40": FIB[40], "fib41": FIB[41], "leaf_lengths": leaves[40],
            "fifth_available": {k: v[4] for k, v in slots.items()}, "fifth_required": 205,
            "matched_per_pair": (depth + 1) * 49}


def pulses():
    depth = 96
    z = ("caba" * 24) + "c"
    periods = [6, 9, 12, 24, 48]
    pairs = deadlines = resets = 0
    for phase in (61, 80):
        raw = clock(phase, depth)
        for period in periods:
            for offset in range(period):
                hits = [(j + offset) // period for j in range(depth + 1)]
                first = None
                for tariff in (2, 3):
                    paid = tuple(c + tariff * v for c, v in zip(raw, hits))
                    current = list(future(z, paid, 48))
                    for j in range(1, depth + 1):
                        if hits[j] > hits[j - 1]:
                            check(current[j] == PRICE[z[j]][:49], "overdue", j)
                            resets += 1
                    if first is None:
                        first = current
                    else:
                        check(first == current, "different offers", period, offset, phase)
                        pairs += 1
                    for size in (2, 6, 32):
                        debit = max(0, F(3 * size, period) - 1)
                        prev = -1
                        for i in range(depth // size - 1):
                            have = paid[size * (i + 2)] - 1 - debit * (i + 1)
                            check(prev + 1 <= have <= LOW * size * (i + 2) + 4 + debit + i + 1,
                                  "exhaustion", period, size, i)
                            prev = have
                            deadlines += 1
    first_misses = 0
    zero = clock(0, 144)
    for length in range(1, 4):
        block = length**2 * 2**length
        for size in range(block, 73, block):
            for s in ZONES:
                due = PRICE[s][size] + 7 - length
                have = zero[2 * size] - PRICE["a"][size] + 2 - length
                check(0 <= have < LOW * size + 5 - length and
                      HIGH * size + 5 - length < due, "blind to law")
                first_misses += 1
    return {"periods": periods, "pairs": pairs, "deadlines": deadlines,
            "regained": resets, "matched_offers": pairs * (depth + 1) * 49,
            "first_misses_at_debit_L": first_misses}


def batches():
    """Read flat strings. Supply neither end positions nor lengths of answers."""
    def read(raw):
        if raw.startswith("0"):
            return 0, raw[1:]
        check(raw.startswith("10"), "incomplete letter")
        return 1, raw[2:]

    checks = groups = 0
    costs = {}
    for m in range(1, 7):
        saved = 2 * (m - 1)
        costs[m] = saved
        for count in range(1, 7):
            for bits in product((0, 1), repeat=m):
                word = ["10" if b else "0" for b in bits]
                sent = "".join("10" + a for a in word) * count
                compact = ("10" + "".join(word)) * count
                suffix = "101000"
                tape = compact + suffix
                for i in range(count):
                    tag, tape = read(tape)
                    check(tag == 1, "wrong tag")
                    for bit in bits:
                        val, tape = read(tape)
                        check(val == bit, "wrong answer")
                    groups += 1
                check(tape == suffix, "damaged next series")
                check(len(compact) + saved * count == len(sent) <
                      len(compact) + (saved + 1) * count, "charged tag")
                checks += 1
            for size in (2, 6):
                prev = -1
                for j in range(count):
                    now = PRICE["c"][size * (m * (j + 1) + 1)] - PRICE["a"][size] + 2
                    room = now - saved * (j + 1)
                    check(prev + 1 <= room, "negative residual", size, m)
                    prev = room
    return {"flat_series": checks, "groups": groups, "saved_per_group": costs}


def intervals():
    """Recompute both complete accounts at all cuts. Keep a common final stop."""
    p0, r0 = 161803398874, 2183738240112
    den = 10**11
    # Prove both inequalities by integer powers at the adverse endpoints.
    addresses = spans = 0
    fee = {}
    checked = set()
    for s, u, n, t in product(ZONES, ZONES, range(1, LIMIT + 1), range(DEPTH + 1)):
        b = price(s, u, t, n)
        fee[s, u, n, t] = b
        check(b >= n + t, "address lower bound")
        if (b, n + t) not in checked:
            scale = den**(b - n - t)
            check(19 * (r0 + 1)**(n + t) * scale <= 20 * p0**b and
                  10 * (p0 + 1)**b <= 31 * r0**(n + t) * scale, "offset")
            checked.add((b, n + t))
        addresses += 1
    z = ("caba" * (DEPTH + 1))[:DEPTH + 1]
    clocks = [clock(i, LIMIT + DEPTH) for i in (61, 80)]
    worst = F(0)
    for n, t in product(range(1, LIMIT + 1), range(1, DEPTH + 1)):
        account = []
        for j in range(t + 1):
            raw = sum(row[j] + (row[j + n] - row[j]) - row[n] for row in clocks)
            charge = fee[z[0], z[j], n, t]
            gross = raw + charge - fee[z[0], z[0], n, t]
            credit = charge - fee[z[j], z[j], n, t - j]
            check(credit >= 0, "credit")
            account.append(gross - credit)
            for d in range(j):
                net = account[j] - account[d]
                direct = (sum(a[n + j] - a[n + d] for a in clocks)
                          + fee[z[j], z[j], n, t - j] - fee[z[d], z[d], n, t - d])
                check(net == direct, "internal settlement", n, t, d, j)
                bound = max(abs(net - rate * (j - d)) for rate in (LOW, HIGH)) + F(1, 2)
                check(bound <= 6, "transient", n, t, d, j)
                worst = max(worst, bound)
                spans += 1
    return {"addresses": addresses, "same_stop": spans, "max_envelope": str(worst)}


def main():
    result = {
        "arrows": sum(map(len, NEXT.values())), "depth_counts": LAST,
        "kappa": clock_proof(), "rights": exhaustive(), "purchase": direct_checks(),
        "three": three(), "two_bits": lower_bound(), "account": panels(),
        "reader": one_table(), "uniform_rule": no_selection(),
        "six_packets": six(), "periodic": pulses(), "batch": batches(), "integer": intervals()
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
