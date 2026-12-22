#!/usr/bin/env python3
"""Book 06 §06.34. Count the actual lift rows for each of the 16 sectors."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import prod


def trace_1d_mass(L: int, mutate: bool = False) -> int:
    gram = Counter(y % L for y in range(L + 1))
    if mutate:
        gram[0] += 1
    return sum(gram.values())


def gram_diagonal(L, sector):
    # Every surviving row reads exactly one coarse address.
    return Counter(
        tuple(i % L for i in y)
        for y in product(range(L + 1), repeat=4)
        if all(y[r] < L for r in sector)
    )


def test_hodge_weights():
    for L in (2, 3, 4):
        raw = normalized = scaled = 0
        ratio = Fraction(L + 1, L)
        for flags in product((False, True), repeat=4):
            sector = {r for r, occupied in enumerate(flags) if occupied}
            k = len(sector)
            gram = gram_diagonal(L, sector)
            expected = {
                x: prod(2 if r not in sector and x[r] == 0 else 1 for r in range(4))
                for x in product(range(L), repeat=4)
            }
            if dict(gram) != expected:
                raise AssertionError((L, sector, "wrong site multiplicities"))
            trace = sum(gram.values())
            if trace != L**k * trace_1d_mass(L)**(4-k):
                raise AssertionError((L, sector, trace))
            raw += trace
            normalized += Fraction(trace, L**k)
            scaled += trace * ratio**(2*k)

        values = raw, normalized, scaled
        if values != ((2*L+1)**4, (L+2)**4, (L+1 + L*ratio**2)**4):
            raise AssertionError((L, values))
        if L == 2 and values != (625, 256, Fraction(50625, 16)):
            raise AssertionError(values)
        if L == 2 and (trace_1d_mass(L, mutate=True) + 1)**4 == normalized:
            raise AssertionError("Mutation control failed to detect a changed mass")
        print(f"L={L} counting={raw} partial={normalized} scaled={scaled}")


if __name__ == "__main__":
    test_hodge_weights()
    print("PASS: vp_archive_hodge_weight_owner")
