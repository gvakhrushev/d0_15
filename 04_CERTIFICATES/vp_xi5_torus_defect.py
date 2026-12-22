#!/usr/bin/env python3
"""vp_xi5_torus_defect.py — D0 certificate (exact arithmetic in Z[phi], no floats)

CLAIM (THE, promoted): xi5 is the integerization defect of the torus address.
    (i)   phi^5 = 11 + phi^-5            [exact identity in Z[phi]]
    (ii)  xi5 := phi^-5 = phi^5 - L5,  L5 = 11 = |V_11| (memory-torus zone)
    (iii) Tr(T^5) = -11 for the toral time operator T, chi_T = x^2 + x - 1
    => GOLDEN §52 address language "11 + xi5" is the exact odd-n Lucas identity;
       the alpha-form correction term is the torus-address rounding error.

The difference from an empirical reference and the arithmetic
Delta_alpha (topological minus algebraic) are separate comparisons.
"""
from golden_arithmetic import mul, powphi

if not __debug__:
    raise RuntimeError("Run this certificate with assertions enabled.")

p5 = powphi(5)
ip5 = powphi(-5)
assert p5 == (3, 5) and ip5 == (-8, 5)
assert mul(p5, ip5) == (1, 0)
assert (p5[0] - 11, p5[1]) == ip5
s5 = (p5[0] + p5[1], -p5[1])  # phi -> 1-phi
assert (p5[0] + s5[0], p5[1] + s5[1]) == (11, 0)
print("PASS_ADDRESS  phi^5 = 11 + phi^-5, Lucas(5)=11")

T = [[0, 1], [1, -1]]
def mmul(A, B):
    return [[A[0][0]*B[0][0]+A[0][1]*B[1][0], A[0][0]*B[0][1]+A[0][1]*B[1][1]],
            [A[1][0]*B[0][0]+A[1][1]*B[1][0], A[1][0]*B[0][1]+A[1][1]*B[1][1]]]
P = [[1,0],[0,1]]
for _ in range(5):
    P = mmul(P, T)
tr5 = P[0][0] + P[1][1]
assert tr5 == -11
print("[3] EXACT: Tr(T^5) = -11 = -(L5)  (5th time-return lands on the torus address)  PASS")

print("PASS_XI5_TORUS_DEFECT")
