"""Scale, multiplicity and sign checks for a single-slice continuation test."""

from fractions import Fraction as F

import numpy as np
import sympy as sp


def exponents():
    # (1067) and (1068). The second moment of the spatial gradient is time
    # integrable. Interpolate it with t^(-5/4) before integrating in time.
    def holder(p):
        return (1-F(2, p))*F(5, 4)/(1-F(1, p))

    assert F(3, 4) < 1 and holder(4) == F(5, 6) and holder(6) == 1
    assert F(1)-F(3, 4) == F(1, 4) and F(2)-F(3, 2) == F(1, 2)
    # (1079), (1080) and a negative control with exponent 3.
    assert F(4, 9)-F(1, 4) == F(7, 36)
    assert F(1, 3)-F(1, 6) == F(1, 6)
    assert F(1, 3)-F(1, 3) == 0
    print("1068: time exponent 5/6 for L4, 1 for L6 (endpoint fails this argument)")
    print("1079,1080: lower coefficient 7/36, retained 1/6 for power 6, 0 for 3")


def cylinder():
    # A local maximal vacuum comparison only. The compact quotient is not B19.
    m = sp.symbols("m", positive=True)
    r = 3*m/2
    k = -sp.sqrt(2*m/r-1)/r
    K = sp.diag(-2*k, k, k)
    ric = sp.diag(0, 1/r**2, 1/r**2)
    assert K.trace() == 0 and sp.cancel(ric.trace()-(K*K).trace()) == 0
    e = K*K-ric
    square = sp.cancel(8*sum(x*x for x in e))
    assert e.trace() == 0 and sp.cancel(square-48*m**2/r**6) == 0
    print("1065: round cylinder r=3m/2, tr K=0, R=|K|^2, W^2=48 m^2/r^6 exact")
    # m=1; on S^2_R x (R / ell Z), integrate spherical disks in the circle coordinate.
    R = 1.5
    d = .5
    def volume(limit, n):
        x, w = np.polynomial.legendre.leggauss(n)
        z = limit*x
        cap = 4*np.pi*R**2*np.sin(np.sqrt(d*d-z*z)/(2*R))**2
        return limit*np.sum(w*cap)

    cover = volume(d, 100)
    curve = float(square.subs(m, 1))
    for ell in (.25, .03125, 1/512, 1/16384):
        base = volume(ell/2, 100)
        assert abs(volume(ell/2, 30)/base-1) < 3.e-14
        # The actual multiplicity is not constant. Check by summing the caps
        # from each lifted sheet over the circle's fundamental interval.
        z, w = np.polynomial.legendre.leggauss(24)
        lift = np.arange(-int(d/ell), int(d/ell)+1)
        lower = np.maximum((lift-.5)*ell, -d)
        upper = np.minimum((lift+.5)*ell, d)
        half = .5*(upper-lower)
        height = half[:, None]*z+.5*(lower+upper)[:, None]
        cap = 4*np.pi*R**2*np.sin(np.sqrt(d*d-height**2)/(2*R))**2
        counted = np.einsum("ij,i,j->", cap, half, w)
        assert abs(counted/cover-1) < 5.e-12
        normalized = curve*base*d**4/base
        assert abs(normalized-64/243) < 1.e-13
        print(f"ell={ell:.8f} base W2 integral={curve*base:.7g} "
              f"mean multiplicity={counted/base:.6f} lifted={curve*counted:.7f} Q={normalized:.7f}")


def initial_form():
    # (1084) in Euclidean coordinates, independently of the number of ends.
    x = sp.symbols("x0:3")
    f, v = (sp.Function(name)(*x) for name in ("f", "v"))
    diff = sum(sp.diff(f*v, z)**2-f**2*sp.diff(v, z)**2
               -sp.diff(f*v**2*sp.diff(f, z), z)+f*v**2*sp.diff(f, z, 2) for z in x)
    assert sp.expand(diff) == 0
    print("1084: conformal Dirichlet integrand identity exact, including divergence and Delta f")
    # Test the scale of the shrinking bad-time window, not the vacuum dynamics.
    for n in (8, 16, 32, 64):
        r = F(1, n)
        good = r**4/r
        window = F(1, 5)*r/r
        spike = r**2/r
        assert good == F(1, n**3) and window == F(1, 5) and spike == F(1, n)
    print("1061: constant field, width r/5, width r^2 give r^3, 1/5, r respectively")
    print("The quotient and artificial time windows do not determine the B19 lifetime.")


if __name__ == "__main__":
    exponents()
    cylinder()
    initial_form()
