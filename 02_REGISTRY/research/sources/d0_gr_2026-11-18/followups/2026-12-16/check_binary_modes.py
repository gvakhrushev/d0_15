"""Exact Walsh modes of the eight SC6 cycles, before any extra plain rotations."""
from collections import Counter

from check_born_complement import labels, pairs
from check_whole_word_cost import need

DATA = 1 << 14             # seven independent READY,REPORT pairs
N = 32*DATA                # five selector bits


def sign(mask, x):
    return (-1)**bin(mask & x).count("1")


def walsh(values):
    row = values.copy()
    step = 1
    while step < len(row):
        for start in range(0, len(row), 2*step):
            for i in range(start, start+step):
                a, b = row[i], row[i+step]
                row[i], row[i+step] = a+b, a-b
        step *= 2
    return row


def check():
    truth = [0]*N
    owners, literal = Counter(), Counter()
    g = cx = source = dc_bound = 0
    for n, (u, (i, j)) in enumerate(zip(labels, pairs)):
        invert = n % 4 >= 2
        for bits in range(DATA):
            a, b = (bits >> (2*i)) & 3, (bits >> (2*j)) & 3
            truth[u*DATA+bits] = int((a == b == 3) ^ invert)
        accept = [16*u+x for x in range(16) if (x == 15) ^ invert]
        for k in range(512):
            c = sum(sign(k, x) for x in accept)
            need(abs(c) == (15 if invert and k % 16 == 0 else 1), "slot size")
            mask = (k >> 4)*DATA + ((k >> 2) & 3)*(4**i) + (k & 3)*(4**j)
            owners[mask] += 1
            literal[mask] += c
            g += abs(c)
            cx += 1
            source += 4*(c < 0)
            if mask == 0:
                dc_bound += abs(c)
    need((g, cx, source) == (5888, 4096, 8192), "SC6")
    need((g+512, cx, 4*4096-source) == (6400, 4096, 8192), "complement")
    hat = walsh(truth)
    need(8*hat[0] == N and literal[0] == dc_bound == 64, "uniform mean and DC")
    need(all(512*v == N*literal[k] for k, v in enumerate(hat)), "full embedding")

    histogram = Counter(abs(v) for k, v in literal.items() if k and v)
    need(histogram == {1: 2304, 2: 336, 4: 14, 26: 4, 30: 12, 60: 2, 64: 1},
         "nonconstant spectrum")
    need(sum(histogram.values()) == 2673 and
         sum(k*v for k, v in histogram.items()) == 3680, "walk lower bound")

    # Each mixed mask is owned by one slot with exactly one signed rotation.
    # Thus f=a+bF requires |b|=512 and |a+b/8|<=64, without fixing the DC sign.
    full = set()
    for i, j in pairs:
        for a in (1, 2, 3):
            for b in (1, 2, 3):
                bits = a*(4**i)+b*(4**j)
                for s in range(32):
                    k = s*DATA+bits
                    need(owners[k] == 1 and abs(literal[k]) == 1
                         and 512*abs(hat[k]) == N, "unique mixed mode")
                if a == b == 3:
                    full.add(bits)
    need(len(full) == 8, "distinct four-bit masks")

    # Flipping the first DC slot alone gives 512F-2, still binary.
    need(sum(sign(0, labels[0]*16+x) for x in (15,)) == 1, "free DC")
    # Complemented branch 03 accepts both controls. A mixed flip separates them.
    # A second opposite flip even preserves the number of negative blocks.
    mask = 3+3*4**3
    opposite = mask+2*DATA
    xs = (6*DATA, 6*DATA+1)
    need(all(truth[x] == 1 for x in xs), "equal answers")
    need((literal[mask], literal[opposite]) == (-1, 1), "opposite signs")
    for flips, expected in (((mask,), (514, 510)), ((mask, opposite), (516, 508))):
        got = tuple(512*truth[x]-2*sum(literal[k]*sign(k, x) for k in flips) for x in xs)
        need(got == expected, "nonbinary exponent")
    print("2^19 controls, 8*9*32 unique mixed modes, mean 1/8, DC bound 64")


if __name__ == "__main__":
    check()
