"""Finite independent cross-checks for (3659)-(3686). No evolution solver."""

from cmath import exp
from fractions import Fraction as Q
from itertools import product
from math import hypot, log, sqrt

import sympy as sp


def weighted():
    t, beta = sp.symbols("t beta", positive=True)
    b = sp.Function("F")(t)
    w = sp.exp(-2*beta*t)
    assert sp.expand((w*b).diff(t)+2*beta*w*b-w*b.diff(t)) == 0
    D, ell, k, L = sp.symbols("D ell k L", positive=True)
    raw = (D/L + (D/L)**3*((1+k/D)/(1+k))**2)/D
    upper = 1/L+2*D**2/L**3/(1+k)**2+2/L**3*(k/(1+k))**2
    assert sp.simplify(upper-raw-(D-k)**2/L**3/(1+k)**2) == 0
    assert sp.simplify(ell**(-2)/(ell**(-sp.Rational(2, 3)))**3) == 1
    print("3670/3675: frequency majorant gap is a square, endpoint weight exact")


def centered():
    # Both Fourier variables of the kernel have the same center.
    D, x, y, k = sp.symbols("D x y k", positive=True)
    a, b, c, d = sp.symbols("a b c d", real=True)
    r = sp.sqrt((D+x-y)**2+(a-b)**2+(c-d)**2)
    phase = r-x+y
    origin = {v: 0 for v in [x, y, a, b, c, d]}
    assert all(phase.diff(v).subs(origin) == 0 for v in origin)
    assert (r+x-y).diff(x).subs(origin) == 2
    assert sp.simplify(phase.diff(a, b).subs(origin)+1/D) == 0
    assert sp.simplify((r-D-x+y)*(r+D+x-y)-(a-b)**2-(c-d)**2) == 0
    print("3665/3682: 6 centered gradients vanish, reversed sign gives 2, mixed transverse derivative -1/D")


def cone():
    # Exact projection and cap count about the first axis at four sizes.
    out = []
    for m in (2, 4, 8, 16):
        box = range(-2*m+1, 2*m)
        rays = [(x, x*x+y*y+z*z) for x, y, z in product(box, repeat=3)
                if m*m <= x*x+y*y+z*z < 4*m*m]
        par = sum(x > 0 and x*x == r2 for x, r2 in rays)
        cap = sum(x > 0 and (2*m*m*x)**2 >= (2*m*m-1)**2*r2 for x, r2 in rays)
        assert par == m and par < cap <= 12*m
        out.append((par, cap))
    print("3668: parallel/within 1/m at m=2,4,8,16", out)


def line():
    # Use transverse offsets, nonzero emission delay and the actual
    # Euclidean distance in the two phases. Test a positive discrete profile.
    ratios = []
    for n in (16, 64, 256, 1024):
        h = Q(1, 4*n)
        L = int(h**(-2))
        k = L/1024
        coherent = reverse = 0j
        harmonic = 0
        for j in range(1, n, 2):
            D = (n-j)*L
            harmonic += k/D
            for yaw, weight in [(2, .25), (3, .5), (5, .25)]:
                r = hypot(D+1, yaw)
                # Stable evaluation of r - D - 1.
                err = yaw*yaw/(r+D+1)
                coherent += weight*k/r*exp(-1j*k*err)
                reverse += weight*k/r*exp(-1j*k*err)*(-1)**((j-1)//2)
        assert .99*harmonic < coherent.real <= harmonic
        assert abs(reverse) < .0011
        assert coherent.real > log(n)/2048
        ratios.append(round(1024*coherent.real, 5))
    print("3683: scaled aligned arrivals at N=16,64,256,1024", ratios)


def iterate():
    # Compare the finite-depth expansion with the recursion for every
    # upper time, using positive, nonconstant local error values.
    c = Q(3, 64)

    def B(k, t):
        return Q((k+2)**2*t*t, k+1) if t > 0 else 0

    def A(k, t):
        return B(k, t)+c*A(k+1, t-2) if t > 0 else 0

    hits = 0
    for k, t, m in product(range(3), range(1, 21), range(1, 14)):
        total = sum(c**l*B(k+l, t-2*l) for l in range(m))
        assert total+c**m*A(k+m, t-2*m) == A(k, t)
        assert A(k, t) <= sum(c**l*B(k+l, t) for l in range(m))+c**m*A(k+m, t-2*m)
        hits += 1
    weights = [0, 0, 0, 1, 2, 3]
    for k in range(3):
        assert all(weights[k+l] <= l for l in range(5-k+1))
    assert Q(2*3-3)-Q(3, 2) == Q(3, 2)
    print(f"3662/3684: {hits} recursions exact, terminal orders 5,5,5 give >= h^(3/2) gain before logs")


if __name__ == "__main__":
    weighted()
    centered()
    cone()
    line()
    iterate()
