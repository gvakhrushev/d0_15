"""Exact checks of FIRST_CUBE_RU. Python 3, SymPy."""
from fractions import Fraction as Q
from itertools import combinations, product

import sympy as sp


def powers():
    a = Q(497, 1000)
    gamma = Q(565, 1000)
    lam = Q(506, 1000)
    b, g = Q(1, 7), Q(1, 50)
    p = [a*(1+b), 1-Q(3, 2)*b, 1-Q(5, 2)*b, 1-3*b]
    u = [a*(1+g), 1-Q(3, 2)*g, gamma-Q(5, 2)*g, 1-Q(5, 2)*g]
    gaps = min(p)-gamma, min(u)-lam, a+lam-1, 3*a-1, 2*a-lam
    assert min(gaps) > 0
    print("First gap, second gap, three products:", *gaps)
    # Omitting the multiplicity argument would not prove the second bound.
    assert gamma - Q(7, 2)*g <= lam


def sampling():
    # For each fine residue class count all shifts in the product box.
    # One coordinate contributes to the sum only once.
    for p in (2, 3):
        for ell in (2, 4, 8, 16):
            offsets = list(product(*(range(ell) if j < p else [0]
                                     for j in range(3))))
            residues = {tuple(a % ell for a in k) for k in offsets}
            assert len(residues) == len(offsets) == ell**p
            # Squared bound with the ratio of cell volumes.
            assert ell**3 * len(residues) == ell**(3+p)
            same_axis = [(x+y) % ell for x, y in product(range(ell), repeat=2)]
            assert len(set(same_axis)) < len(same_axis)
    print("Sampling: distinct axes, p=2 and 3. Repeated axis fails.")


def telescoping():
    x, y, z, u, v = sp.symbols("x y z U_i U_j")
    d = lambda a: (a-a**-1)/2
    m = lambda a: (1+a)/2
    chi = lambda a: (a+a**-1)/2
    b = lambda a: (a+1)/(a-1)
    c = lambda x, y: d(x)*v-d(y)*u
    trap = lambda x, y: (x-1)*m(y)*v-(y-1)*m(x)*u
    ff = d(x)*(1+chi(y))*v/2-d(y)*(1+chi(x))*u/2
    B = lambda x, y: b(y)*v-b(x)*u
    P = (x*x*y+x*y*y-x-y-4-x**-1-y**-1+x**-1*y**-2+x**-2*y**-1)/4
    term = (x*x*y*y+1)/((x*x-1)*(y*y-1))
    F = d(x*y)*(v-u)
    assert sp.cancel(c(x**2,y**2) - (2*chi(x)+2*chi(y)+2)*c(x,y)
                     + 4*m(1/x)*m(1/y)*trap(x,y)) == 0
    assert sp.cancel(2*ff-(1+chi(x)+chi(y))*c(x,y)+c(x**2,y**2)/2) == 0
    assert sp.cancel((1+chi(x))*c(x,y)/2-ff
                     -d(x)*(chi(x)-chi(y))*v/2) == 0
    assert sp.cancel(B(x,y)-B(x*x,y*y)-c(x,y)/(d(x)*d(y))) == 0
    assert sp.cancel(F-B(x,y)-P*c(x,y)/(d(x)*d(y))+term*c(x*x,y*y)) == 0
    # Products used to clear the denominators, valid at alias frequencies.
    for ell in (2, 4, 8, 16):
        steps = sum(x**k for k in range(0, ell, 2))
        alt = sum((-1)**(k+1)*z**k for k in range(ell))
        assert sp.expand(steps*(x*x-1)) == x**ell-1
        assert sp.cancel((x**ell-1)/d(x) - 2*x*steps) == 0
        assert sp.expand((1+z)*alt) == z**ell-1
    for depth in (2, 3, 4):
        n = 2**depth
        # Multiplication is by the physical root differences at all levels.
        # The coefficients below are linear in the two input columns.
        rhs = F-P*c(x,y)/(d(x)*d(y))+term*c(x*x,y*y)
        for j in range(depth):
            l = 2**j
            rhs -= c(x**l,y**l)/(d(x**l)*d(y**l))
        rhs -= B(x**n,y**n)
        for i in (u, v):
            assert sp.cancel(sp.diff(rhs, i)) == 0
        assert sp.cancel((x**n-1)*(y**n-1)*B(x**n,y**n)
                         -2*trap(x**n,y**n)) == 0
    print("Central, double and endpoint identities. Telescoping depth 2, 3, 4.")


def commutator():
    # Central difference in x applied to b times the one in y.
    b, bp, bm, cpp, cpm, cmp, cmm = sp.symbols("b bp bm cpp cpm cmp cmm")
    u, v = (cpp-cpm)/2, (cmp-cmm)/2
    raw = (bp*u-bm*v-b*(u-v))/2
    expected = ((bp-b)*u-(bm-b)*v)/2
    assert sp.expand(raw-expected) == 0 and sp.expand(raw) != 0
    assert sp.expand(u-v-(cpp-cmp-cpm+cmm)/2) == 0
    print("Commutator uses a differentiated field on both sides.")


def variation():
    # Formula (17), with arbitrary centred and antisymmetric normal matrices.
    def skew(name):
        w = sp.zeros(4)
        for i, j in combinations(range(4), 2):
            w[i,j] = sp.Symbol(f"{name}{i}{j}")
            w[j,i] = -w[i,j]
        return w

    def tangent(a, b, c):
        m = sp.zeros(4)
        m[2,3], m[1,3], m[1,2] = a, -b, c
        return m-m.T

    q, p, a, b, r, s, co = sp.symbols("q1 q2 z1 z2 gamma s c")
    z = sp.Matrix([0,a,b,0])
    W = [skew("N"), tangent(r,0,p+b/2), tangent(0,r,-q-a/2), tangent(p,-q,r)]
    V = [skew("F"), sp.zeros(4), sp.zeros(4), sp.zeros(4)]
    for d, L in [(sp.diag(1,1,1,-3), 3), (sp.eye(4), -1)]:
        R, S = (co,1,1,1), (s,0,0,0)
        total = 0
        for i, j in product(range(4), repeat=2):
            w, v = W[i]*d, V[i]*d
            total += (w*W[j]-W[j]*d*W[i])[i,j]
            total += R[j]*(w[i,j]*z[j]-w[j,j]*z[i])
            total -= S[j]*(v[i,i]*z[j]-v[j,i]*z[i])/sp.Integer(2)
        result = 2*r*r*(L-2)+2*((q+a/4)**2+(p+b/4)**2)+3*(a*a+b*b)/8
        assert sp.expand(total-result) == 0
        assert (sp.expand(total).coeff(r, 2) > 0) == (L == 3)
    print("Full (17), no prior condition q+z/4=0. Rotation coefficients +2 and -6.")


if __name__ == "__main__":
    powers()
    sampling()
    telescoping()
    commutator()
    variation()
