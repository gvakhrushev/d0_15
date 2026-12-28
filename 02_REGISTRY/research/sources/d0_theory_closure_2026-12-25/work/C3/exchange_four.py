"""Exact finite tests of the four-observation argument. No evolution solver."""

from fractions import Fraction as Q

import sympy as sp


def shifts():
    # x is the backward shift at the finer step. Reproduce arbitrary data.
    x = sp.Symbol("x")
    d = 1-x
    for j in range(9):
        k = 2**j
        D = 1-x**k
        total = sum(x**a for a in range(k))
        assert sp.expand(d**2*D**2-total*d**3*D) == 0
        assert sp.expand((2*d-(1-x**2))*D**2-total*d**3*D) == 0
        if k > 1:
            assert sp.expand(d**2*D**2-(total-x**(k-1))*d**3*D) != 0
    assert sp.expand((1-x**2)**2-4*d**2+(3+x)*d**3) == 0
    assert sp.expand((1-x**2)**2-4*d**2+(3-x)*d**3) != 0
    print("4128/4132: exact shift identities at 9 ratios, wrong last shift and sign rejected")


def crossings():
    # f is C^2, with a polynomial of degree 2 to the left of zero.
    v, r = sp.symbols("v r")
    poly = 3*v**2-v+6
    add = 2*v**3-v**4+v**5
    for j in range(4):
        # jr <= v < (j+1)r, also includes v>=3r in the last case.
        values = [(poly+(add if i <= j else 0)).subs(v, v-i*r) for i in range(4)]
        diff = sum((-1)**i*sp.binomial(3, i)*a for i, a in enumerate(values))
        # Convolution of three box indicators against the third derivative.
        z = sp.Symbol("z")
        third = add.diff(v, 3).subs(v, z)
        expected = sum((-1)**i*sp.binomial(3, i)*
                       sp.integrate((v-i*r-z)**2*third/2, (z, 0, v-i*r))
                       for i in range(j+1))
        assert sp.expand(diff-expected) == 0
        assert sp.expand(diff-expected+values[3]) != 0
    print("4137: triple integral for C2 splice at zero, all 4 crossing patterns")


def exponents():
    lam, alpha, m, k = Q(27, 50), Q(13, 25), Q(303, 100), Q(3, 10)
    beta = 1-3/m
    assert 3 < m < 2+2*alpha and Q(1, 2) < alpha < lam
    assert beta == Q(1, 101) and beta/(3+2*beta) == Q(1, 305)
    assert alpha-Q(1, 4) < k < Q(1, 2)
    sigma = Q(3, 5)*(2+lam)
    assert sigma == Q(381, 250) < 2 and sigma-1-alpha == Q(1, 250)
    assert Q(3, 5)*(2+alpha) < 1+alpha  # this interpolation would fail
    assert Q(2, 3)*Q(7, 10)+Q(1, 3) == Q(4, 5)
    assert Q(2, 3)*Q(1, 5)+Q(1, 6) == Q(3, 10)
    assert Q(3, 2)*Q(1, 10)-2*k/5 == Q(3, 100)
    assert Q(3, 10)+Q(1, 5)-8*k/5 == Q(1, 50)
    assert k+Q(3, 2)*(1-lam)-Q(3, 4) == Q(6, 25)
    assert 1+k-lam == Q(19, 25)
    gap = lambda e: (1-2*e)*(1+k-lam)-Q(3, 4)
    assert gap(Q(1, 152)) == 0 and gap(Q(1, 153)) > 0 > gap(Q(1, 151))
    print("4131-4138: margins 1/250, 3/100, 1/50, 6/25; interior threshold 1/152")


if __name__ == "__main__":
    shifts()
    crossings()
    exponents()
