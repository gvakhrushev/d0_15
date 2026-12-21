#!/usr/bin/env python3
"""A bounded trace has zero logarithmic coefficient. Compare a harmonic spectrum."""
from fractions import Fraction as F
from math import exp, fsum, log1p

from golden_arithmetic import add, mul, positive, powphi, scale
from vp_alpha_profinite_spectral_tower import LIMIT, MULT, ONE, RATIO, partial

MU2 = F(12288, 5)


def main():
    # log(1+K) > 11 log 2 >= 11/2 for every full block. Use that exact
    # lower bound to avoid rounding a small tail to zero in the comparison.
    gap = add((11*MU2/2, 0), scale(-1, LIMIT))
    if not positive(gap):
        raise AssertionError("mu2 comparison")
    for m in (1000, 10000, 100000):
        K = MULT * (m+1)
        if K < 2**11 or not positive(add(LIMIT, scale(-1, partial(m)))):
            raise AssertionError(("logarithmic bound", m))
    # Even an extra factor phi^n per grade leaves ratio phi^-2.
    if mul(RATIO, powphi(1)) != powphi(-2):
        raise AssertionError("growth ratio")
    phi = powphi(1)
    total, term = (0, 0), ONE
    for _ in range(2000):
        total = add(total, term)
        term = mul(term, powphi(-2))
    if total != mul(phi, add(ONE, scale(-1, powphi(-4000)))) or not positive(add(phi, scale(-1, total))):
        raise AssertionError("weighted sum through grade 1999")
    # A finite heat trace at fixed K is bounded by K for nonnegative energies.
    # At s=1/K² this gives s Tr exp(−sD) <= 1/K. A harmonic sequence, in
    # contrast, changes the law even within the very first constant block.
    K = MULT
    s = 1/K**2
    if not 0 < s*K*exp(-s) <= 1/K < MU2:
        raise AssertionError("finite heat control")
    N = 10**6
    harmonic = fsum(float(MU2)/j for j in range(1, N+1)) / log1p(N)
    if not float(MU2) < harmonic < float(MU2)+120:
        raise AssertionError("harmonic control")
    print(f"PASS bounded trace, log limit 0. Harmonic comparison at {N} terms = {harmonic:.6f}")


if __name__ == "__main__":
    main()
