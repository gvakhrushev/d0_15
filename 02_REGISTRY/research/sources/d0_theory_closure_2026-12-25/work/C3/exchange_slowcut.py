"""Exact checks of (3694), (3700)-(3704), including a nonradial control."""

from fractions import Fraction as Q

import sympy as s


def newton():
    # Angular average of 1/|r e1 - a n| via the actual endpoints.
    a, d = s.symbols("a d", positive=True)
    r = a+d
    t = s.symbols("t", real=True)
    v = r*r+a*a-2*a*r*t
    primitive = -s.sqrt(v)/(2*a*r)
    assert s.simplify(primitive.diff(t)-1/(2*s.sqrt(v))) == 0
    mean = s.simplify(((r+a)-d)/(2*a*r))
    assert s.simplify(mean-1/r) == 0
    assert s.simplify(mean.diff(d, 2)-2/r**3) == 0
    assert s.simplify(mean.diff(d)/r+1/r**3) == 0
    pair = (1/(r-a)+1/(r+a))/2
    assert s.simplify(pair.diff(d, 2)-2/r**3) != 0
    print("3700: radial Hessian eigenvalues 2,-1,-1 in units r^-3, two opposite points do not work")


def receiver():
    # Check the elliptic multiplier and conversion of the two terms.
    x = s.symbols("x:3")
    k = s.Matrix(x)
    M = k*k.T/k.dot(k)
    assert s.simplify((M*M.T).trace()) == 1
    assert s.simplify((M*M-M).applyfunc(s.factor)) == s.zeros(3)
    # ell=h^3, Lambda=h^-2, L=T/ell, T fixed.
    assert 3-Q(3, 2) == Q(3, 2)  # Lambda^-3/2 * sqrt L
    assert Q(3, 2)+2-Q(3, 2)-3 == -1  # denominator derivative, physical units
    assert 1-Q(3, 2) == -Q(1, 2)
    print("3694/3701: Hessian multiplier norm 1, smoothed source cost h^(3/2), denominator cost h^-1")


def causal_start():
    t, x = s.symbols("t x")
    # Exact one-space-mode inhomogeneous wave, with both Cauchy values nonzero.
    f = s.exp(t)+t+3
    full = f*s.cos(x)
    source = (f.diff(t, 2)+f)*s.cos(x)
    v0 = f.subs(t, 0)*s.cos(t)*s.cos(x)
    v1 = f.diff(t).subs(t, 0)*s.sin(t)*s.cos(x)
    w = full-v0-v1

    def wave(g):
        return g.diff(t, 2)-g.diff(x, 2)

    assert s.simplify(wave(w)-source) == 0
    assert s.simplify(w.subs(t, 0)) == s.simplify(w.diff(t).subs(t, 0)) == 0
    assert (full-w-v1).subs(t, 0) != 0 and (full-w-v0).diff(t).subs(t, 0) != 0
    beta = t**4+2*t**3
    p = lambda z: wave(z)+x*z.diff(t, x)+z.diff(t)+3*z
    comm = beta.diff(t, 2)*w+beta.diff(t)*(2*w.diff(t)+x*w.diff(x)+w)
    assert s.expand(p(beta*w)-beta*p(w)-comm) == 0
    assert Q(4)+Q(1, 8) < Q(9, 2) < 5 < 6
    print("3702/3703: both Cauchy values needed, mixed commutator exact, 4+1/8 < 9/2 < 5 < 6")


def slow():
    # A smooth slow signal can make the old order-zero price divergent
    # relative to sqrt(ell), while its derivative prices pass (3694).
    # Height ell^(5/4) on each of ell^-1 centers, over length L=ell^-1.
    exponents = [Q(5, 4)+j-1 for j in range(3)]
    assert exponents[0] < Q(1, 2) < exponents[1]
    assert 3*exponents[1] > 1 and 3*sum(exponents[1:]) > 3
    print("3691: slow test Q0,Q1,Q2 exponents in ell = 1/4,5/4,9/4")


if __name__ == "__main__":
    newton()
    receiver()
    causal_start()
    slow()
