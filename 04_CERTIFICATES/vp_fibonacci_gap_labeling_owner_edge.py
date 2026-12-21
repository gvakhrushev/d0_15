#!/usr/bin/env python3
"""D0-GAP-LABELING-OWNER-EDGE-001. Exact trace identities and finite spectra.

Spacing ranks come from numerical diagonalization. For each rank, the
congruence and distance to the proposed label are checked exactly. This
does not establish the trace theorem or opening of all infinite-volume gaps.
"""

import sympy as sp
from vp_gap_labeling_d0_tiling_hull import widest, witnesses, word_at_size
from vp_ktheory_gap_labels_finite import GOLD, SILVER


def trace_identities():
    a = sp.Matrix([[1, 1], [1, 0]])
    t = sp.Matrix([[0, 1], [1, -1]])
    if a.inv() != t or a.trace() == t.trace():
        raise AssertionError("The two inverse generators must have different traces")

    def invariant(x, y, z):
        return x*x + y*y + z*z - 2*x*y*z - 1

    x, y, z, energy, coupling = sp.symbols("x y z E lambda")
    if sp.expand(invariant(y, z, 2*y*z - x) - invariant(x, y, z)) != 0:
        raise AssertionError("Trace map changed the invariant")
    seed = invariant((energy-coupling)/2, energy/2, 1)
    if sp.expand(seed - coupling**2/4) != 0:
        raise AssertionError("Hamiltonian embedding changed the invariant")


def compare(word, coupling, count, numerator, slope, control):
    _, counts = widest(word, coupling, count)
    size = len(word)
    # First use the exact finite slope of the actual substitution word.
    for k in counts:
        if len(witnesses(k, size, slope, numerator)) != 1:
            raise AssertionError(f"No unique joint witness at k={k}, N={size}")
    # Then drop the congruence on BOTH sides. The same counts, coefficient
    # bound and two-state tolerance now test the two irrational slopes.
    hits = [sum(bool(witnesses(k, size, s)) for k in counts) for s in (slope, control)]
    print(f"N={size}, coupling={coupling}, ranks={count}, own={hits[0]}, alternate={hits[1]}")
    if hits[0] != count or hits[1] >= count:
        raise AssertionError("The proposed frequency failed to discriminate")


def main():
    trace_identities()
    fib = word_at_size(987)
    silver = word_at_size(577, "aab")
    if (fib.count("a"), silver.count("b")) != (610, 169):
        raise AssertionError("Word frequencies changed")
    for coupling in (1, 4):
        compare(fib, coupling, 25, 610, GOLD, SILVER)
    compare(silver, 1, 15, 169, SILVER, GOLD)
    print("PASS D0-GAP-LABELING-OWNER-EDGE-001")


if __name__ == "__main__":
    main()
