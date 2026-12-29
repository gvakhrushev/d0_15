#!/usr/bin/env python3
"""Exact checks for the settlement and commitment arguments. No sampling."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

from check_precision_cost import G, ONE, P, ZERO, length, prefix, require, scale, total, words
from check_scale_memory import fib


def seats(t):
    return fib(t+1) if t >= 0 else 0


def threshold():
    trials = 0
    for b, c, gross in product(range(8), range(8), range(14)):
        for credit in range(-10, 11):
            quoted = b+gross-credit
            t = gross+c+2
            ok = seats(t-1-quoted) < 2 <= seats(t-quoted)
            require(ok == (credit == b-c), "missing or spurious credit")
            trials += 1
    for b, mid, c in product(range(8), repeat=3):
        require((b-mid)+(mid-c) == b-c, "a change of cut")
    # Fixed deadline for a fresh bit. Two occupied ticks move across it.
    require(seats(2) == 2 and seats(0) == 1, "late savings cannot be borrowed")
    # A -> ABA. The new critical clock differs for three old tasks.
    i, k = "A", "ABA"
    gross = 2*length(k)-length(i)
    for h, price in ((1, 6), (2, 4), (4, 3)):
        b = length(prefix(k, h))
        require(seats(gross+1-gross) < 2 <= seats(gross+2-gross), "bit after both lines")
        require(gross+2-(b+2) == price, "measured difference")
    return trials


def recovery(limit=11):
    trials = 0
    delta = G(F(1, 6))
    require(scale(4) < delta < scale(3) < delta+delta < scale(2), "closed cubes")
    for j in range(limit+1):
        for actions in product((0, 1), repeat=j):
            active = sum(actions)
            loss = j-active
            for spare in range(j+2):
                # Worst distinguishable separation at the crucial digit.
                gap = scale(2+loss-spare)
                require((gap > delta+delta) == (spare >= loss), "admitted gain")
                if spare >= loss:
                    held = 0
                    for n in range(j+1):
                        require(n <= held+spare, "viable at every earlier prefix")
                        if n < j:
                            held += actions[n]
                    require(active+loss == j, "recover exactly the lost gain")
                    if not spare:
                        require(all(actions), "one completed test forces every hold")
                trials += 1
    return trials


def slots(t):
    """t is the total budget after the two copies of the content."""
    return sum(seats(t-4-2*j) for j in range((t-2)//2))


def clocks(limit=100):
    for r in range(1, limit+1):
        size = seats(r)
        require(slots(r+3) == size-int(r % 2 == 0), "endpoint deficit")
        require(slots(r+2) < size <= slots(r+4), "minimum budget")
        require(seats(r+4-4) == size, "one extra tick allows immediate opening")
        if r >= 3 and r % 2:
            opened, waited = seats(r-1), slots(r+1)
            require(opened > waited == seats(r-2), "strict split")
            require(max(opened, waited) < size, "no early input")
            # All deterministic commands based only on the first letter.
            legal = set()
            for a, b in product((0, 1), repeat=2):
                to_open = a*seats(r-1)+b*seats(r-2)
                if to_open <= opened and size-to_open <= waited:
                    legal.add((a, b))
            require(legal == {(1, 0)}, "action forced by an independent later comparison")
    return limit


def release(y):
    """One early letter per choice. The last empty input opens."""
    j = 0
    while j < len(y) and y[j] == "B":
        j += 1
    return j, y[j+1:]


def recover(j, w, m):
    return "B"*j + ("" if j == m else "A"+w)


def exercise(limit=17):
    trials = 0
    for r in range(1, limit+1, 2):
        m = (r-1)//2
        labels = words(r-1)
        require(len(labels) == seats(r), "capacity of the second task")
        used = defaultdict(set)
        full, actual, nominal = ZERO, ZERO, ZERO
        for y in labels:
            j, w = release(y)
            require(recover(j, w, m) == y, "late recovery of the early input")
            require(j <= m and w not in used[j], "one observable address")
            used[j].add(w)
            d = 2*j+1+length(w)
            require(d <= r, "joint clock")
            require(d-length(y) == int(j == m), "price at the boundary")
            cost = 2*j+4+length(w)
            full += scale(length(y))
            actual += scale(length(y))*G(cost-length(y))
            nominal += scale(d)
            for vlen in (6, 7):
                gross = 2*(j+2+vlen)
                b, c = vlen+length(y), length(w)
                require(gross+c <= 2*vlen+r+3, "two readers and suffix")
                require(gross+c-b == vlen+3+int(j == m), "exact combined bill")
                require(gross-vlen == 2*j+4+vlen, "content only")
            trials += 1
        require(full == ONE and nominal == ONE-scale(r+1), "Kraft boundary")
        require(actual == G(3)+scale(r-1), "mean over the complete old code")
        require(set(used) == set(range(m+1)), "all opening times needed")
        for j, suffixes in used.items():
            q = r-1-2*j
            require(suffixes == words(q-1), "attained conditional suffix set")
            require(len(suffixes) == seats(q), "forced split at each time")
            require(total(scale(length(w)) for w in suffixes) == ONE, "suffix code")
        if m:
            u, v = next(y for y in labels if y[0] == "A"), next(y for y in labels if y[0] == "B")
            exchange = {u: v, v: u}
            moved = {y: release(exchange.get(y, y)) for y in labels}
            require(len(set(moved.values())) == len(labels), "permutation with look-ahead")
            require(moved[u][0] != release(u)[0], "first command differs")
    return trials


def census():
    trials = 0
    for h in (6, 7):
        for n in (h+1, h+4, h+6):
            original = Counter(prefix(a, h) for a in words(n-1))
            require(set(original) == words(h), "complete test of the old profile")
            for v, count in original.items():
                require(count == seats(n-length(v)), "old profile multiplicity")
            for r in (1, 3, 7, 11):
                jobs = words(r-1)
                counts = Counter((v, release(y)[0]) for v, num in original.items()
                                 for _ in range(num) for y in jobs)
                require(sum(counts.values()) == seats(n)*seats(r), "one sweep")
                for (v, j), count in counts.items():
                    require(count == seats(n-length(v))*seats(r-1-2*j), "joint law")
                    trials += 1
                if r >= 3:
                    # No additional distinct answer is attained by duplication.
                    a = sum(count for (v, j), count in counts.items() if j == 0)
                    t = sum(counts.values())
                    require((a+t)*t > a*(2*t), "duplicates bias actual frequency")
    # Exact convergence controls. The normalized Fibonacci difference
    # f(k-1)-p f(k) alternates and decreases geometrically.
    for k in range(1, 97):
        require(G(fib(k-1))-P*G(fib(k)) == G((-1)**k)*scale(k), "finite ratio")
    return trials


def full_profile(r, h):
    """All old addresses, including unaligned holder changes."""
    require(h >= 2 and r > 0 and r % 2, "scope")
    d = (r-1)//2
    limit = r+3+2*(h+1)
    early = {y for y in words(r) if length(y) == r}
    require(len(early) == seats(r), "tight old rows")
    counts = Counter(release(y)[0] for y in early)
    require([counts[j] for j in range(d+1)] == [seats(r-1-2*j) for j in range(d+1)],
            "forced long split")
    charges, times, latest = set(), defaultdict(lambda: ZERO), 0
    mean, swapped, slack = ZERO, 0, 0
    outputs = set()
    old = words(r+h)
    for x in old:
        y = prefix(x, r)
        v = x[len(y):]
        j, w = release(y)
        q = max(0, r-2*j-1)
        require(w in words(q), "the cold reader can stop before the content")
        restored = "B"*j+("A"+w if 2*j < r else "")
        require(restored == y, "old prefix recovered without a flag")
        require(v in words(r+h-length(restored)), "content budget")
        require(restored+v == x, "all old commands")
        actual = "A"*j+"B"+w+v
        require(actual not in outputs, "different cold receipts")
        outputs.add(actual)
        cost = length(actual) + j+2+length(v)
        require(cost <= limit, "one common clock")
        surcharge = cost-length(x)-length(v)
        require(surcharge == 3+int(j == d+1), "surcharge on a common old cut")
        charges.add((length(y)-r, length(v)-h, surcharge))
        times[j] += scale(length(x))
        mean += G(cost-length(x))*scale(length(x))
        # A single final-time code B^j A on the cold line, or
        # a spare tick while keeping both temporal decision checks.
        swapped = max(swapped, 3+length(y)+2*length(v))
        slack = max(slack, 4+length(y)+2*length(v))
        latest = max(latest, cost)
    require(not any(w[:k] in outputs for w in outputs for k in range(len(w))),
            "self-delimiting second line")
    require(latest == limit, "clock attained")
    require(swapped == limit and slack == limit+1, "two immediate-opening controls")
    require(total(G(j)*wt for j, wt in times.items()) == P*(ONE-scale(r+1)), "mean holds")
    alpha = G(fib(r))*scale(r+1)

    def expected(k):
        return G(k)+G(fib(k))*scale(k+1)

    require(mean == G(3)+(ONE-alpha)*expected(h)+alpha*expected(h-1)+scale(r+1),
            "mean full price")
    require(times[d+1] == scale(r+1), "B-only atom")
    require([times[j] for j in range(d+1)] == [scale(2*j+1) for j in range(d+1)],
            "finite timing law")
    require(total(times.values()) == ONE, "no missing old answers")
    require({(0, 1, 3), (0, 0, 3), (1, 0, 4), (1, -1, 4)} <= charges, "extreme rows")
    if r > 1:
        require((1, 0, 3) in charges and (1, -1, 3) in charges, "overshoot with a prior A")
    return len(old)


def common_clock():
    delta = G(F(1, 6))
    require(scale(5)*scale(-1) <= delta, "masking allowance for any old tail")
    # Every W5 prefix can be kept while the instrument is extended
    # to a word of cost m+1, for m >= 7.
    masks = 0
    for m in range(7, 16):
        for u in words(5):
            alt = u+"A"*(m-1-length(u))+"B"
            require(length(alt) == m+1 and alt in words(m), "long masked input")
            require(scale(length(u)-1) < delta, "same clean transcript")
            masks += 1
    runs = sum(full_profile(r, h) for r in (1, 3, 5, 7, 9) for h in (8, 9))
    return masks, runs


def main():
    print("settlement tests", threshold())
    print("prefix and recovery tests", recovery())
    print("deadlines", clocks())
    print("independent old inputs", exercise())
    print("joint census cells", census())
    print("masked prefixes and old archive rows", common_clock())
    print("PASS: serial settlement, one pending delivery, two paid time addresses")


if __name__ == "__main__":
    main()
