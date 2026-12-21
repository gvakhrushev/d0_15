#!/usr/bin/env python3
"""D0-ALPHA-MU2-FULL-LEDGER-001. What fixes the finite multiplicity?"""
from fractions import Fraction as F
from itertools import product

from vp_cvft_clifford_fock_capacity import exterior_dim


def mul(x, y):
    """Exact multiplication in the basis (1, φ)."""
    a, b = x
    c, d = y
    return a*c + b*d, a*d + b*c + b*d


def reduced_weight(coefficient=F(6, 5)):
    # π₀ = coefficient · φ² and φ⁻² = 2 − φ.
    return mul((coefficient, coefficient), (2, -1))


def main():
    n = 11
    records = set(product((0, 1), repeat=n))
    # A closed family containing the empty record and admitting every individual
    # toggle contains each mask obtained by toggling a chosen subset once.
    reached = {(0,)*n}
    for i in range(n):
        reached |= {v[:i] + (1 - v[i],) + v[i+1:] for v in reached}
    if reached != records or len(reached) != exterior_dim(n) or len(reached) != 2048:
        raise ValueError("independent toggles")
    # The even subspace is permutation-invariant. Test adjacent generators.
    even = {v for v in records if sum(v) % 2 == 0}
    if len(even) != 1024 or any(v[:i] + (v[i+1], v[i]) + v[i+2:] not in even
                              for v in even for i in range(n - 1)):
        raise ValueError("even-degree control")
    if (1,) + (0,)*(n-1) in even:
        raise ValueError("a single toggle must leave the even subspace")
    a, b = reduced_weight()
    if b != 0 or a*len(reached) != F(12288, 5) or a*len(even) != F(6144, 5):
        raise ValueError("full or even trace")
    if reduced_weight(F(5, 4))[0]*len(reached) == F(12288, 5):
        raise ValueError("wrong weight control")
    if any(count == len(reached) for count in (32, 2, exterior_dim(9), exterior_dim(13))):
        raise ValueError("alternative dimensions")
    print("Independent toggles and equal weight 6/5 give 12288/5 on the full record.")
    print("Permutation symmetry alone also permits the even trace 6144/5.")
    print("PASS_ALPHA_MU2_FULL_LEDGER")


if __name__ == "__main__":
    main()
