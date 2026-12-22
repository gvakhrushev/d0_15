#!/usr/bin/env python3
"""D0-TIME-2D-PISOT-001. Exact polynomial and root checks for phi."""
from math import isqrt

from golden_arithmetic import mul

if not __debug__:
    raise RuntimeError("Run certificate without -O")

# minimal polynomial p(x) = x^2 - x - 1 (monic integer => phi is an algebraic integer)
p = [1, -1, -1]            # coeffs of x^2, x^1, x^0
assert p[0] == 1
def ev(x):                # p(x)
    return p[0]*x*x + p[1]*x + p[2]
# sign change f(1)<0<f(2) => the real root phi lies in (1,2)
assert ev(1) < 0 < ev(2), (ev(1), ev(2))
print("[1] phi is the root of x^2-x-1 in (1,2); monic => algebraic integer  PASS")

# irreducible over Q  <=>  discriminant 5 is not a perfect square
disc = p[1]*p[1] - 4*p[0]*p[2]      # b^2 - 4ac = 1 + 4 = 5
assert disc == 5 and isqrt(disc)**2 != disc
print("[2] EXACT: discriminant = 5 (not a square) => irreducible => deg Q(phi) = 2  PASS")

# Pisot: conjugate psi = 1 - phi satisfies psi in (-1,0) => |psi| < 1.
# phi in (1,2) (item 1) => psi = 1 - phi in (-1, 0).  (exact bracket, no floats)
# verify psi solves the same minimal polynomial and the Vieta relations:
#   phi + psi = 1,  phi * psi = -1  (so |product of conjugates| = 1, one root |.|>1)
# represented in Q(phi): phi=(0,1), psi=(1,-1) meaning a+b*phi
PHI, PSI = (0, 1), (1, -1)
assert (PHI[0]+PSI[0], PHI[1]+PSI[1]) == (1, 0)     # phi+psi = 1
assert mul(PHI, PSI) == (-1, 0)               # phi*psi = -1
# psi^2 = psi + 1 in (0,1) since psi in (-1,0): the conjugate is strictly inside unit disk
assert mul(PSI, PSI) == (PSI[0]+1, PSI[1])          # psi^2 = psi + 1
print("[3] EXACT: conjugate psi=1-phi in (-1,0), |psi|<1 => phi is Pisot  PASS")

assert disc != 1 and len(p) - 1 == 2
print("Degree two. Selecting a time space needs a separate argument.")
print("PASS_TIME_2D_PISOT")
