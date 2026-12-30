#!/usr/bin/env python3
"""Finite checks for ONE_COMPARISON_RU §§6э–6я. No floating point or sampling."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import comb

import origin_test as old
from check_origin_speed import parse_group, read_integer
from check_precision_cost import code, length, prefix, require, words


def severed():
    """Allow *all* extensions. The old sender is absent when the reference arrives."""
    checked = pending = 0
    for n in range(11):
        all_a = "A" * (n+2)
        flip = "A"*n + "BA"
        require(all(prefix(all_a, i) == prefix(flip, i) for i in range(n+1)), "before flip")
        require(prefix(all_a, n+1) != prefix(flip, n+1), "late all-A comparison")
        states = defaultdict(list)
        for w in words(n+2):
            states[code(w)[:n]].append(w)
        for raw, fibre in states.items():
            rows = {prefix(w, n) for w in fibre}
            require(len(rows) == 1, "ambiguous exposed cut")
            # The only general late question needed is equality to one input.
            answer = next(iter(rows))
            menu = [v for v in words(n) if v == answer]
            require(len(menu) == 1 and code(menu[0])[:n] == raw, "finite decoder")
            stop = max(i for i in range(n+3) if len({prefix(w, i) for w in fibre}) == 1)
            require(stop == length(answer) == n + raw.endswith("1"), "last forced zero")
            pending += stop > n
            checked += 1
    # Joint states suffice for exact comparison but choosing the index
    # later means that any two inputs can still share a boundary state.
    for size in range(3, 11):
        pairs = {(i, j) for i in range(size) for j in range(i+1, size)}
        seen = [{p for p in pairs if i in p} for i in range(size)]
        for i, j in pairs:
            r, = seen[i] & seen[j]
            require(r[0] == i and r[1] == j, "one bit can resolve every shared pair")
    print(f"{checked} severed prefixes | {pending} pending zeros | one late bit vs joint data")


def branches(bits, flags):
    """One nominal pulse per cell. At most one further pulse on a marked cell.
    No constraint that the head must advance in a pulse. At each boundary
    retain every interval by (269), even across a partially exposed B.
    """
    paths = [(0,)]
    for end, flag in enumerate(flags, 1):
        new = []
        for seen in paths:
            for n in range(seen[-1], seen[-1]+2+flag):
                effective = n + int(n > 0 and bits[n-1] == "1")
                if all(seen[i] + end-i <= effective for i in range(end)):
                    new.append(seen+(n,))
        paths = new
    return paths


def forks():
    histories = menus = worst = reversals = missing = extendible = 0
    for size in range(1, 5):
        for w in words(2*size):
            bits = code(w)
            traces = {flags:branches(bits, flags) for flags in product((0, 1), repeat=size)}
            for flags, paths in traces.items():
                # Keep only the first j marked cells. A changed flag may alter
                # all subsequent head movements. Common pasts must still agree.
                cuts = [0]+[i for i, flag in enumerate(flags, 1) if flag]
                for path in paths:
                    histories += 1
                    options = []
                    for cut in cuts[:-1]:
                        other = flags[:cut]+(0,)*(size-cut)
                        choices = {p[-1] for p in traces[other] if p[:cut+1] == path[:cut+1]}
                        if not choices:
                            break
                        options.append(choices)
                    if len(options) + 1 != len(cuts):
                        missing += 1
                        continue
                    for row in product(*options, (path[-1],)):
                        # Minimal residual alphabet at fixed head. Every
                        # smaller alphabet aliases two different late answers.
                        m = max(Counter(row).values())
                        used = Counter()
                        symbols = []
                        for n in row:
                            symbols.append((n, used[n]))
                            used[n] += 1
                        require(len(set(symbols)) == len(row), "late clock collision")
                        require(max(q for _, q in symbols) == m-1, "unused phase")
                        n, j = row[-1], len(cuts)-1
                        require(min(row) >= size-1 and max(row) <= n+1, ("nested bound", row))
                        require(j+1 <= m*(n+3-size), ("clock", flags, path, row))
                        require(n+2 >= size+j//m, "integer lower bound")
                        reversals += max(row) > n
                        worst = max(worst, size+j//m-n)
                        # Can a one-step continuation pass the old comparison
                        # at each fork? Use the *best* next move allowed, one sign.
                        after = n + 1 + (bits[n] == "1" if n < len(bits) else False)
                        if (all(v+1+(bits[v] == "1" if v < len(bits) else False) >= size+1
                                for v in row)
                                and all(after >= path[i]+size-i+1 for i in cuts)):
                            require(size <= min(row) and max(row) <= n, "one more impulse")
                            require(n >= size+j//m, "no slack after one impulse")
                            extendible += 1
                        menus += 1
    require(missing and extendible and reversals and worst == 2, "test must see nonmonotone heads and two signs lost")
    print(f"{histories} actual paths | {menus} menus | {reversals} earlier finishes farther ahead | loss {worst}")
    print(f"{missing} paths with a missing fork | {extendible} menus with one-step continuation")


def budget_trials():
    """Cumulative time and the residual work can be strongly anticorrelated."""
    series = plateaus = tests = 0
    for b in range(1, 8):
        for flags in product((0, 1), repeat=b):
            # A marked release can take more than one extra tick.
            extras = [1+i%3 for i, marked in enumerate(flags) if marked]
            elapsed = [2*b + sum(extras[:i]) for i in range(len(extras)+1)]
            for m in range(1, b+2):
                for first in range(m):
                    receipts = {}
                    for j, t in enumerate(elapsed):
                        n, phase = divmod(j+first, m)
                        key = (b+n, phase)
                        require(key not in receipts, "two elapsed times on one receipt")
                        receipts[key] = (t, elapsed[-1]-t+2)
                        series += 1
                    # Derive j by *one* comparison with a chosen budget.
                    # A clock begun at the original start cannot do it alone.
                    rows = []
                    for key, (t, tail) in receipts.items():
                        absolute = [T >= t+tail for T in range(elapsed[-1]+3)]
                        remaining = [T >= tail for T in range(elapsed[-1]+3)]
                        require(absolute.index(True)-remaining.index(True) == t, "two origins")
                        rows.append((tuple(absolute), tuple(remaining)))
                    require(len(set(rows)) == len(elapsed), "merged clocks")
                    require(len({u for u, _ in rows}) == 1, "residual control")
                    plateaus += len(rows) > 1
                    if not first:
                        require(len(extras)//m == key[0]-b, "attainment of (274)")
                        if len(extras) == b:
                            require((key[0] > b) == (m <= b), "b vs b+1")
        for m in range(1, b+2):
            for q in (Fraction(0), Fraction(1, 9), Fraction(1, 2), Fraction(1)):
                mean = sum(comb(b, j)*q**j*(1-q)**(b-j)*(j//m) for j in range(b+1))
                direct = sum(q**j*(1-q)**(b-j)*(j//m)
                             for f in product((0, 1), repeat=b) for j in (sum(f),))
                require(mean == direct, "surplus on the same windows")
                if m <= b:
                    require(mean >= q**b and (mean > 0) == (q > 0), "positive even if rare")
                else:
                    require(mean == 0, "isolated delay counter")
                tests += 1
    print(f"{series} receipts | {plateaus} identical initial thresholds | {tests} exact window means")


def exact_charge():
    checks = unique = short = 0
    for size in range(1, 7):
        for w in words(size):
            book = defaultdict(set)
            paid = set()
            for n in range(length(w)+1):
                content = prefix(w, n)
                d = length(content)-n
                require(d in (0, 1), "wrong phase")
                book[content].add(n)
                paid.add((content, d))
            require(len(paid) == length(w)+1, "lost elapsed price")
            require(sum(len(x) == 2 for x in book.values()) == w.count("B"), "B phase")
            short += sum(len(x) == 2 for x in book.values())
        for row in product(*(range(size, size+j+1) for j in range(size+1))):
            injective = len(set(row)) == len(row)
            require(injective == all(n == size+j for j, n in enumerate(row)), (size, row))
            checks += 1
            unique += injective
    # Missing the intermediate pulse permits two prices on two different marks.
    partial = {3: 6, 4: 8}
    require(partial[4]-partial[3] == 2, "intermediate pulse control")
    impulses = 0
    for t in range(1, 9):
        for moves in product("FNU", repeat=t):
            f = n = lost = 0
            receipts = {(f, n)}
            for a in moves:
                f += a == "F"
                n += a == "N"
                lost += a == "U"
                receipts.add((f, n))
            require(f+n+lost == t and len(receipts) == t+1-lost, "invisible impulse")
            # Deleting u such moves without changing the final records gives u+1 readings.
            require(len({f+n+i for i in range(lost+1)}) == lost+1, "stutter deletions")
            impulses += 1
    print(f"{checks} charge menus | {unique} injective | {short} equal-content pairs | {impulses} pulse paths")


def fixed_packet(r, k, text):
    require(len(text) == r*k, "wrong number of commands")
    return old.stream_witness([(r, text)])[:-1]


def decode_bits(raw):
    """An ordered register of passed signs, no read of an unpaid final zero."""
    symbols = []
    pending = False
    for s in raw:
        if pending:
            require(s == "0", "bad B")
            symbols.append("B")
            pending = False
        elif s == "0":
            symbols.append("A")
        else:
            require(s == "1", "bad sign")
            pending = True
    require(not pending, "missing mandatory zero")
    return "".join(symbols)


@lru_cache(maxsize=None)
def decode_packet(encoded):
    """Independent unranking after the complete paid packet has arrived."""
    width, pos = read_integer(encoded, 1)
    group, end = parse_group(width, encoded, pos, fixed=True)
    require(end == len(encoded), "misframed packet")
    return "".join(group)


def fetch(tape, start, paid, ticks, r, k):
    """Find the end by streaming the data. No length or next bit is supplied."""
    cursor = start

    def bit():
        nonlocal cursor
        require(cursor < min(paid, len(tape), start+ticks), "read past a budget")
        x = tape[cursor]
        cursor += 1
        return x

    def number():
        n, value = 0, 1
        while bit() == "1":
            require(bit() == "0", "bad unary prefix")
            n += 1
        for _ in range(n):
            value = 2*value + int(bit())
            require(bit() == "0", "bad integer")
        return value-1

    require(bit()+bit() == "10" and number() == r and number() == k, "bad header")
    ways, left = 1, k
    for _ in range(2**r):
        count = number()
        require(0 <= count <= left, "overfull group")
        ways *= comb(left, count)
        left -= count
    require(left == 0, "underfull group")
    width, a, b = 0, 1, 1
    while a < ways:
        width, a, b = width+1, b, a+b
    for _ in range(width):
        bit()
    return decode_packet(decode_bits(tape[start:cursor])), cursor


def pipeline():
    """One charge per tick, one earlier stored sign read per tick.
    Exercise the two-packet schedule with the exact encoder of §6ч.
    """
    runs = packets = amount = short = 0
    for r in (1, 2, 3):
        k = 256
        d = 2+old.number_cost(r)+(1+2**r)*old.number_cost(k)+old.width(2**(k*r))
        require(d <= 2*k*r, ("cannot decode within one group", r, d))
        letters = list(old.complete_blocks(r))
        uniform = "".join(letters)*(k//len(letters))
        cmds = (["A"*(k*r), uniform, "B"*(k*r), uniform[::-1]])*4
        for y in (0, 1):
            replies = [w.translate(str.maketrans("AB", "BA")) if y else w for w in cmds]
            tape = code(old.stream_witness([(r, w) for w in replies]))
            payload = [code(fixed_packet(r, k, w)) for w in replies]
            require(tape == "".join(payload)+"0" and max(map(len, payload)) <= d, "old format")
            for m in (1, 2, 4, k*r+1):
                # The public prefix costs at least 2D+4, and one unpaired
                # final zero can be lost on its loading.
                seed = 2*d+3
                slots = spent = 0
                ready, end = fetch(tape, 0, seed, d, r, k)
                for i, (w, raw) in enumerate(zip(cmds, payload)):
                    require(end == spent+len(raw) and ready == replies[i], "reply at deadline")
                    if i+1 < len(payload):
                        ready, end = fetch(tape, end, seed+slots, 2*length(w), r, k)
                    spent += len(raw)
                    # One marked delay every second command on alternate groups.
                    offer = length(w)+(k*r//2 if i%2 else 0)//m
                    short += offer < len(raw)
                    slots += offer
                    require(slots >= spent, "reserve hypothesis violated")
                    amount += len(raw)
                    packets += 1
                runs += 1
    require(short, "must include negative individual balances")
    print(f"{runs} streams | {packets} packets | {amount} signs | {short} locally short groups")


if __name__ == "__main__":
    severed()
    forks()
    budget_trials()
    exact_charge()
    pipeline()
