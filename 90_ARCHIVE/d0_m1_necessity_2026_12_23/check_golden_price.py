"""Independent integer check of the direct golden price and two old readings.

The unit is the original tick at each level. Generate intervals by splitting
all cells in order, and independently by the closed power formula for their
lengths. All inequalities are decided exactly in Z[p], with p=(sqrt(5)-1)/2.
"""
import json
from math import isqrt


def check(condition, why):
    if not condition:
        raise ValueError(why)


def plus(x, y):
    return x[0]+y[0], x[1]+y[1]


def times(t, x):
    return t*x[0], t*x[1]


def shift(x):
    # p*(a+bp) = b+(a-b)p
    a, b = x
    return b, a-b


def sign(x):
    # Sign of twice the argument, using only a comparison of squares.
    a, b = x
    c = 2*a-b
    if b < 0:
        return -sign((-a, -b))
    if not b:
        return (c > 0)-(c < 0)
    if c >= 0:
        return 1
    return (5*b*b > c*c)-(5*b*b < c*c)


def floor_tick(x):
    a, b = x
    z = isqrt(5*b*b)
    if b < 0:
        z = -z-int(z*z != 5*b*b)
    m = (2*a-b+z)//2
    check(sign(plus(x, (-m, 0))) >= 0 and sign(plus(x, (-m-1, 0))) < 0,
          "failed floor certificate")
    return m


def decode(receipt):
    # Neither stage, word, nor scale multiplier is an argument. Reject an
    # integer outside the schedule or an unused position of a valid stage.
    b = receipt.bit_length()-1
    if b < 5 or (b-5) % 80:
        return None
    r = (b-5)//80+1
    a = 1 << b
    m = receipt-a
    word, left, width = 0, (0, 0), (1, 0)
    for _ in range(r):
        first = shift(width)
        split = plus(left, first)
        bit = int(m >= floor_tick(times(a, split)))
        word = 2*word+bit
        if bit:
            left = split
            width = shift(first)
        else:
            width = first
    if m != floor_tick(times(a, left)):
        return None
    return r, word



def run():
    depth = 14
    zero, one = (0, 0), (1, 0)
    powers = [one]
    for _ in range(2*depth):
        powers.append(shift(powers[-1]))
    cells = [(zero, one)]
    levels = []
    for r in range(1, depth+1):
        k = r-1
        a = 32*(4**k)**40
        children = []
        for left, width in cells:
            first = shift(width)
            children.append((left, first))
            children.append((plus(left, first), shift(first)))
        cells = children
        cursor, nonzero = zero, zero
        counts, good = [], 0
        for word, (left, width) in enumerate(cells):
            check(cursor == left and width == powers[r+bin(word).count("1")],
                  "interval gap or wrong golden weight")
            cursor = plus(cursor, width)
            check(sign(width) > 0 and sign(plus(powers[r], times(-1, width))) >= 0,
                  "maximal price diameter")
            check(sign(plus(times(a, width), (-1, 0))) >= 0, "two cells in one tick")
            tick = times(a, left)
            m = floor_tick(tick)
            check(0 <= m < a and (m > 0) == (word > 0), "first charged letter")
            # No auxiliary tag for the input. The counts themselves distinguish words.
            receipt = a+m
            check(decode(receipt) == (r, word), "one-number decoding")
            counts.append(receipt)
            if m:
                nonzero = plus(nonzero, width)
            for g in (1, a//2, 18*a, max(m-1, 0), m):
                room = receipt-a <= g
                check(room == (sign(plus(tick, (-g-1, 0))) < 0), "strict threshold")
                check(room == (min(receipt, a)+g >= max(receipt, a)), "capacity")
            check(m <= 18*a and (m <= 1) == (word == 0), "same device, different cut")
            good += int(m <= a//2)
            if r >= 3 and word >> (r-3) == 1:  # AAB and an arbitrary suffix
                check(sign(plus(left, times(-1, powers[3]))) >= 0 and
                      sign(plus(cursor, times(-1, powers[2]))) <= 0 and m <= a//2,
                      "a nonzero branch was lost")
        check(decode(a-1) is None and decode(2*a) is None and decode(a+1) is None,
              "accepted an unused reading")
        check(cursor == one and len(set(counts)) == len(cells), "address or volume")
        check(counts == sorted(counts) and cells[0][1] == powers[r], "order or sharpness")
        check(plus(nonzero, powers[r]) == one, "no missing weight")
        check(counts[len(cells)//2]-a == floor_tick((0, a)), "boundary p")
        levels.append({"letters": r, "words": len(cells), "zero_count": counts.count(a),
                       "half_budget_accepts": good, "diameter": powers[r],
                       "nonzero_mass": nonzero, "first_B_ticks": counts[len(cells)//2]-a})
    check(sign(plus(powers[2], powers[2])) == 1 and sign(plus(times(2, powers[2]), (-1, 0))) < 0,
          "AAB upper endpoint")
    return {"basis": ["1", "p"], "max_letters": depth, "levels": levels,
            "checked_prefixes": sum(v["words"] for v in levels)}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
