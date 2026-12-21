"""Two independent conditions on step size in Book 01 §01.22a."""
from itertools import product

from comparison_statistics import require
from vp_typed_memory_and_atomicity import MISSING, partials


def atomic_classes(q, k):
    return 1 if k == 0 else 1 + q**k


def zone_capacities(q, r):
    return [2*q**r + atomic_classes(q, k) for k in range(r+1)]


def steps(zones):
    return [b-a for a, b in zip(zones, zones[1:])]


def exchange_tests():
    signed = list(product(range(2), range(2), (-1, 1)))
    nonempty = [s for s in partials(2, 2) if s != (MISSING, MISSING)]
    require(len(signed) == len(nonempty) == 8, "eight-element carriers")
    fixed = [(a, b, o) for a, b, o in signed if a == b]
    require(fixed == [(0, 0, -1), (0, 0, 1), (1, 1, -1), (1, 1, 1)], "fixed signed states")
    require([p for p in nonempty if p == p[::-1]] == [(0, 0), (1, 1)], "fixed partials")


def main():
    for q in range(1, 100):
        d = steps(zone_capacities(q, 2))
        require(d == [q, q*(q-1)] and (d[0] == d[1]) == (q == 2), q)
    for k in range(1, 20):
        require((2*k*k < 8) == (k < 2) and (2*k*k > 8) == (k > 2), k)
    require(zone_capacities(2, 2) == [9, 11, 13], "binary ladder")
    require(zone_capacities(2, 3) == [17, 19, 21, 25], "third line")
    require(steps(zone_capacities(2, 4)) == [2, 2, 4, 8], "fourth line")
    exchange_tests()
    print("PASS arithmetic steps, separate collision equation and swap characters")


if __name__ == "__main__":
    main()
