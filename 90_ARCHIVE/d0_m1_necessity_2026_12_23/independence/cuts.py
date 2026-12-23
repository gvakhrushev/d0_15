"""Finite transmission tests with all available receiver data.

Count the original and conjugated transfers, including both versions.
Conjugations change the physical input. Their use at a particular cut is
a hypothesis to check, not a claim of availability.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import json

from check_access import need


def dot(x, y):
    return bin(x & y).count("1") % 2


def gates(d, z):
    # CNOT gates between occupied orientation pairs only. The same network
    # is used after the transmission (in reverse order).
    if not d or not z:
        return []
    if d & z:
        target = (d & z) & -(d & z)
        ends = []
    else:
        target = d & -d
        ends = [(z & -z, target)]
    change = d ^ z
    middle = [(target, 1 << i) for i in range(change.bit_length())
              if (change >> i) & 1 and (1 << i) != target]
    return ends + middle + ends


def apply(x, network):
    for a, b in network:
        need(a != b, "distinct sites")
        if x & a:
            x ^= b
    return x


def strength(table):
    size = sum(table[0].values())
    need(all(sum(row.values()) == size for row in table), "common unit")
    loss = min(sum((x & y).values()) for x in table for y in table)
    return 1-Q(loss, size)


def transfer(p, shifts, visible):
    n = 1 << p
    table = [Counter() for _ in range(n)]
    changes = 0
    for r, d in enumerate(shifts):
        for z in range(n):
            network = gates(d, z)
            need(len(network) <= p+1, "linear gate count")
            for x in range(n):
                y = apply(x, network)
                for version in range(2):
                    out = apply(y ^ (version*d), reversed(network))
                    expected = (z or d) if version and d else 0
                    need(out == x ^ expected, "actual transfer of the whole word")
                    label = (r, out, z) if visible else (r, out)
                    table[x][label] += 1
                    changes += 1
    return table, changes


def same_inputs():
    # Every nonzero shift at every width, plus all three by three rank lists.
    checks = 0
    sample = [2*(i == 0) + 4*(j != 0) for i, j in product(range(3), repeat=2)]
    for p in range(1, 6):
        n = 1 << p
        table, steps = transfer(p, range(n), False)
        checks += steps
        for x, row in enumerate(table):
            for d in range(n):
                for y in range(n):
                    c = row[(d, y)]
                    if not d:
                        need(c == 2*n*(x == y), "clear ranks")
                    else:
                        need(c == n*(x == y)+(x != y)+((x ^ y) == d),
                             "tail of every rank including zero fallback")
        need(strength(table) <= 1-Q(n-1, 2*n), "overlap despite new blank storage")
        for x in range(n):
            for y in range(n):
                if x == y:
                    continue
                for d in range(1, n):
                    swap = gates(d, x ^ y)
                    need(apply(x, swap) ^ d == apply(y, swap), "public paired witness")

    hidden, a = transfer(4, sample, False)
    open_table, b = transfer(4, sample, True)
    checks += a+b
    h, o = strength(hidden), strength(open_table)
    # An unused coordinate supplies a pair attaining both upper bounds.
    need(h == 1-Q(7, 18) and o == 1-Q(7, 9*16), "same versions with different disclosure")
    for x, row in enumerate(hidden):
        for r, d in enumerate(sample):
            if d:
                need(all(row[(r, y)] for y in range(16)), "no conclusive answer")
    return dict(transfers=checks, hidden=str(h), disclosed=str(o), honest="2/9")


def audit_chain():
    # A three-valued output, two slightly different reported outcomes
    # and an asymmetric erasure. No output is discarded.
    possible = [Counter({0: i, 1: j, 2: 3-i-j}) for i in range(4)
                for j in range(4-i)]
    laws = list(product(possible, repeat=2))
    inter = list(product(range(2), repeat=3))
    count = 0
    for a in laws:
        for b in laws:
            best = Q(0)
            for link in inter:
                scored = []
                for x in range(2):
                    out = Counter()
                    for y, h in enumerate(link):
                        for z in range(3):
                            out[z] += a[x][y]*b[h][z]
                    scored.append(out)
                best = max(best, strength(scored))
                count += 1
            need(best == strength(a)*strength(b), "sharp stochastic relay bound")
    return count


def hidden_seed():
    # Two disjoint sets of internal words. No public nonzero shift
    # can overlap more than one pair. A known fixed pair is very different.
    for r in range(1, 8):
        n = 1 << r
        left = list(range(1, n))
        right = [i*n for i in range(1, n)]
        pairs = Counter(x ^ y for x, y in product(left, right))
        need(len(pairs) == (n-1)**2 and max(pairs.values()) == 1,
             "hidden preparatory randomness")
        need(sum(pairs.values()) == len(left)*len(right), "all pairs hit somewhere")
    k = next(i for i in range(500) if 2*357**i < 358**i)
    need(k == 248, "upper half-life for extra after the asymptotic threshold")
    return dict(max_cross_pairs=1, half_life_bound=k)


if __name__ == "__main__":
    print(json.dumps(dict(transfer=same_inputs(), recodings=audit_chain(),
                          control=hidden_seed())))
