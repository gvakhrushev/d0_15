"""Cross-check the three savings by old integer questions.

No numerical equality on logarithms is used. On a short history the
observed representative of each class is verified against the original
integer recurrence. Lengths are never truncated to claim a universal yes.
"""
from collections import Counter
from itertools import product
import json

from check_debit import decide, price, quote, select, stages
from check_rounding import ZONES, check, constants
from check_tail import primitive, winner


SCALE = 10**24


def shrink(pair):
    a, b = pair
    return (SCALE*a)//1, -((-SCALE*b)//1)


slopes, offsets = constants()
L, H = shrink(slopes)
BAND = {z: shrink(bound) for z, bound in offsets.items()}


def integer(l, h):
    """Require strict separation from both consecutive integers."""
    t = l//SCALE
    check(t*SCALE < l <= h < (t+1)*SCALE, "floor unresolved")
    return t


def rises(y, f):
    best, levels, indices = None, [], []
    for j, (z, paid) in enumerate(zip(y, f)):
        low = paid*SCALE-j*H+BAND[z][0]
        high = paid*SCALE-j*L+BAND[z][1]
        if best is None or low > best[1]:
            best, at = (low, high), j
        else:
            check(high < best[0], "indeterminate old height")
        indices.append(at)
        check(at == winner(y[:j+1], f[:j+1]), "two height comparisons")
        levels.append(best)
    return levels, indices


def independent_end(y, f, i, j, amount, leader):
    """Check a lower bound by a single old question and cover every
    upper bound by an old integer certificate, using one terminal row.
    """
    refund = f[j]-f[i]-amount
    check(refund >= 0, "endpoint overcharge")
    blocks = 0
    if refund:
        check(leader > i, "a refund requires a new high")
        for t in range(i+1):
            offset = f[leader]-f[t]-refund
            yes, _ = decide(y[t], y[leader], leader-t, offset)
            check(yes, "terminal rights not covered")
            blocks += 1
    # When refund=0 all old rows persist, furnishing the upper bound.
    n = 0
    while quote(y[:i+1], f[:i+1], j-i+n)-quote(y[:j+1], f[:j+1], n) != amount:
        n += 1
        check(n < 4096, "no finite lower witness in sample")
    return n, blocks


def check_path(y, f, stats):
    levels, leaders = rises(y, f)
    returned = [0]
    for j in range(1, len(f)):
        old, paid, x = y[:j], f[:j], f[j]-f[j-1]
        before, after = levels[j-1], levels[j]
        new = leaders[j] == j
        tick = integer(after[0]-before[1], after[1]-before[0]) if new else 0
        n, _, caps = select(old, paid)
        check(tick == max(x-caps[y[j]], 0), "one floor")
        check((not new) == (quote(y[:j+1], f[:j+1], n) > price(y[j], n)),
              "announced test")
        returned.append(returned[-1]+tick)
        for i in range(j):
            old, d = levels[i], j-i
            end = integer(after[0]-old[1], after[1]-old[0]) if leaders[i] != leaders[j] else 0
            plain = integer(f[j]*SCALE-j*H-old[1], f[j]*SCALE-j*L-old[0])
            check(plain == f[j]-f[i]-quote(y[:i+1], f[:i+1], d), "plain price")
            part = returned[j]-returned[i]
            check(part <= end <= plain <= end+2, "wrong order")
            witness, count = independent_end(y, f, i, j, f[j]-f[i]-end, leaders[j])
            stats["windows"] += 1
            stats["receipts"] += count
            stats["max_question"] = max(stats["max_question"], witness)
            stats["end_strictly_larger"] += end > part
            stats["plain_strictly_larger"] += plain > end
            stats["three_different"] += plain > end > part
    return returned[-1]


def direct_example():
    """The entire two-move separation uses only integer questions."""
    check([price("a", i) for i in (1, 2, 3, 5)] == [12, 25, 38, 64], "a")
    check(price("b", 4) == 50 and price("b", 2) == price("c", 2) == 25, "middle")
    rows = []
    for x in (12, 13, 14, 15):
        f = [0, x, x+13]
        for j in (1, 2):
            check(primitive("aba"[:j], f[:j]) <= f[j]-f[j-1], "permission")
            check(quote("aba"[:j+1], f[:j+1], 0) == 0, "goal")
        mid, last = quote("ab", f[:2], 4), quote("aba", f, 1)
        all_mid = decide("a", "b", 1, x)[0]
        all_last = decide("a", "a", 2, x+13)[0] and decide("b", "a", 1, 13)[0]
        check((mid <= 50) == all_mid == (x >= 14), "middle witness")
        check((last <= 12) == all_last == (x >= 13), "final witness")
        rows.append({"total": x+13, "middle_four": mid, "end_one": last,
                     "all_mid": all_mid, "all_last": all_last})
    return rows


def endpoint_choices():
    """Check every combination of nine optional units on 21 transitions."""
    y = "bc"*11
    base = [price("b", i) for i in range(len(y))]
    optional = []
    for j in range(1, len(y)):
        lo = L*j+BAND["b"][0]-BAND[y[j]][1]
        hi = H*j+BAND["b"][1]-BAND[y[j]][0]
        if (base[j]+1)*SCALE < lo:
            optional.append(j)
        else:
            check(hi < (base[j]+1)*SCALE, "bad comparison")
    check(len(optional) == 9, "independent choices")
    total = 0
    for bits in product((0, 1), repeat=len(optional)):
        f = base.copy()
        for j, val in zip(optional, bits):
            f[j] += val
        for j in range(1, len(y)):
            check(quote(y[:j+1], f[:j+1], 0) == 0, "mixing choices")
            check(winner(y[:j+1], f[:j+1]) == 0, "unexpected increase")
            for i in range(j):
                discount = f[j]-f[i]-quote(y[:i+1], f[:i+1], j-i)
                check(discount == f[j]-base[j], "same endpoint")
                total += 1
    return {"ends": optional, "mixtures": 2**len(optional), "comparisons": total}


def run():
    stats = Counter()
    for z in ZONES:
        for y, f in stages(z, 3):
            check_path(y, f, stats)
    check(stats["three_different"] > 0, "no counterexamples")
    return {"two_moves": direct_example(), "cuts": dict(stats), "choices": endpoint_choices()}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
