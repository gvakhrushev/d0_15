"""C3. Independent finite checks for (2612)–(2640). No evolution of GR."""

from fractions import Fraction as Q
from itertools import product
from math import isqrt
import sympy as s


def mixed_matrix():
    # Differentiate actual distance, test the two transverse directions.
    x, y, z, u, v, a, d = s.symbols("x y z u v a d", positive=True)
    r = s.sqrt((x-a*u)**2+(y-a*v)**2+z**2)
    h = s.Matrix(2, 2, lambda i, j: s.diff(r, (x, y)[i], (u, v)[j]))
    assert s.simplify(h.det()-a**2*z**2/r**4) == 0
    assert h.subs({x: 0, y: 0, u: 0, v: 0, z: d}) == -a/d*s.eye(2)
    assert s.simplify(h.det().subs(z, 0)) == 0
    print("transverse determinant A^2*z^2/r^4. Rank lost at z=0")


def dyadic():
    # Majorants directly from (2615)–(2619). T*sqrt(Lambda)=M.
    count = 0
    for p in (3, 6, 9, 12, 15, 18):
        lam = 4**p
        for q in (0, 1, p//2, p, p+1):
            top = 2**q
            t = Q(top, 2**p)
            for a in sorted({1, 2, 2**(p//2), 2**p}):
                for w in [Q(0)]+[Q(2)**k for k in range(-p-2, 3*p+5)]:
                    u = min(1, 1/w) if w else 1
                    v = min(1, 1/(w*a)) if w else 1
                    b = Q(0)
                    for j in range(q+1):
                        m = 2**j
                        d = m*lam
                        amp = Q(a, d)*(w+Q(1, d)+(a == 1))
                        single = min(1, d/(w*a)) if w else 1
                        b += amp*single*m*(1+m*u)*(1+m*v)
                    if a == 1:
                        rem = max(0, b-32*t*t)
                        assert rem <= 4*(q+1)*w/lam
                        assert rem**3 <= 16**3*t*t*w
                    else:
                        assert b <= 16*(t*t+t*a/2**p+a*(q+1)*w/lam)
                    count += 1
    print("dyadic sums tested", count, "including zero and both sides of w*A=d")


def coherent():
    # Rational majorant of transverse phase for all left arrivals.
    # Right arrivals are omitted by using disjoint source and target sets
    # for w = eps*L. For w = eps*Lambda we check the harmonic sum itself.
    eps = Q(1, 256)
    for m in (16, 64, 256, 1024):
        lam = (16*m)**2
        length = lam*16*m
        w = eps*length
        i = 3*m//4
        lags = [(i-j)*lam for j in range(m//4)]
        assert max(w/(d-1) for d in lags) <= Q(1, 4)
        amp = sum(w/(d+1)*(1-(w/(d-1))**2/2) for d in lags)
        assert amp > m/200
        # 1/3 saturates, 1/4 fails by one power after taking fourth powers.
        assert m**3/w == Q(1, 16)
        assert m**4/w == Q(m, 16)
        harmonic = sum(Q(1, k) for k in range(1, i+1))
        assert harmonic >= Q(i.bit_length(), 2)
        # At frequency w, ignoring directions loses a factor M^2.
        assert w/(m**3) == 16
    print("line. M^3/w=1/16 and M^4/w=M/16. Dyadic harmonic lower bound verified")


def short():
    # Integer coordinates in units of Lambda. Test (2638) in 3 dimensions,
    # and the sum of the squared row bounds in (2639).
    m = 21
    dist = [i*i+j*j+k*k for i, j, k in product(range(-m, m+1), repeat=3)
            if 0 < i*i+j*j+k*k <= m*m]
    for width in (1, 2, 4, 9, 21):
        row = [Q(0)]*(1+m//width)
        for r2 in dist:
            r = isqrt(r2)
            for k in {r//width, r//width+1}:
                if k < len(row):
                    row[k] += Q(1, r)
        assert max(row) < 64*m*width
        assert sum(x*x for x in row) < 128**2*m**3*width
    print("retarded shells.", len(dist), "lattice sites. Five widths verified")


def powers():
    eps = Q(1, 300)
    eta = Q(1, 100)
    hlength, ell, lam = -2-2*eps, Q(3), -2
    f, ft = 4-eta, 5-eta
    a, at = [v+(hlength-3)/2 for v in (f, ft)]
    r1, r2 = -ell+hlength-3*lam, hlength-3*lam
    obs0 = r1+f
    obs1 = min(r1+ft, r2+f)-ell
    obs2 = min(at, f-Q(3, 2))-ell/2
    assert obs0 >= 5-2*eta and obs1 >= 3-2*eta and obs2 >= 1-2*eta
    assert a+(hlength+ell)/2 >= 2-2*eta
    assert at+(hlength+ell)/2 >= 3-2*eta
    # Threshold (2633), without the little-o margin for b0.
    a0, a1, a2 = Q(1, 2), Q(3, 2), Q(3, 2)
    assert min((a1+a2-ell)/2, -2*lam+(a0+a1)/2-ell) == 0
    assert (a0+a1-ell)/2 == -Q(1, 2)
    assert a1-2 == -Q(1, 2)
    print("physical powers in (2640) at eps=1/300", obs0, obs1, obs2)


if __name__ == "__main__":
    mixed_matrix()
    dyadic()
    coherent()
    short()
    powers()
