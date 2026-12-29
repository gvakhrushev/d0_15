"""Checks for (1837), (1858)-(1871). No black hole evolution is run."""
from fractions import Fraction as Q
from math import sqrt
from itertools import product

import sympy as s


def exact(a):
    return s.factor(s.cancel(s.trigsimp(s.expand_trig(a))))


def barriers():
    r, R = s.symbols('r R', positive=True)
    f = 1 - 2/r
    for P, U in (
        (r**3, (6-6/r)/r**2),
        ((r**4+3*r**3-6*r)/(2*r+3),
         (16*(6+6/r)+36/r**2*(4+2/r))/(4+6/r)**2/r**2),
    ):
        W = P/r
        excess = exact(r**2/W*(-s.diff(f*s.diff(W, r), r)+U*W)-1)
        # Test after removal of the denominator. Positive on r>=2.
        x = s.Symbol('x')
        num, den = s.fraction(exact(excess.subs(r, x+2)))
        assert all(a >= 0 for a in s.Poly(num, x).all_coeffs())
        assert den.subs(x, 0) > 0
        assert all(a >= 0 for a in s.Poly(den, x).all_coeffs())
        print("r^2 T_2(P/r)/(P/r) - 1 =", excess)
    a = r/(r+R)
    lap = lambda w: s.diff(r**2*s.diff(w, r), r)/r**2
    assert exact(-lap(a/r)/2-R/(r*(r+R)**3)) == 0
    assert exact(a/r-s.diff(a, r)/2-(2*r+R)/(2*(R+r)**2)) == 0
    print("Morawetz potential =", exact(-lap(a/r)/2))


def static_mode():
    # Exterior of the supports of gauge modifications. Direct component
    # variation of Ricci, including the covariant gauge divergence.
    t, r, th, ph = coords = s.symbols('t r theta phi', real=True)
    f = 1-2/r
    g = s.diag(-f, 1/f, r*r, r*r*s.sin(th)**2)
    inv = g.inv()
    ind = range(4)
    pairs = list(product(ind, repeat=2))
    triples = list(product(ind, repeat=3))
    def d(a, i):
        return s.diff(a, coords[i])
    Gamma = {(k,i,j):exact(inv[k,k]*(d(g[j,k], i)+d(g[i,k], j)-d(g[i,j], k))/2)
             for k,i,j in triples}
    def symgrad(omega):
        def cov(i,j):
            return d(omega[j],i)-sum(Gamma[k,i,j]*omega[k] for k in ind)
        return s.Matrix(4,4,lambda i,j: exact((cov(i,j)+cov(j,i))/2))

    def L(h):
        dh = {(i,j,k):exact(d(h[j,k],i)-sum(Gamma[l,i,j]*h[l,k]+Gamma[l,i,k]*h[j,l]
                                           for l in ind)) for i,j,k in triples}
        DG = {(k,i,j):exact(inv[k,k]*(dh[i,j,k]+dh[j,i,k]-dh[k,i,j])/2)
              for k,i,j in triples}
        B = [exact(sum(inv[k,k]*(-dh[k,k,i]+dh[i,k,k]/2) for k in ind)) for i in ind]
        # Ricci in coordinates: partial Gamma - partial trace + Gamma Gamma.
        Dric = s.zeros(4)
        for i,j in pairs:
            terms = sum(d(DG[k,i,j],k)-d(DG[k,i,k],j) for k in ind)
            terms += sum(DG[k,k,l]*Gamma[l,i,j]+Gamma[k,k,l]*DG[l,i,j]-
                         DG[k,j,l]*Gamma[l,i,k]-Gamma[k,j,l]*DG[l,i,k]
                         for k,l in pairs)
            Dric[i,j] = exact(terms)
        return (2*(Dric+symgrad(B))).applyfunc(exact), B

    E = s.zeros(4)
    E[0,1] = E[1,0] = s.cos(th)/2
    E[0,2] = E[2,0] = -r*s.sin(th)/2
    H = symgrad([(r-2)*s.cos(th), 0, 0, 0])
    assert (H-f*E).applyfunc(exact) == s.zeros(4)
    LH, gauge = L(H)
    assert LH == s.zeros(4) and all(v == 0 for v in gauge)
    LE, _ = L(E)
    assert LE != s.zeros(4)
    print("L((1-2/r) dt sym dz) = 0, divergence = 0")
    print("L(dt sym dz)[t,r] =", LE[0,1], " [t,theta] =", LE[0,2])
    assert any(exact(LE[0,j].subs({r:7, th:s.pi/4})) != 0 for j in (1,2))


def powers():
    # R = L**x. Every summand of (1868) has affine exponent so its
    # maximum is at 0 or 1. A row is the list of possible exponents.
    for x in (0, 1):
        J = [-3+2*x, -3+x, -3]
        Hsup = [-2, max(Q(-11,4), -2-2*x)]
        Hle = [x-Q(3,2), Q(-3,2), max(Q(-5,2), -2*x-Q(3,2))]
        out = [x+max(J[0], Hsup[0])+Hle[2], x+J[2]+Hle[0],
               x+max(J[1], Hsup[1])+Hle[1], max(J[0], Hsup[0])+Hle[1],
               Hle[0]+J[1], -x+max(J[0], Hsup[0])+Hle[0]]
        assert max(out) <= Q(-5,2)
        print("LE* exponents at R=L^%d" % x, *(str(v) for v in out))


def pulse():
    # Use the exact spherical average on the shell where all angles
    # are in the plateau. Integrate the square over 1<r<3, omitting 4*pi.
    d = Q(1,256)
    for L in (4096, 65536, 1048576, 16777216):
        a, b = 3*d*L/2+3, 5*d*L/2-3
        assert a-3 >= 3*d*L/2 and b+3 <= 5*d*L/2 and b > a
        zeroth = (1-Q(1,27))*(b**3-a**3)/(9*L**6)
        first = Q(26,3)*(b-a)/L**6
        assert zeroth * L**3 >= d**3/8
        assert first * L**5 <= 9*d
        print("plateau L=%d scaled zero=%.9g scaled first=%.9g" %
              (L, sqrt(zeroth*L**3), sqrt(first*L**5)))


if __name__ == "__main__":
    barriers()
    static_mode()
    powers()
    pulse()
