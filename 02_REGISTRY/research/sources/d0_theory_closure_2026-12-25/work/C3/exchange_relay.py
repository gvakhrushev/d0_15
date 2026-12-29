"""C3. Finite checks for (2239)-(2297), including a B19 preparation.

No evolution of Einstein's equations is simulated here.
"""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import factorial, fsum, sqrt

import sympy as s


def radial_current():
    # Harmonic degree l, real Fourier mode of frequency w.
    r, m, w, l, y, p, g = s.symbols("r m w l y p g")
    f = 1-2*m/r
    a = f/r**2
    lam = l*(l+1)
    y2 = (a*lam-w**2)*y-g
    current = p*p+(w*w-a*lam)*y*y
    derivative = current.diff(p)*y2+current.diff(y)*p+current.diff(r)*f
    err = s.expand(derivative+f*a.diff(r)*lam*y*y+2*p*g)
    assert err == 0 and s.expand(derivative+f*a.diff(r)*lam*y*y-2*p*g) != 0
    assert s.simplify(-a.diff(r)-2*(r-3*m)/r**4) == 0
    # Addition formula in the tail, with the common factor 1/(4 pi) removed.
    assert s.factor((2*l+1)/lam**2 - (1/l**2-1/(l+1)**2)) == 0
    for k in (1, 2, 8, 16, 1024):
        assert sum(F(2*i+1, i**2*(i+1)**2) for i in range(k+1, 2*k+1)) == (
            F(1, (k+1)**2)-F(1, (2*k+1)**2))
    print("radial current error", err, "reversed source fails, angular tail telescopes")


def filters_and_sizes():
    p, mu, d = s.symbols("p mu d", positive=True)
    J = 1/(1+mu*p)
    assert s.factor(mu*p*J-1+J) == 0
    for k in range(3, 14):
        assert s.factor(sum(s.binomial(k, j)*(mu*p)**j*J**k for j in range(k+1))-1) == 0
    assert s.simplify(mu**2*(d/mu)**s.Rational(3, 2)-s.sqrt(mu)*d**s.Rational(3, 2)) == 0
    assert s.simplify(mu*s.sqrt(d/mu)-s.sqrt(mu*d)) == 0
    # (2296) with both terms, and the large price if the local weight
    # sqrt(mu D) is discarded prematurely.
    for k in (0, 1, 7, 32, 128):
        m = F(1, 2**k)
        weight = sum((m*2**j)**2*(1+1/m**2*F(1, 2**(3*j))) for j in range(k+1))
        assert weight == sum(F(1, 2**j)+(m*2**j)**2 for j in range(k+1)) < F(10, 3)
        assert (m**3*(1/m**2)**2) == 2**k
    print("causal filter and both changes of units exact, local dyadic sum < 10/3 through mu=2^-128")


def paths():
    # Four collinear centres in 3D. Distances exact, c=c0=Lambda=1.
    x = (0, 1, 3, 4)
    idx = range(len(x))
    d = [[abs(u-v) for v in x] for u in x]
    total = 0
    for i in idx:
        for t in range(13):
            assert sum(F(1, a) for a in d[i] if 0 < a <= t) <= t*t

    @lru_cache(None)
    def dyn(m, t, i, j):
        if m == 0:
            return int(i == j and t >= 0)
        return sum(F(1, d[i][k])*dyn(m-1, t-d[i][k], k, j)
                   for k in idx if 0 < d[i][k] <= t)

    for m in range(7):
        exact = {}
        for way in product(idx, repeat=m+1):
            lengths = tuple(d[i][j] for i, j in zip(way, way[1:]))
            if 0 in lengths or sum(lengths) > 12:
                continue
            q = F(1)
            for a in lengths:
                q /= a
            for t in range(sum(lengths), 13):
                key = t, way[0], way[-1]
                exact[key] = exact.get(key, 0)+q
            total += 1
        for t, i in product(range(13), idx):
            for j in idx:
                assert dyn(m, t, i, j) == dyn(m, t, j, i) == exact.get((t, i, j), 0)
                if t < m:
                    assert dyn(m, t, i, j) == 0
            assert sum(dyn(m, t, i, j) for j in idx) <= F(2**m*t**(2*m), factorial(2*m))
    assert dyn(6, 6, 0, 0) == 1
    print("admissible paths", total, "reverse symmetry and row bound, six-hop return", dyn(6, 6, 0, 0))
    # q=3/2 squared ratios and q>2 countertest (2269) with t0=1, Q=1.
    for n in range(2, 100):
        ratio2 = F((n+1)**3, ((2*n+1)*(2*n+2))**2)
        assert ratio2 <= F(1, 4*(n+1))
    b = 512
    k = b//2
    power = F(factorial(k)**3, (b*b)**k)
    assert power > 10**100
    assert F(factorial(k)**2, (b*b)**k) < 1
    print("two centres, Lambda=512^2, m=256, q=3 term > 10^100, q=2 term < 1")


def flat_equation():
    r, t = s.symbols("r t", positive=True)
    b = t**4+2*t**2-t
    u = b.subs(t, t-r)/r
    wave = lambda v: v.diff(t, 2)-v.diff(r, 2)-2*v.diff(r)/r
    assert s.simplify(wave(u)) == 0
    assert s.simplify(u.diff(r)+b.diff(t).subs(t, t-r)/r+b.subs(t, t-r)/r**2) == 0
    cut = r**2*(1-r)**3
    comm = -2*cut.diff(r)*u.diff(r)-(cut.diff(r, 2)+2*cut.diff(r)/r)*u
    assert s.simplify(wave(cut*u)-cut*wave(u)-comm) == 0
    assert comm.subs({r: F(1, 2), t: 3}) != 0
    cost = s.integrate((cut.diff(r, 2)+2*cut.diff(r)/r)**2*r*r, (r, 0, 1))
    assert cost > 0
    # Local algebra of (2286): I is the local interpolation, B fixed
    # volume, D_j the sum of the other commutators, Z the inner cutoff.
    L, P, I, B, J, Z, X = s.symbols("L P I B J Z X")
    # Locations relative to the fixed centre. B=outer cutoff, Z=zeta.
    for i, c, z, j in ((I, 0, 0, 0), (0, 0, Z, 0), (0, B, 1, 0), (0, 1, 1, J)):
        Pu = P+i*(L-P)
        # J is supported away from this centre; there, P stands for C_i box u.
        lhs = Pu+j-z*(c*P+j)-X
        rhs = (1-c)*Pu-X
        assert s.expand(lhs-rhs) == 0
    print("Kirchhoff radial wave and cut identity exact, nonzero radial cutoff cost", cost)


def preparation():
    # B19, h=1/n. Source objects are off centre, including an edge atom.
    # Hessian evaluated from the differentiated kernel. Then test the
    # cancellation of the linear term by an independent finite difference.
    for n in (4, 8, 12):
        h = 1/n
        ell = h**3
        pts = [(k, ell*(1-sum(a*a for a in k)/n**2)**8)
               for k in product(range(1-n, n), repeat=3)
               if sum(a*a for a in k) < n*n]
        edge = max(pts, key=lambda p: sum(a*a for a in p[0]))[0]
        maxima = []
        for i in ((n//2, 1, 0), edge):
            shifted = [(tuple((i[a]-j[a])*h for a in range(3)), weight/2)
                       for j, weight in pts if j != i]
            terms = [(x, w, sqrt(sum(a*a for a in x))) for x, w in shifted]
            A = 1+fsum(w/r for x, w, r in terms)
            grad = [-fsum(w*x[a]/r**3 for x, w, r in terms) for a in range(3)]
            H = [[fsum(w*(3*x[a]*x[b]-(a == b)*r*r)/r**5 for x, w, r in terms)
                  for b in range(3)] for a in range(3)]
            assert abs(sum(H[a][a] for a in range(3))) < 1e-12
            b = [-v/A**3 for v in grad]
            assert abs(b[0]) > 1e-4

            def v(z, sign):
                D = 1-2*sign*b[0]*z+sum(q*q for q in b)*z*z
                shift = [((a == 0)*z-sign*b[a]*z*z)/(D*A*A) for a in range(3)]
                U = 1+fsum(w/sqrt(sum((x[a]+shift[a])**2 for a in range(3)))
                           for x, w, r in terms)
                return U/(A*sqrt(D))-1

            def slope(delta, sign):
                return (v(delta, sign)-v(-delta, sign))/(2*delta)

            delta = ell/2
            for sign in (-1, 1):
                linear = (4*slope(delta/2, sign)-slope(delta, sign))/3
                assert abs(linear-(sign-1)*b[0]) < 3e-7
            maxima.append(abs(v(delta, 1))/delta**2)
        assert max(maxima) < 20
        print("B19 n", n, "atoms", len(pts), "|V(z)|/z^2 interior, edge",
              *(format(v, ".6f") for v in maxima), "reversed dipole detected")


def powers():
    # Exponents in h for the number of nodes, duration, ell and R.
    number, duration, ell = -3, -3, 3
    early = 2*ell+F(number, 2)
    assert early == F(9, 2)
    for price in (F(ell, 2), early):
        curv = 1-ell+2*price
        value = F(ell, 2)+price
        assert value >= ell and curv >= 1
        print("price h^"+str(price), "value h^"+str(value), "weighted curvature h^"+str(curv))
    direct = 2+F(number+duration, 2)
    lifted = direct+2*ell
    assert (direct, lifted) == (-1, 5)
    print("slow term direct/lifted exponents", direct, lifted)


if __name__ == "__main__":
    radial_current()
    filters_and_sizes()
    paths()
    flat_equation()
    preparation()
    powers()
