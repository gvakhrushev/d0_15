"""Independent exact scale and wave checks. No control of Einstein evolution by a finite test."""

from fractions import Fraction as F
from math import isqrt

import sympy as sp


def threshold():
    eps = sp.Symbol("eps", positive=True)
    p = sp.Symbol("p", positive=True)
    alpha = 1-2*eps
    pc = alpha/(F(1, 4)-2*eps)
    # Compute the critical power from the time integral of the p-th power,
    # independently of the change-of-variables upper bound.
    cost = sp.expand(F(3, 4)*p+alpha*(1-p))
    assert sp.simplify(sp.solve(cost, p)[0]-pc) == 0
    assert sp.simplify(alpha*(1-1/pc)-F(3, 4)) == 0
    assert sp.simplify(cost.subs(p, 4)-6*eps) == 0
    for k in [16, 50, 100, 1000]:
        at = {eps: sp.Rational(1, k)}
        critical = pc.subs(at)
        assert critical > 4
        assert cost.subs(at).subs(p, critical-F(1, 10)) > 0
        assert cost.subs(at).subs(p, critical+F(1, 10)) < 0
        assert cost.subs(at).subs(p, critical) == 0
    print("4377/4407: critical exponent from Holder and the p-cost, 4 gives 6*eps")


def shells():
    # Count exact contributions with constant pulse value at u=M/2, a=1.
    # The test point is five units from the origin. Choose
    # M/16 <= distance <= M/8 inside the plateau. All signs are equal.
    counts = []
    for m in (1, 2, 4, 8):
        L, B = 2**16, 256*m
        M = L*B//16
        count = 0
        for i in range(-2*m-1, 2*m+2):
            for j in range(-2*m-1, 2*m+2):
                for k in range(-2*m-1, 2*m+2):
                    d2 = (i*L-5)**2+(j*L)**2+(k*L)**2
                    if (M//16)**2 <= d2 <= (M//8)**2:
                        assert M//3 <= M//2-isqrt(d2)-1 <= 3*M//4
                        count += 1
        assert m**3 < count < 64*m**3
        counts.append(count)
    print("4392/4403: overlapping uncut pulses at one event:", *counts)


def radial():
    u, r, a, M = sp.symbols("u r a M", positive=True)
    P, X = sp.Function("P"), sp.Function("X")
    base = P((u-a*r)/M)/r
    wave = lambda f: -f.diff(u, 2)+(r*f).diff(r, 2)/(a*a*r)
    assert sp.simplify(wave(base)) == 0
    assert sp.simplify(wave(P((u-r/a)/M)/r)) != 0
    cut = X(r)
    extra = (2*cut.diff(r)*(r*base).diff(r)+cut.diff(r, 2)*r*base)/(a*a*r)
    assert sp.simplify(wave(cut*base)-extra) == 0
    assert sp.simplify(wave(cut*base)-cut.diff(r, 2)*base/a**2) != 0
    phase = sp.Symbol("z")
    var = lambda k: sp.diff(P(phase), phase, k).subs(phase, (u-a*r)/M)
    mixed = -var(1)/(M*r**2)-a*var(2)/(M**2*r)
    assert sp.simplify(base.diff(u, r)-mixed) == 0
    print("4392/4405: radial transport, support of the source and mixed derivative")


def energy():
    # Direct positive-rational checks of all terms with the excision q.
    # These test the price even if b/sqrt(s) grows.
    for j in range(3, 19):
        s = F(1, j**12)
        ell, rho = s**2, s/(16*j)
        for b in (s**2, s, F(1, j**6), F(1, j**5)):
            q = max(2*rho, ell/(8*(s+b)))
            A = s+b+rho*b*b/ell
            assert q <= s/8 and ell/q <= 8*A
            assert (q*q*b+ell*b+q*b*b)/ell <= 4*A
            assert q*b*b/ell <= 2*rho*b*b/ell+b/8
            # At the critical size, the inner estimate gains a power of j.
            if b*b == s:
                assert s*b*b/ell == 1
                assert q*b*b/ell == F(1, 8*j)
                assert A < F(1, j)
    print("4381-4386: 64 cost checks, inner-to-outer gain at b^2=s")


def orders():
    # Powers in h. Each of the following includes exactly one volume rescaling.
    eta, nu = F(1, 2), F(1, 100)
    assert min(eta+1, 2*eta+F(1, 2), 3*eta) == F(3, 2)
    assert 3*eta-F(3, 2)*eta+2-nu > F(3, 2)
    for k in (2, 3):
        assert (k-F(3, 2))*eta+F(15, 4)-nu-k*eta == 3-nu
    for k in (1, 2, 3, 4):
        assert (1+k)*eta+2+(1-k)*eta == 3
    assert F(3, 4)+1-F(3, 2) == F(1, 4)
    for j in [2, 11, 31]:
        s = F(1, j**20)
        ell, delta2 = s*s, j*j*s
        for k in range(1, j+1):
            q = F(k, j)
            r = q*s
            assert s*delta2/ell == j*j
            assert r*delta2/q**4/ell == j*j/q**3
            assert (r+ell/r)**2 < delta2/q**4
    print("4395/4408/4412: rescaling of 4 orders, far speed h^1/4, lower bound j^2/q^3")


if __name__ == "__main__":
    threshold()
    radial()
    shells()
    energy()
    orders()
