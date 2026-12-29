"""Cone measure, jet of the resting curvature, and passage (1796)-(1829)."""

from fractions import Fraction as Q
from functools import lru_cache
from math import asinh, hypot, log, sqrt

import numpy as np
import sympy as s


def cone_measure():
    D, a, b = s.symbols("D a b", positive=True)
    # On the cone put a=ell+r.  At fixed a>=D, r=a-ell.
    assert s.integrate(a-b, (b, (a-D)/2, (a+D)/2)).expand() == a*D/2
    # Independent integral: angular measure first, then affine parameter.
    # D=1, emission phase t=1 touches the radial ray for all 0<=ell<=1.
    # Restrict ell+radius to [1,2]. Divide both integrals by pi.
    for L in (8, 64, 512, 4096):
        val = asinh(L)/L+(hypot(1,L)-1)/(L*L)
        x, w = np.polynomial.legendre.leggauss(16)
        cuts = {0., .5, 1., 1.5}
        for k in range(L.bit_length()):
            step = 2.**k/(2*L)
            cuts.update((step,1+step))

        def area(z, upper):
            # int r/sqrt(1+L^2(1-z-r)^2) dr
            u = L*(z+upper-1)
            return ((1-z)*np.arcsinh(u) + np.hypot(1,u)/L)/L

        result = 0.
        for lo, hi in zip(sorted(cuts), sorted(cuts)[1:]):
            ell = lo+(hi-lo)*(1+x)/2
            result += (hi-lo)*np.dot(w, area(ell,np.minimum(1+ell,2-ell))
                                     - area(ell, np.abs(1-ell)))
        assert abs(result-val) < 3.e-13
        assert 1 < L*val/log(L) < 2
        print(f"L={L:4d} tangent integral/pi={val:.9f} normalized={L*val/log(L):.6f}")
    print("two cone integrations differ by less than 3e-13")


def cotton():
    # An arbitrary conformal metric. Commute the spatial derivatives by
    # computing the Ricci tensor and its derivative directly from the connection.
    x = s.symbols("x:3")
    u = s.Function("u")(*x)
    d = [u.diff(v) for v in x]
    I = s.eye(3)
    ids = range(3)

    def gamma(k,i,j):
        return I[k,i]*d[j]+I[k,j]*d[i]-I[i,j]*d[k]

    @lru_cache(None)
    def ric(i,j):
        ans = 0
        for k in ids:
            ans += gamma(k,i,j).diff(x[k])-gamma(k,i,k).diff(x[j])
            ans += sum(gamma(k,k,l)*gamma(l,i,j)-gamma(k,j,l)*gamma(l,i,k)
                       for l in ids)
        return ans.expand()

    tr = sum(ric(k,k) for k in ids)

    def p(i,j):
        return ric(i,j)-I[i,j]*tr/4

    def skew(t,i,j,k):
        return (t(j,k).diff(x[i])-t(i,k).diff(x[j])
                -sum(gamma(l,i,k)*t(j,l)-gamma(l,j,k)*t(i,l) for l in ids)).expand()

    wrong = 0
    for i in ids:
        for j in ids:
            assert (p(i,j)+d[i].diff(x[j])-d[i]*d[j]
                    + I[i,j]*sum(a*a for a in d)/2).expand() == 0
            for k in ids:
                assert skew(p,i,j,k)==0
                wrong += int(skew(ric,i,j,k)!=0)
    assert wrong==12
    print("initial Cotton tensor: 27 identities, 12 failures without trace term")


def units():
    # L=h^-2. Track powers of L; no arbitrarily small exponent written here.
    for j in range(1,65):
        sup_h = j-2
        l2_h = Q(-3,2) if j==1 else j-Q(5,2)
        assert sup_h-(j+2) == -4
        assert l2_h-(j+2)+Q(3,2) == -3
    print("mass units: sup L^-4 and spatial L2 L^-3, orders 1 through 64")


def light_paths():
    for k in (1/16, 1/32, 1/128, 1/1024):
        d = sqrt(1-k*k)
        s0 = d+sqrt(8)*k
        gap = 1+3*k-s0
        tau = s0+gap/8
        roof = (1-gap/40)*(1+3*k)
        assert 1<tau<roof and abs(hypot(s0*d-1, s0*k)-3*k)<1.e-13
        assert abs(hypot(d*d-1, d*k)-k)<1.e-13
        print(f"k={k:.9f} closest={k:.9f} exit={tau:.9f} roof={roof:.9f}")


if __name__ == "__main__":
    cone_measure()
    cotton()
    units()
    light_paths()
