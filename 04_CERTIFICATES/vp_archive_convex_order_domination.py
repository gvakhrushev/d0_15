#!/usr/bin/env python3
"""Exact conditional means for the Gaussian coupling in Book 06 §06.26.

For G standard normal, E[G | sign G = s] = sqrt(2/pi) s. Set
c = sqrt(pi/2)/5 < 1 and condition on the signs of the four coordinates.
Then E[cG | signs] is the rational vector signs/5. The finite table below
groups these conditional means by a uniformly selected signed axis.
"""

from fractions import Fraction as F
from itertools import product

from vp_archive_subgaussian_hst_admissibility import DIM, RADIUS, cross, require


def conditional_moments(targets, assignments) -> bool:
    counts = [0] * len(targets)
    sums = [[F(0)] * DIM for _ in targets]
    for atom, signs in assignments:
        counts[atom] += 1
        for k in range(DIM):
            sums[atom][k] += F(signs[k], 5)
    return all(n == 8 and all(total == n * t for total, t in zip(row, x))
               for n, row, x in zip(counts, sums, targets))


def main() -> None:
    targets = [tuple(F(str(x)) for x in row) for row in cross()]
    require(F(str(RADIUS)) == F(1, 5) and len(targets) == 8, "fixed cross")
    # pi < 4 gives c² < 2/25 < 1. The table itself uses no approximation to pi.
    pairs = [(2*i + int(s[i] < 0), s) for s in product((-1, 1), repeat=DIM)
             for i in range(DIM)]
    require(len(pairs) == 64 and conditional_moments(targets, pairs), "barycentres")
    require(not conditional_moments(targets, [(i ^ 1, s) for i, s in pairs]), "sign reversal")
    require(not conditional_moments(targets, pairs[1:]), "lost mass")
    shifted = [tuple(x + F(3, 100) for x in row) for row in targets]
    require(not conditional_moments(shifted, pairs), "biased target")
    require(not conditional_moments([targets[0]] * 8, pairs), "incorrect projection")
    print("64 equiprobable (axis, signs) cases. Eight exact masses and conditional means.")
    print("PASS_ARCHIVE_CONVEX_DOMINATION")


if __name__ == "__main__":
    main()
