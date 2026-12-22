#!/usr/bin/env python3
"""D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001."""
from itertools import product

from vp_higgs_phason_orbit_nontriviality import QNC, orbit
from vp_higgs_return_quotient_action import I, MOD, T, mul


def main():
    if mul(T, T) != tuple((x-y) % MOD for x, y in zip(I, T)):
        raise ValueError("T² = I − T is required for polynomial reduction")
    # Matching the four entries of XT = TX gives c = b and d = a − b.
    family = {(a, b, b, (a-b) % MOD) for a, b in product(range(MOD), repeat=2)}
    if len(family) != MOD**2 or any(mul(q, T) != mul(T, q) for q in family):
        raise ValueError("centralizer")
    projectors = {q for q in family if mul(q, q) == q}
    if len(projectors) != 8 or any(orbit(q) != {q} for q in projectors):
        raise ValueError("fixed idempotents")
    if QNC in family or mul(T, QNC) == mul(QNC, T):
        raise ValueError("diag(1,0) must be outside this family")
    print("All 1936 matrices aI + bT commute. Exactly eight are idempotent.")
    print("Every one of these eight is fixed by conjugation.")
    print("PASS_HIGGS_CONDENSATION_PRESENT_CORE_MAXIMALITY_NOGO")


if __name__ == "__main__":
    main()
