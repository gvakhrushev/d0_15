"""Count old paired questions on actual integer ranks and falsify marginals.

Two outputs seen on different presentations must use the same old rank.
An extra, independently refreshed mask changes the measured quantity.
"""
from collections import Counter
from itertools import product
import json

from check_access import add, mul, need, power, scale


def block(size, j):
    return (size >> j) - (size >> (j + 1))


def cutoff(size, dead):
    """One-based first erased single position, and first dead cylinder depth."""
    need(size > 0 and 0 <= dead < size, "nontrivial tested range")
    first = next(j+1 for j in range(size.bit_length()+1) if block(size, j) <= dead)
    depth = next(j for j in range(size.bit_length()+1) if (size >> j) <= dead)
    need(first <= depth+1 and dead < (size >> (depth-1)), "sharp cylinder cutoff")
    return first, depth


def address(size, r):
    return (size//(r+1)).bit_length() - 1


def ranks():
    pairs = 0
    for size in list(range(1, 273)) + [511, 512, 513, 4094, 4095, 4096, 4097]:
        groups = Counter(address(size, r) for r in range(size))
        m = size.bit_length()
        for j in range(m+2):
            need(groups[j] == block(size, j), "actual power-of-two interval")
            need(sum(v for i, v in groups.items() if i >= j) == size >> j,
                 "worst pair sharing this prefix")
        for d in range(size):
            bit, depth = cutoff(size, d)
            need(all(groups[i] > d for i in range(bit-1)) and groups[bit-1] <= d,
                 "single-change threshold")
            need(sum(v for k, v in groups.items() if k >= depth) <= d,
                 "all pairs in a cylinder simultaneously fail the universal test")
            pairs += 1
    # Vanishing D/S alone is insufficient for bounded capacity.
    need(cutoff(17, 0) == (6, 5), "even an empty erasure set uses one place")
    return pairs


def examples(b):
    """Same one-output law for every preparation, different joint laws."""
    half = 1 << b
    size = 2*half
    mask = ((1 << size)-1)//3
    all_ones = (1 << size)-1
    addresses = [address(half, r//2) for r in range(size)]
    stable, variable = [], []
    for word in range(half):
        old = mask ^ sum(((word >> j) & 1) << r for r, j in enumerate(addresses))
        parity = mask ^ (all_ones if bin(word).count("1") % 2 else 0)
        need(bin(old).count("1") == bin(parity).count("1") == half, "one-bit laws")
        stable.append(old)
        variable.append(parity)
    moments = [[(0, 0), (0, 0)] for _ in range(b)]
    total = (0, 0)
    for seq in product(range(4), repeat=b):
        # 0=AA, 1=AB, 2=BA, 3=BB. The first bit is the old answer.
        word = sum((z >> 1) << i for i, z in enumerate(seq))
        w = power(2*b+sum((0, 1, 1, 2)[z] for z in seq))
        total = add(total, w)
        for j, z in enumerate(seq):
            other = word ^ (int(z in (1, 2)) << j)
            for a, printer in enumerate((stable, variable)):
                diff = bin(printer[word] ^ printer[other]).count("1")
                need(diff == (0 if word == other else size if a else size >> (j+1)),
                     "literal joint repeat")
                moments[j][a] = add(moments[j][a], scale(diff, w))
    beta = scale(2, power(3))
    need(total == power(0), "Golden normalization")
    for j, pair in enumerate(moments):
        need(pair == [scale(size >> (j+1), beta), scale(size, beta)], "joint law")
    # One fixed rank across old and new words, or independent masks.
    # With independent masks half of all pairs disagree for both printers.
    for printer in (stable, variable):
        for j in range(b):
            a = bin(printer[0]).count("1")
            c = bin(printer[1 << j]).count("1")
            need(2*(a*(size-c)+(size-a)*c) == size**2, "uncoupled masks")
    # A fixed order can protect the entire reader on half the positions.
    # Arbitrary replay of a single sufficiently small block can erase it.
    prefix = (1 << half)-1
    need(len({w & prefix for w in stable}) < half, "a contiguous half misses bit one")
    protected = mask
    left = [w & protected for w in stable]
    need(len(set(left)) == half, "one chosen order preserves every word")
    need(bin(left[0] ^ left[1 << (b-1)]).count("1") <= half, "a reorder erases a pair")
    return b*4**b


def run():
    # An unequal Golden pair is a fair bit. The remaining mass after n
    # equal pairs is (p²+p⁴)^n. No physical price is changed by conditioning.
    reject = add(power(2), power(4))
    one = power(0)
    residual = one
    fair = (0, 0)
    for _ in range(25):
        fair = add(fair, mul(residual, power(3)))
        residual = mul(residual, reject)
        need(add(scale(2, fair), residual) == one, "fair extraction with explicit refusals")
    return {"rank_counts": ranks(), "old_pairs": sum(examples(b) for b in range(1, 8)),
            "exchange_mass": scale(2, power(3)), "residual_after_25": residual}


if __name__ == "__main__":
    print(json.dumps(run()))
