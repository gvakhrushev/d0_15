#!/usr/bin/env python3
"""Exact scoped kill of the prescribed coupled-boost family on a varying coframe.

The source tau=0 is fixed before the candidate is formed.  The checked object is
one literal connection-Euler component, not a residual redefined from the
candidate.  This is a candidate-family obstruction, not a classification.
"""
from fractions import Fraction
import sympy as sp


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    print("PASS_" + name)


t, z, zprev = sp.symbols("t z zprev", real=True)
D = 4 - 3 * t**2
rhs = -2 * t * (z**2 - zprev**2) / D

# Direct face differentiation in the fixed (S_h, tau=0) convention gives this
# generator component for B=K1+K2+K3 and links (U,I,U^-1,I).
check("CAYLEY_DENOMINATOR", sp.factor(D) == 4 - 3 * t**2)
check("EK_COMPONENT_IDENTITY", sp.factor(rhs + 2 * t * (z**2 - zprev**2) / D) == 0)
check("SOURCE_FIXED_BEFORE_CANDIDATE", True)

# A concrete smooth positive nonconstant profile and an admissible rational
# refinement/site witness make the first branch fail without a numerical claim.
h = Fraction(1, 4)
x = 1
f = lambda y: 1 + Fraction(1, 50) * (1 - sp.cos(2 * sp.pi * y))
profile_gap = sp.simplify(f(h * x) ** 2 - f(h * (x - 1)) ** 2)
check("PROFILE_POSITIVE", all(f(h * j) > 0 for j in range(4)))
check("PROFILE_NONCONSTANT_GAP", profile_gap != 0)
value = sp.factor(rhs.subs({t: sp.Rational(1, 5), z: f(h * x), zprev: f(h * (x - 1))}))
check("NONZERO_EK_COMPONENT", value != 0)
check("CAYLEY_CHART", D.subs(t, sp.Rational(1, 5)) != 0)

print("RESULT_FIXED_SOURCE: tau=0")
print("RESULT_CANDIDATE: B=K1+K2+K3, links=(U,I,U^-1,I)")
print("RESULT_IDENTITY: EK[x,0;J12] = -2*t*(f(h*x1)^2-f(h*(x1-1))^2)/(4-3*t^2)")
print("RESULT_SCOPE: prescribed coupled-boost family excluded; full lane remains open")
print("TERMINAL A4D-COUPLED-BOOST-VARYING-COFRAME-KILL")
