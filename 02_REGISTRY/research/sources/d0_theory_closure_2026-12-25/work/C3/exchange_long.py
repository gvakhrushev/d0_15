"""Algebra and scale checks for (545)-(572); no evolution of Einstein data."""

from fractions import Fraction as Q
from math import log
import sympy as s


def tilt():
    x, T, c = s.symbols("x T c", positive=True)
    # Change Schwarzschild time to the outgoing asymptotic time in (3.26).
    F = 1-2/x
    change = s.Matrix([[1, (2*s.log(x-2)).diff(x)], [0, 1]])
    g = (change.T*s.diag(-F, 1/F)*change).applyfunc(s.cancel)
    assert (g-s.Matrix([[-F, -2/x], [-2/x, 1+2/x]])).applyfunc(s.cancel) == s.zeros(2)
    assert s.cancel(g.det()+1) == 0
    # Positive travel-time root in a regular metric with isotropic angular part.
    U = T-x/c
    inv = s.diag(-1, c**2)
    dU = s.Matrix([U.diff(T), U.diff(x)])
    assert s.cancel(dU.dot(inv*dU)) == 0
    assert s.cancel(s.Matrix([1, -1]).dot(inv*s.Matrix([1, -1]))) == c**2-1
    print("logarithmic tilt: radial block (3.26) exact, determinant -1")
    print("regular cone test: eikonal 0; flat retarded time leaves c^2-1")


def source_integrals():
    r, m, L, q, H = s.symbols("r m L q H", positive=True)
    # Compute radial L2 norms of the two source orders. Discard the factor 4 pi.
    pows = []
    for j in range(3):
        soft = s.integrate(m**2*r**(-2*j), (r, q, H))
        hard = s.integrate((m*L**2)**2*r**(-4-2*j), (r, q, s.oo))
        assert s.cancel(soft-m**2*(H**(1-2*j)-q**(1-2*j))/(1-2*j)) == 0
        assert s.cancel(hard-(m*L**2)**2*q**(-3-2*j)/(3+2*j)) == 0
        time_tail = s.integrate(s.sqrt(hard), (q, m, s.oo))
        # L here is the physical inner radius ell. Extract its exponent at beta=1/8.
        expr = s.simplify(time_tail.subs(L, m**s.Rational(7, 8)))
        pows.append(expr.as_powers_dict()[m])
    assert pows == [Q(9, 4), Q(5, 4), Q(1, 4)]
    print("hard source time integrals, beta=1/8, powers of m:", *pows)


def exponents():
    # Verify the nonempty range and the constants at the endpoint analytically.
    beta, m, x, eps = s.symbols("beta m x eps", positive=True)
    norm = s.integrate((m**2*x**(5+eps))**2/x, (x, 1, m**(-beta)))
    assert s.simplify(norm-m**4*(m**(-beta*(10+2*eps))-1)/(10+2*eps)) == 0
    assert s.solve(s.Eq(1+3*beta/2, 2-5*beta), beta) == [Q(2, 13)]
    for b, p in ((Q(1, 8), Q(5, 4)), (Q(1, 16), Q(3, 2))):
        gain = p-1-3*b/2
        assert 0 < gain < Q(1, 2) and p < 2-(5+Q(1, 8))*b
        X = [p-1-j+3*(1-b)/2 for j in range(3)]
        assert X == [Q(3, 2)+gain, Q(1, 2)+gain, Q(-1, 2)+gain]
        assert (X[0]+X[1])/2 == gain+1 and (X[1]+X[2])/2 == gain
        print(f"beta={b}, p={p}, e={gain}, normalized time m^(-{b}), sum error m^{2*gain}")
    # Combining before interpolation would lose uniformity in the small masses.
    hpow = Q(1)
    for k in (3, 300):  # m=h^k
        low1, high1 = k+3*hpow/2, k
        low2, high2 = k*(Q(3, 2)+Q(1, 16)), k*(Q(1, 2)+Q(1, 16))
        separate = min((low1+high1)/2, (low2+high2)/2)-k
        mixed = (min(low1, low2)+min(high1, high2))/2-k
        assert separate > 0
        if k == 300:
            assert mixed < 0
        print(f"bound for |E|/m at m=h^{k}, h exponents: separate {separate}, mixed {mixed}")


def travel():
    # A scale comparison, with constants suppressed, not a numerical existence test.
    print("beta=1/8, m=h^k; k, h, ell/h, m*(1+log(h/m))/ell, h^3/ell")
    for k in [3, 7]:
        for j in [12, 24, 36]:
            h = 2.**-j
            m = h**k
            ell = m**(7/8)
            print(f"{k} 2^-{j} {ell/h:.5e} {m*(1+log(h/m))/ell:.5e} {h**3/ell:.5e}")


if __name__ == "__main__":
    tilt()
    source_integrals()
    exponents()
    travel()
