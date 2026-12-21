"""Compare the two counts in Book 01. Their actions need not agree."""
from collections import Counter
from fractions import Fraction
from itertools import product

from comparison_statistics import require
from vp_step_two_and_line_count_nogo import exchange_tests, steps, zone_capacities as zones
from vp_toral_return_group_origin_of_scene import lucas, toral_inventory
from vp_typed_memory_and_atomicity import support_inventory, swap_mask


def is_arithmetic(z):
    d = steps(z)
    return len(set(d)) == 1 and d[0] > 0


def inventory(q, r):
    live = list(product(product(range(q), repeat=r), (-1, 1)))
    return support_inventory(live, q, r)


def swap(entry):
    mask, mode, state = entry
    if mode == "live":
        pair, sign = state
        state = (pair[::-1], sign)
    else:
        state = state[::-1]
    return swap_mask(mask), mode, state


def typed_inventory():
    entries = set(inventory(2, 2))
    sizes = Counter(mask for mask, _, _ in entries)
    require(sizes == {0: 9, 1: 11, 2: 11, 3: 13}, "mask counts")
    masks = {min(m, swap_mask(m)) for m in sizes}
    reps = sorted(sizes[m] for m in masks)
    require(reps == zones(2, 2) and sum(reps) == 33, "mask representatives")
    require(len(entries) - sum(reps) == reps[1], "omitted mask")
    require({swap(e) for e in entries} == entries, "swap closure")
    require(all(swap(swap(e)) == e for e in entries), "involution")
    fixed = sum(swap(e) == e for e in entries)
    orbits = {frozenset((e, swap(e))) for e in entries}
    require((fixed, len(orbits)) == (12, 28), "entry orbits")
    signed = {s for _, mode, s in entries if mode == "live"}
    roles = {pair for pair, _ in signed}
    require(len(entries) == len(sizes)*reps[1], "mean mask size")
    return len(roles), steps(reps)[0], len(signed), reps[1], len(entries)


def main():
    hits = [(q, r) for q in range(2, 301) for r in range(2, 13)
            if is_arithmetic(zones(q, r))]
    require(hits == [(2, 2)], hits)
    require(all(is_arithmetic(zones(q, 1)) for q in range(2, 50)), "two levels")
    z = zones(2, 2)
    require(z == [9, 11, 13] and zones(3, 2) == [19, 22, 28], "alphabet control")
    require(Fraction(sum(n*n for n in z), sum(z)**2) == Fraction(371, 1089), "pair rate")
    for q in range(2, 20):
        for r in range(1, 8):
            d = [q] + [q**k - q**(k-1) for k in range(2, r+1)]
            require(steps(zones(q, r)) == d, (q, r))
    for q in range(1, 6):
        for r in range(5):
            entries = inventory(q, r)
            total = 2**r * (2*q**r + 1) + (1+q)**r - 1
            require(len(set(entries)) == len(entries) == total, (q, r))
    exchange_tests()
    typed = typed_inventory()
    require(typed == toral_inventory() == (4, 2, 8, 11, 44), "agreement")

    seq = lucas(80)
    counts = [v if n % 2 else v-2 for n, v in enumerate(seq) if n]
    require(max(counts) > 2*5000**2 and max(seq) > 2000**3 + 2001, "return coverage")
    hits = [q for q in range(1, 5001) if zones(q, 2)[1] == next(c for c in counts if c > 2*q*q)]
    require(hits == [1, 2, 42], hits)
    require([q for q in range(1, 5001) if zones(q, 2)[1] in seq] == hits, "Lucas test")
    require([q for q in range(1, 2001) if q**3+q+1 in seq] == [1, 2, 8], "cubic test")
    require(not any(is_arithmetic(zones(q, 2)) for q in (1, 42)), "centering")
    print("PASS independent computations of", typed, "and 28 full-state exchange orbits")
    print("PASS q=42 matches the centre and violates equal steps")


if __name__ == "__main__":
    main()
