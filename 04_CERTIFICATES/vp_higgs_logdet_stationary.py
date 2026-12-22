#!/usr/bin/env python3
"""Book 04 §04.16.7. A free scalar profile can encode any potential."""
import sympy as sp

from vp_higgs_scalar_projector_constructive import check


def jacobi_logdet_identity(z, t):
    F = sp.Matrix([[sp.sin(t), t], [t**2, sp.cos(t)]])
    M = sp.eye(2) - z*F
    lhs = sp.diff(-sp.log(M.det()), t)
    rhs = (M.inv()*(z*F.diff(t))).trace()
    return sp.simplify(lhs-rhs) == 0


def main():
    t, z = sp.symbols("t z", real=True)
    check(jacobi_logdet_identity(z, t), "matrix first variation")
    profile = sp.Function("f")(t)
    S = -2*sp.log(1-z*profile)
    dS = S.diff(t)
    check(sp.simplify(dS-2*z*profile.diff(t)/(1-z*profile)) == 0, "scalar derivative")
    check(dS.subs(z, 0) == 0, "zero coupling")

    # For z=1/3 the denominator is at least 5/6 on the entire real line.
    f = t/(1+t**2)
    D = 1-f/3
    check(sp.simplify(D-sp.Rational(5, 6)-(t-1)**2/(6*(1+t**2))) == 0, "domain")
    deriv = (-2*sp.log(D)).diff(t)
    check(sp.solveset(deriv, t, domain=sp.S.Reals) == sp.FiniteSet(-1, 1), "stationary set")
    check(deriv.subs(t, 0) == sp.Rational(2, 3) and f.diff(t).subs(t, 0) == 1, "regular point")

    # The linear example has a nonzero first variation at the origin.
    series = (-2*sp.log(1-z*t)).series(t, 0, 7)
    check(series.coeff(t, 2) == z**2 and series.coeff(t, 6) == z**6/3, "linear example")
    a, b = sp.symbols("a b", real=True)
    local = (-2*sp.log(1-z*(a*t+b*t**2))).series(t, 0, 3)
    check(sp.expand(local.coeff(t, 2) - z**2*a**2 - 2*z*b) == 0, "curvature term")

    # Keep the coupling and the zero derivative at the origin fixed.
    # Both signs and arbitrary nonzero minimizing radii are reachable.
    v = sp.Symbol("v", positive=True)
    for V, sign in ((t**2, 1), ((t**2-v**2)**2, -1)):
        chosen = 3*(1-sp.exp(-V/2))
        resolvent = sp.simplify(1-chosen/3)
        check(resolvent.is_positive and sp.simplify(-2*sp.log(resolvent)-V) == 0, "inverse")
        check(V.diff(t).subs(t, 0) == 0, "fixed stationary point")
        check(sp.sign(V.diff(t, 2).subs(t, 0)) == sign, "opposite curvatures")
    check(sp.solveset((t**2-v**2)**2, t, domain=sp.S.Reals) == sp.FiniteSet(-v, v),
          "the scale was supplied by the profile")
    print("PASS_HIGGS_LOGDET_SCALAR_SECTOR_STATIONARY both signs possible at fixed coupling")


if __name__ == "__main__":
    main()
