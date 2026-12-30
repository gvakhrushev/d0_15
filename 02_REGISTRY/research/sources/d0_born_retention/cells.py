"""Exact integer checks of the two ends, lazy reader and decoding tests."""
from itertools import permutations, product
from math import isqrt


def check(condition, *message):
    if not condition:
        raise ValueError(message)


def laws(den):
    for a, b, c in product(range(den+1), repeat=3):
        d = den - a - b - c
        if d >= 0:
            yield a, b, c, d


def nearest(num, den, scale, negative):
    # Round ±scale sqrt(num/den) with ties towards +infinity.
    scaled = num*scale*scale
    m = isqrt(scaled//den)
    mid = (2*m+1)**2*den
    if negative:
        out = -(m + (4*scaled > mid))
        check(2*out-1 < 0 and (2*out-1)**2*den >= 4*scaled, "negative lower")
        check(2*out+1 > 0 or (2*out+1)**2*den < 4*scaled, "negative upper")
    else:
        out = m + (4*scaled >= mid)
        check(2*out-1 <= 0 or (2*out-1)**2*den <= 4*scaled, "positive lower")
        check((2*out+1)**2*den > 4*scaled, "positive upper")
    return out


def lower(x, den, scale, mode):
    # Split the power numerator into two squares in units of 1/(2 den).
    digits = []
    result = []
    for j, u in enumerate(x):
        parts = [(2*u, 0), (u, u), (u//2, 2*u-u//2)][mode]
        pair = [nearest(w, 2*den, scale, (mode+j+k) % 2) for k, w in enumerate(parts)]
        digits.extend(pair)
        power = sum(max(2*abs(d)-1, 0)**2 for d in pair)
        check(power*den <= u*(2*scale)**2, "excess", x, pair)
        result.append(power)
    return tuple(digits), result


def check_reader():
    check(nearest(1, 4, 1, False) == 1 and nearest(1, 4, 1, True) == 0, "ties")
    signals = stages = cells = distinct = 0
    for den in (8, 9):
        for x in laws(den):
            for mode in range(3):
                prev = None
                for n in range(5):
                    scale = 3**n
                    budget = 4*scale*scale
                    digits, low = lower(x, den, scale, mode)
                    if prev is not None:
                        check(tuple((a+1)//3 for a in digits) == prev, "parent", x, mode, n)
                    prev = digits
                    low_sum = sum(low)
                    check(low_sum <= budget, "total", x, n)
                    stages += 1
                signals += 1
        for order in permutations(range(4)):
            ends = {}
            for x in laws(den):
                # Compare to the direct sorted list of tickets, including zero widths.
                exact = [a for a in order for _ in range(x[a])]
                for end in order[0], order[3]:
                    event = tuple(u == end for u in exact)
                    check(ends.setdefault((end, x[end]), event) == event, "end drift")
                distinct += 1
                for mode in range(3):
                    old = {}
                    for n in range(5):
                        scale = 3**n
                        budget = 4*scale*scale
                        _, low = lower(x, den, scale, mode)
                        pp = prefix = stop = last = 0
                        for j, a in enumerate(order):
                            # The two integer tests cut out the whole half-open range.
                            l = budget - sum(low[b] for b in order[j:])
                            r = prefix + low[a]
                            if l < r:
                                check(last <= l and r <= budget, "overlap")
                                check(l*den >= pp*budget and r*den <= (pp+x[a])*budget,
                                      "incorrect label", order, x, l, r)
                                last = r
                                stop += r-l
                            if a in old and old[a][0] < old[a][1]:
                                check(l <= 9*old[a][0] and r >= 9*old[a][1], "revoked")
                            old[a] = l, r
                            prefix = r
                            pp += x[a]
                        check(stop == sum(max(0, q+sum(low)-budget) for q in low), "stopped")
                        cells += 1
    check((signals, stages, cells, distinct) == (1155, 5775, 138600, 9240), "missing cells")
    print("Signals", signals, "stages", stages, "ordered laws", distinct, "ordered cells", cells)


def check_decoding():
    count = forced = ties = 0
    for den in range(1, 13):
        for x in laws(den):
            for i, t in enumerate(x):
                trigger = (2*t > den or any(t < v and 2*t + v > den for v in x))
                forced += trigger
                for mask in range(16):
                    included = [j for j in range(4) if mask >> j & 1]
                    match = sum(x[j] for j in included) == t
                    same = all((j in included) == (j == i) for j, v in enumerate(x) if v)
                    count += 1
                    if match and not same:
                        check(not trigger, "incorrectly forced", den, x, i, mask)
                        ties += 1
    check(forced > 0 and ties > 0, "degenerate test")
    print("Tables", count, "forced settings", forced, "ambiguous choices", ties)


def check_groups():
    for old, new, question in product((0, 1), (0, 1), range(4)):
        for u in (0, 1):
            label = 2*new + u
            decoded = (2*old + label % 2 == question)
            check(decoded == (2*old + u == question), "lost answer")
    # At start label 1 has mass 1/2. After the 02 block it is absent.
    check([u == 1 for u in (0, 1)] != [2+u == 1 for u in (0, 1)], "no change")
    # Fresh coins cannot retain a prior fair answer with probability one.
    for mask in range(4):
        errors = sum((u != (mask >> v & 1)) for u, v in product(range(2), repeat=2))
        check(errors == 2, "independent copy")


if __name__ == "__main__":
    check_reader()
    check_decoding()
    check_groups()
