#!/usr/bin/env python3
"""D0-GAP-W-WITNESS-PLUS-ONE-001. An invariant operator and an address differ."""
from fractions import Fraction
from itertools import product

from window_forcing_check import check, selected_addresses


# Elements: (s, u) with s in {+1,-1}, u in {'1','i','j','k'};  8 elements.
UNITS = ["1", "i", "j", "k"]
Q8 = [(s, u) for s in (1, -1) for u in UNITS]

# Basis multiplication: (sign, unit) for u*v.
BASIS = {
    ("1", "1"): (1, "1"), ("1", "i"): (1, "i"), ("1", "j"): (1, "j"), ("1", "k"): (1, "k"),
    ("i", "1"): (1, "i"), ("i", "i"): (-1, "1"), ("i", "j"): (1, "k"), ("i", "k"): (-1, "j"),
    ("j", "1"): (1, "j"), ("j", "i"): (-1, "k"), ("j", "j"): (-1, "1"), ("j", "k"): (1, "i"),
    ("k", "1"): (1, "k"), ("k", "i"): (1, "j"), ("k", "j"): (-1, "i"), ("k", "k"): (-1, "1"),
}

def mul(a, b):
    s, u = BASIS[(a[1], b[1])]
    return (a[0] * b[0] * s, u)

ONE = (1, "1")
closure = all(mul(a, b) in Q8 for a in Q8 for b in Q8)
assoc = all(mul(mul(a, b), c) == mul(a, mul(b, c)) for a in Q8 for b in Q8 for c in Q8)
identity = all(mul(ONE, a) == a and mul(a, ONE) == a for a in Q8)
inverses = all(any(mul(a, b) == ONE and mul(b, a) == ONE for b in Q8) for a in Q8)
nonabelian = any(mul(a, b) != mul(b, a) for a in Q8 for b in Q8)
center = [x for x in Q8 if all(mul(g, x) == mul(x, g) for g in Q8)]
check(closure and assoc and identity and inverses and nonabelian, "Q8 table")
check(len(Q8) == 8 and set(center) == {(1, "1"), (-1, "1")}, "Q8 centre")
check(all(mul(g, x) != x for g in Q8 if g != ONE for x in Q8), "free left action")
check(all(mul(g, z) == mul(z, g) for g in Q8 for z in center), "conjugation fixes the centre")


def average_diagonal(diagonal):
    """Mean of the eight cyclic conjugates of a diagonal operator."""
    n = len(diagonal)
    return [Fraction(sum(diagonal[(i - k) % n] for k in range(n)), n) for i in range(n)]


check(average_diagonal(range(1, 9)) == [Fraction(9, 2)] * 8, "operator needs no extra mark")
check(average_diagonal([1] + [0]*7) == [Fraction(1, 8)] * 8, "phase erased")
check(len(set(product((0, 1), repeat=3))) == len(Q8), "signed role count")
for shift in range(1, 8):
    for m in range(5):
        expected = [8] if m == 1 else []
        check(selected_addresses(m, shift=shift) == expected, (shift, m))
check(selected_addresses(0, shift=0) == list(range(8)), "no rotation constraint")
check(selected_addresses(2, relabel=False) == [8, 9], "two labelled marks")
print("PASS single invariant address for m=1. Allowing names or storing an operator changes the test.")
