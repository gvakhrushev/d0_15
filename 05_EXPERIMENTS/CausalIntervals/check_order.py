#!/usr/bin/env python3
"""Test the order statistics independently of any metric or field values."""
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import factorial

from interval import chain_floor, flat_chain, flat_cover_bound, order_data, reach


def check(ok, name):
    if not ok:
        raise ArithmeticError(name)


def report(n, edges):
    return order_data(n, edges, measure_width=True)[1]


def two_wires():
    """Follow both valid AB/BA coordinates in the four-slot experiment."""
    for route in ((0, 1, 2, 3), (0, 2, 1, 3)):
        for turns in (1, 2, 4):
            gates = route*turns
            end = 2*len(gates)+1
            # Complementing a control bit preserves input differences.
            # A controlled flip adds the difference in the control.
            edges = [(i, i+2) for i in range(end-1)]
            diff = 0
            for t, op in enumerate(gates):
                if op >= 2:
                    edges.append((2*t, 2*t+3))
                    diff ^= 1
            down, up = reach(end+1, edges)
            check(not diff and up[0] >> end, "path with no final response")
            inside = [i for i in range(1, end) if (up[0] & down[end]) >> i & 1]
            index = {v: i for i, v in enumerate(inside)}
            arcs = [(index[i], index[j]) for i, j in edges if i in index and j in index]
            n = len(inside)
            row = report(n, arcs)
            check(row["width"] == 2, "two actual chains")
            split = [a for k, (i, j) in enumerate(arcs) for a in ((i, n+k), (n+k, j))]
            m = n+len(arcs)
            projected = [a & ((1 << n)-1) for a in reach(m, split)[1][:n]]
            check(reach(n, arcs)[1] == projected, "old order after subdivision")
            other = report(m, split)
            check(row["f2"] != other["f2"], "new names change the measure")
            if turns == 1:
                expected = ((4, Q(5, 12), Q(1, 12), Q(17, 42), Q(19, 210))
                            if route[1] == 1 else
                            (5, Q(3, 10), Q(1, 30), Q(5, 18), Q(5, 126)))
                check((n, row["f2"], row["f3"], other["f2"], other["f3"]) == expected,
                      "four slots in both orders")
            print(route, turns, n, row["f2"], row["f3"], row["flat_iid_width_tail_upper"])


def small_orders():
    """Every forward edge set up to six events. No shared closure routine."""
    total = 0
    for n in range(3, 7):
        nodes = range(n)
        pairs = list(combinations(nodes, 2))
        masks = {a: 1 << i for i, a in enumerate(pairs)}
        possible = [(size, sum(masks[a] for a in combinations(c, 2)))
                    for size in range(2, n+1) for c in combinations(nodes, size)]
        names = [*nodes[1::2], *nodes[::2]]
        for encoded in range(1 << len(pairs)):
            bits = encoded
            while True:
                more = bits
                for i, j, k in combinations(nodes, 3):
                    if bits & masks[i, j] and bits & masks[j, k]:
                        more |= masks[i, k]
                if more == bits:
                    break
                bits = more
            edges = [(names[i], names[j]) for i, j in pairs if encoded & masks[i, j]]
            row = report(n, edges)
            counts, w = [0]*(n+1), 1
            for k, mask in possible:
                counts[k] += (bits & mask) == mask
                if not bits & mask:
                    w = max(w, k)
            check(w == row["width"] and all(counts[k] == row["C"+str(k)]
                                             for k in range(2, min(n, 4)+1)), "brute order")
            check(all(counts[k] >= chain_floor(n, w, counts[2], k) for k in range(2, n+1)),
                  "width inequality")
            total += 1
    print(total, "forward graphs, exact counts and maximum antichain by subsets.")


def rectangles():
    edges = [(i, i+1) for i in range(225) if i % 9 != 8]
    sizes = [(2, 4)]*200 + [(4, 4), (2, 2)]
    for (i, j), (a, b) in zip(permutations(range(25), 2), sizes):
        edges.append((9*i+a-1, 9*j+9-b))
    return edges


def triangle_edges(m):
    """The front edge for each row forces the entire triangle by transitivity."""
    n = 25*m
    edges = [(i, i+1) for i in range(n) if (i+1) % m]
    for i, j in permutations(range(25), 2):
        # x/a + y/b < 1 for x=(2*r+1)/(2*n), y=(2*s+1)/(2*n).
        a, b, scale = (100, 100, 1) if (j-i) % 25 <= 4 else (500, 980, 7)
        for r in range(m):
            top = ((2*n*scale-(2*r+1)*a-1)//b-1)//2
            if top < 0:
                break
            edges.append((m*i+r, m*(j+1)-1-top))
    return edges


def sharpness():
    p, t, h = map(flat_chain, (2, 3, 4))
    check((p, t, h) == (Q(1, 20), Q(1, 2100), Q(1, 705600)), "four flat dimensions")
    for k, w, target in ((3, 24, t), (4, 35, h)):
        u = Q(1, 100) if k == 3 else Q(3, 400)
        bound = (Q(1, factorial(k)*w**(k-1)) + u**(k-2)/factorial(k-2)
                 * (p-Q(1, 2*w)-Q(w*(w-1)*(k-2), 2*k)*u*u))
        check(2*w*u < 1 and bound > target, "width excluded by the moments")
    p25, t25 = Q(1, 50), Q(1, 3750)
    for count, a, b in [(100, Q(1, 100), Q(1, 100)), (500, Q(7, 500), Q(1, 140))]:
        check(max(a, b) < Q(1, 50), "no two cross edges in a chain")
        p25 += count*a*b/2
        t25 += count*a*b*(a+b)/6
    check((p25, t25) == (p, t) and Q(1, 24*25**3) > h, "25 chains")
    for m in (28, 140, 560):
        n = 25*m
        _, row = order_data(n, triangle_edges(m))
        print(n, "triangle limits", float(row["f2"]), float(row["f3"]), row["width_at_least"])
        check(abs(row["f2"]-p)*n < 3 and abs(row["f3"]-t)*n < 1 and row["f4"] > h,
              "finite triangles")

    row = report(225, rectangles())
    check((row["width"], row["f2"], row["f3"], row["C4"]) == (25, p, t, 6019),
          "identical pair and triple fractions, different fourth")
    check(row["order_balance"] == 33*(1-row["f4"]/h) < -20, "order balance")
    prob = flat_cover_bound(225, 25)
    check(prob < Q(315, 10**142) and row["flat_iid_width_tail_upper"] == "2^-463"
          and prob <= Q(1, 2**463), "rounded upper bound")
    print("225 events", row)


if __name__ == "__main__":
    two_wires()
    sharpness()
    small_orders()
