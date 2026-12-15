"""Local cross ratios on the full stage space of the G3 clock.

The fixture is coherent. No intermediate path is read. Independent factors
here belong to elementary two-port blocks, not arbitrary whole-path prices.
"""
from collections import Counter
from fractions import Fraction
from math import prod

from check_clock_gain import address_tree, clock_rows, need


BIRTH = {0: 4, 4: 8, 6: 16}
SQUARE = {2: 4, 3: 4, 7: 16}


def terminal(x):
    return x ^ 8 if x & 16 else x  # the final CX is its own inverse


def paths(start):
    """Map (output,input) to ordered (node,row,column) factors and the sign."""
    result = {}

    def put(i, j, steps, sign=1):
        need((i, j) not in result, "no two histories for a fixed matrix entry")
        for (kind, _, _), r, c in steps:
            if (r, c) == ((1, 0) if kind == "analysis" else (0, 1)):
                sign *= -1
        result[i, j] = steps, sign

    for s in range(9):
        for x in range(start[s+1]-start[s]):
            j = start[s]+x
            if s in BIRTH:
                for r in (0, 1):
                    put(start[s+1]+x+r*BIRTH[s], j, [(("synthesis", s, x), r, 0)])
            elif s in SQUARE:
                mask = SQUARE[s]
                base, c = x & ~mask, int(bool(x & mask))
                for r in (0, 1):
                    put(start[s+1]+base+r*mask, j, [(("square", s, base), r, c)])
            elif s == 1:
                put(start[2]+(x ^ 1 if x & 4 else x), j, [], -1 if x & 4 and x & 1 else 1)
            elif s == 5:
                put(start[6]+(x ^ 8 if x & 4 else x), j, [])
            else:
                y = terminal(x)
                prefix = []
                for birth, mask in reversed(list(BIRTH.items())):
                    base, c = y % mask, int(bool(y & mask))
                    node = ("analysis", birth, base)
                    for r in (0, 1):
                        put(start[birth+1]+base+r*mask, j, prefix+[
                            (node, 1, c), (("synthesis", birth, base), r, 1)])
                    prefix.append((node, 0, c))
                put(y % 4, j, prefix)
    return result


def rectangle(node, start):
    kind, s, x = node
    mask = SQUARE[s] if kind == "square" else BIRTH[s]
    i, j = start[s+1]+x, start[s]+x
    if kind == "square":
        return (i, i+mask), (j, j+mask)
    end = start[8]+terminal(x)
    if kind == "synthesis":
        # One old input and one terminal input reaching its birth defect.
        return (i, i+mask), (j, end)
    # All other bits agree after the chosen pair. Mean goes to the root.
    return (x % 4, i), (end, start[8]+terminal(x+mask))


def check():
    rows, lengths, stages = clock_rows()
    start = [stages.index(s) for s in range(9)]+[len(rows)]
    table = paths(start)
    need(len(table) == sum(map(len, rows)) == 400, "full support")
    for j, s in enumerate(stages):
        for _, i, orientation in address_tree(s, j-start[s], start):
            steps, sign = table[i, j]
            need(sign == orientation and sum(1+(r != c) for _, r, c in steps) == lengths[j][i],
                 "sign and exponent against exact T")
    nodes = sorted({node for steps, _ in table.values() for node, _, _ in steps})
    counts = Counter(node[0] for node in nodes)
    need(counts == {"analysis": 28, "synthesis": 28, "square": 24}, "all angles")

    # Assign different rational squared cosines and unrelated positive
    # row and column units. Symbolic coefficient checks below also allow
    # all four raw magnitudes per node to vary independently.
    q = {node: Fraction(k+2, 2*k+5) for k, node in enumerate(nodes)}

    def squared(prices):
        return {(i, j): (2*i+3)**2*(3*j+7)**2 *
                prod(prices[node] if r == c else 1-prices[node] for node, r, c in steps)
                for (i, j), (steps, _) in table.items()}

    def ratio(values, node):
        (i, u), (j, v) = rectangle(node, start)
        return values[i, j]*values[u, v]/(values[i, v]*values[u, j])

    values = squared(q)
    for node in nodes:
        rr, cc = rectangle(node, start)
        coeff, orientation = Counter(), 1
        for r, i in enumerate(rr):
            for c, j in enumerate(cc):
                steps, sign = table[i, j]
                orientation *= sign
                need((node, r, c) in steps, "each corner traverses the specified port")
                for factor in [("row", i), ("col", j)]+steps:
                    coeff[factor] += 1 if r == c else -1
        target = {(node, r, c): 1 if r == c else -1 for r in (0, 1) for c in (0, 1)}
        need({key: v for key, v in coeff.items() if v} == target and orientation == -1,
             "only this block survives the signed cross ratio")
        # Disjoint nonzero supports of these coefficient vectors prove
        # independence. For a rotation the signed ratio is -q/(1-q).
        need(ratio(values, node) == (q[node]/(1-q[node]))**2, "independent angles")

    # Changing one analysis rotation is invisible on every open column.
    altered = ("analysis", 0, 0)
    changed = squared({**q, altered: Fraction(2, 3)})
    need(all(changed[i, j] == v for (i, j), v in values.items() if j < start[8]),
         "identical complete open map")
    need([n for n in nodes if ratio(changed, n) != ratio(values, n)] == [altered],
         "one missing terminal constraint leaves a free angle")
    print("132 addresses, 400 unique paths, independent rectangles", dict(counts))


if __name__ == "__main__":
    check()
