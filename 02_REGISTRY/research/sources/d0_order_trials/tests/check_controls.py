#!/usr/bin/env python3
"""Independent negative controls. Compute prices from the 33 named vertices."""
from csv import reader
from fractions import Fraction as Q
from pathlib import Path


def require(result, where):
    if not result:
        raise ValueError(where)


ZONE = (0,) * 9 + (1,) * 11 + (2,) * 13
V = range(len(ZONE))
OUT = tuple(tuple(y for y in V if ZONE[y] != ZONE[x]) for x in V)


def old_line():
    # Each line reads a different coordinate, independently of catalogue.
    # The comparison is internal to the joint retained record. At cut 0
    # one closed packet fits by step 8 but cannot flip the comparison.
    def record(bit):
        return bit, not bit

    def compare(line, catalogue, x, y):
        return record(x)[line] != record(y)[line]

    def view(x, y):
        return record(x), record(y)

    bits = (False, True)
    for x in bits:
        for y in bits:
            for line in (0, 1):
                for catalogue in bits:
                    require(compare(line, catalogue, x, y) == (x != y), "M1 contract")
            require(all(view(a, b) != view(x, y) or (a != b) == (x != y)
                        for a in bits for b in bits), "same evidence, opposite comparison")

    packet = prices(4)[4]
    require(set(packet) == {25} and max(packet) + 6 + 2 <= 7 * 8 - 1, "first tagged packet")
    m = sum(map(len, OUT))
    require(m == 718, "scene")
    pi = [Q(len(out), m) for out in OUT]
    require(sum(pi) == 1, "normalization")
    for y in V:
        require(sum(pi[x] / len(OUT[x]) for x in V if y in OUT[x]) == pi[y],
                "stationary preparation")
    # Fix one named intermediate vertex and one named destination.
    def back(x, y, z):
        require(y in OUT[x] and z in OUT[y], "return")
        return Q(1, len(OUT[x]) * len(OUT[y]))

    u, v = back(0, 9, 0), back(0, 20, 0)
    require((u, v, v - u) == (Q(1, 528), Q(1, 480), Q(1, 5280)), "conditional gap")
    joint = sum(pi[x] * (back(x, 20, 0) - back(x, 9, 0)) for x in range(9))
    require(joint == Q(9, 157960), "stationary gap")
    print(f"old marks fixed, conditional {u} / {v}, joint gap {joint}")


def prices(length):
    walks = [1] * len(V)
    capacities = [1, 2]  # F_2, F_3
    result = []
    for _ in range(length + 1):
        while capacities[-1] < max(walks):
            capacities.append(capacities[-1] + capacities[-2])
        result.append([next(b for b, n in enumerate(capacities[1:]) if n >= w)
                       for w in walks])
        walks = [sum(walks[y] for y in OUT[x]) for x in V]
    return result


def cuts():
    h, cut, end = 20, 25, 30
    vertices = [0, 9] * 15 + [0]
    require(all(y in OUT[x] for x, y in zip(vertices, vertices[1:])), "named route")
    p = prices(end)
    require([p[n][0] for n in (h, cut, end)] == [127, 160, 192], "price cells")

    def missing(c):
        return {(i, n) for n in range(1, len(c)) for i in range(n)
                if c[n] - c[i] < p[n-i][vertices[i]]}

    def experiment(name, extra, crossing):
        paid = [p[n][0] + int(n >= extra) for n in range(end + 1)]
        require(not missing(paid), "actual history")
        # Minimize over all non-negative integer increments along this
        # same named route. The least prefix sums are attained recursively.
        best = paid[:cut + 1]
        for n in range(cut + 1, end + 1):
            best.append(max(best[i] + p[n-i][vertices[i]]
                            for i in range(0 if crossing else cut, n)))
        require(best[:cut + 1] == paid[:cut + 1], "past changed")
        gaps = missing(best)
        require(gaps == (set() if crossing else {(0, 28), (0, 30)}), "crossing obligations")
        x, w = paid[h], paid[cut] - paid[h]
        a, rival = paid[end] - paid[cut], best[end] - best[cut]
        print(name, (x, w, a, rival), "lost windows", sorted(gaps))
        return [name, *map(lambda flag: str(int(flag)),
                           (a == rival, x <= 127, w + a <= 65, not gaps))]

    rows = [experiment(name, extra, crossing) for name, extra, crossing in [
        ("paid", 31, True), ("early", 20, True), ("middle", 25, True),
        ("late", 30, True), ("reset", 31, False)]]
    with Path(__file__).with_name("cuts.csv").open(encoding="utf-8") as f:
        require(list(reader(f)) == [["case", "goal", "early_cap", "deadline", "cross_cut"],
                                    *rows], "independent labels")


if __name__ == "__main__":
    old_line()
    cuts()
