"""Single integer power on each nonzero transition of the 991-state RC1.

The Kraft test is separate on inputs and outputs. Its deficits concern
absolute masses before cancellation. Four-edge ratios test arbitrary
separate row and column multipliers, not a prescribed physical charge.
"""
from collections import Counter
from itertools import combinations

from check_single_sign_clock_gauge import (a, add, clock, leaves, minus, mul,
                                            need, neg, one, p, power, total, word)


def sign(x):
    # 2(u+vp) = 2u-v+v sqrt(5).
    u, b, v, c = x
    need(b == c == 0, "Q(p)")
    t = 2*u-v
    u = t if t*t > 5*v*v else v
    return (u > 0)-(u < 0)


def integer(target, raw, marks, scale):
    need(scale == power(p, 24) and len(target) == 991, "clock scale")
    powers = {mul(s, power(a, k)): (s, k) for k in range(13) for s in (one, minus)}
    costs = []
    for i, col in enumerate(target):
        need(col.keys() == raw[i].keys(), "same support")
        out = {}
        for j, t in col.items():
            s, k = powers[t]
            e, rem = divmod(k+3*(marks[i]+marks[j]), 2)
            need(not rem and raw[i][j] == mul(s, power(p, 24+e)), "one signed power")
            out[j] = e
        costs.append(out)
    counts = Counter(e for col in costs for e in col.values())
    need(counts == dict(enumerate((128, 360, 709, 259, 434, 97, 56, 23, 11, 1))),
         "all integer exponents before common shift")
    rows = [{} for _ in costs]
    for i, col in enumerate(costs):
        for j, k in col.items():
            rows[j][i] = k
    return costs, rows


def kraft(neighborhoods, peak, shift):
    powers = [power(p, k) for k in range(14)]
    sums = [total(powers[k] for k in row.values()) for row in neighborhoods]
    need(peak in sums and all(sign(add(peak, neg(t))) >= 0 for t in sums), "maximum")
    need(sign(add(mul(powers[shift-1], peak), minus)) > 0 and
         sign(add(mul(powers[shift], peak), minus)) < 0, "least integer shift")
    need(total(sums) == (1373, 0, -994, 0), "absolute mass")
    # Actual prefixes: start with one free root. A free slot of price k
    # splits to k+1 and k+2. Assign one slot per edge at its stated price.
    # Stop before splitting the unused slots at 12; all remainders have
    # costs 12,13. A positive remainder cannot count as a free success.
    unused = [0, 0]
    for row, t in zip(neighborhoods, sums):
        count = Counter(k+3 for k in row.values())
        f, g = 1, 0
        for j in range(13):
            f -= count[j]
            need(f >= 0, "enough distinct prefixes")
            if j < 12:
                f, g = f+g, f
        need(f+g > 0 and f % 2 == g % 2 == 0, "incomplete; pairable remainder")
        deficit = add(one, neg(mul(powers[3], t)))
        need(deficit == tuple(f*u+g*v for u, v in zip(powers[12], powers[13])),
             "individual missing mass")
        unused[0] += f
        unused[1] += g
    missing = add((len(sums), 0, 0, 0), neg(mul(powers[3], total(sums))))
    need(missing == (4352, 0, -5728, 0) and unused == [189184, 116896],
         "both remainder totals")
    print("peak (1,p)", peak[::2], "minimum extra cost", shift,
          "unused at +3, prices 12/13", unused)


def squares(cols, rows):
    edges = {(i, j): 0 for i, col in enumerate(cols) for j in col}
    index = dict(zip(edges, range(len(edges))))
    n = len(cols)
    # Distinct copies of the stages are essential for a two-sided factor.
    parent = list(range(2*n))

    def root(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    for i, j in edges:
        parent[root(i)] = root(j+n)
    sizes = Counter(root(u) for u in range(2*n))
    need(Counter(sizes.values()) == {2: 256, 4: 288, 6: 32, 126: 1}, "components")
    rank = len(edges)-2*n+len(sizes)
    basis = {}
    count = 0
    for j, row in enumerate(rows):
        for i, k in combinations(row, 2):
            for t in cols[i].keys() & cols[k].keys():
                if t <= j:
                    continue
                count += 1
                v = sum(1 << index[x] for x in ((i, j), (i, t), (k, j), (k, t)))
                while v:
                    pivot = v.bit_length()
                    if pivot not in basis:
                        basis[pivot] = v
                        break
                    v ^= basis[pivot]
    need(count == 6032 and len(basis) == rank == 673, "full square rank over GF(2)")
    # Stronger than rank over GF(2): integer generation by squares.
    # At removal, all neighbors of a vertex have nested neighborhoods.
    # A cycle through that vertex can therefore be shortened by a square
    # (or is itself a square). This covers nonzero complex ratios too.
    left, right = [set(x) for x in cols], [set(x) for x in rows]
    for side, opposite in ((left, right), (right, left)):
        for i, ns in enumerate(side):
            chain = sorted((opposite[j] for j in ns), key=len)
            if all(x <= y for x, y in zip(chain, chain[1:])):
                for x in chain:
                    x.remove(i)
                ns.clear()
    need(not any(left) and not any(right), "no residual edges after nested elimination")
    print("edges", len(edges), "components", len(sizes), "squares", count,
          "GF(2) ranks", len(basis), rank)


if __name__ == "__main__":
    columns, rows = integer(*clock(word(True), leaves()))
    kraft(columns, (-5, 0, 12, 0), 2)
    kraft(rows, (9, 0, -8, 0), 3)
    squares(columns, rows)
