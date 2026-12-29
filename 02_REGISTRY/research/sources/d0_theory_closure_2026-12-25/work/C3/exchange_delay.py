"""Independent symbolic and scale checks for (462)-(482)."""

from fractions import Fraction
from math import log
import sympy as s


def operators():
    m, r, theta, phi, t = s.symbols("m r theta phi t", positive=True)
    x = s.Symbol("x")
    coordinates = (t, r, theta, phi)
    y = (r*s.sin(theta)*s.cos(phi), r*s.sin(theta)*s.sin(phi), r*s.cos(theta))
    u = s.Function("u")(t, x, theta, phi)
    L = r+2*m*s.log((r-m)/m)
    R, F = r+m, (r-m)/(r+m)
    # Compute the operator by the inverse metric and volume, before changing r.
    vol = R**2*s.sin(theta)
    inv = (-1/F, F, 1/R**2, 1/(R*s.sin(theta))**2)
    wave = lambda v: s.simplify(sum((vol*a*v.diff(z)).diff(z)
                                    for a, z in zip(inv, coordinates))/vol)
    assert all(wave(v) == 0 for v in y)
    assert s.cancel(F*L.diff(r)-1) == 0
    angular = u.diff(theta, 2)+s.cot(theta)*u.diff(theta)+u.diff(phi, 2)/s.sin(theta)**2
    target = -u.diff(t, 2)+u.diff(x, 2)+2*F/R*u.diff(x)+F/R**2*angular
    # Leave the field as an arbitrary function, including every derivative.
    lhs = sum((vol*a*u.subs(x, L).diff(z)).diff(z)
              for a, z in zip(inv, coordinates))*F/vol
    error = s.cancel(s.expand(lhs-target.subs(x, L)).subs(s.cot(theta),
                                                           s.cos(theta)/s.sin(theta)))
    assert error == 0
    assert s.cancel(F*F-1) != 0
    assert s.cancel(1-F**2*L.diff(r)**2) == 0
    print("harmonic labels and full angular operator (476) exact")
    print("wrong radial phase r-s: second derivatives survive; delayed phase: coefficient zero")


def dyadic():
    # No finite check replaces summation in (471). This one catches a lost P_R.
    for j in range(65):
        p = lambda k: max(Fraction(k)-Fraction(5, 2), 0)
        assert p(j+1) == max(j-Fraction(3, 2), 0)
        assert p(j+2)-p(j+1) <= 1
    print("sums over radii, h=2^-k, q0=128*h^3, P_R=max(1,R/q0)")
    print(" k    sum(M/R)   sum(R^2 P_R)   sum(M P_R/R)")
    for k in (8, 16, 32, 64, 128):
        h = Fraction(1, 2**k)
        M = h**3
        q = 128*M
        R = q/2
        first = second = old = 0
        while R <= h:
            p = max(1, R/q)
            first += M/R
            second += R**2*p
            old += M*p/R
            R *= 2
        assert first < Fraction(4, 128) and second < Fraction(2, 128)
        assert old == Fraction(2*k-4, 128)
        print(f"{k:3d}    {float(first):.7f}   {float(second):.7f}      {float(old):.7f}")


def crossing():
    # At theta near zero direct inversion of R_theta is well-conditioned at x>0.
    # With the root near the horizon solve for log((x-theta)/theta) instead.
    gamma, D = 1.0, 8.0
    print("inner past radius for gamma=1, D=8: theta, gap x-theta")
    for m in (0, 1e-10, 1e-4, 0.1, 0.5, 1.0, 2.0):
        target = gamma/4-D*m
        if not m:
            gap = target
        else:
            lo, hi = 1.e-24, 5.
            for _ in range(150):
                mid = (lo+hi)/2
                if m+mid+2*m*log(mid/m) < target:
                    lo = mid
                else:
                    hi = mid
            gap = (hi+lo)/2
            assert abs(m+gap+2*m*log(gap/m)-target) < 1.e-12
        assert gap > 0
        print(f"{m:8g}  {gap:.9f}")


def variance():
    # Infimum over every constant subtracted on a ring with two subregions.
    h, a, A, v, w = s.symbols("h a A v w", positive=True)
    V = v*h**2*h**3
    W = w*h**3
    ans = V*(-A/h-a)**2+W*a**2
    mean = -A/h*V/(V+W)
    assert s.simplify(ans.diff(a).subs(a, mean)) == 0
    assert s.limit(ans.subs(a, mean)/h**3, h, 0, dir="+") == A**2*v
    # Per h^-3 rings, spatial integral, time h, weight h in (121).
    assert s.simplify(h*h**(-3)*V*h) == v*h**4
    assert s.simplify(h*h**(-3)*W*h) == w*h**2
    print("minimum over subtracted constants: per-ring cost / h^3 -> A^2*v")
    print("curvature test for bounded curvature: layer O(h^4), reference ring O(h^2)")


if __name__ == "__main__":
    operators()
    dyadic()
    crossing()
    variance()
