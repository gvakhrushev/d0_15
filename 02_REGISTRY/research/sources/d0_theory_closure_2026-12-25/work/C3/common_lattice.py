"""C3. Certified lattice anisotropy and direct measurements on full B19 data."""

from fractions import Fraction as Q
from itertools import product
from collections import defaultdict
from math import isqrt
import numpy as np
from common_sum import sample
from common_surface import field

N = 16
D = 16  # sample y=(1/D,1/D,0)
delta = Q(2, D*D)


def sqrt_interval_sum(poly, power, scale):
    # Outward rational enclosure of sum_j poly[j]*sqrt(j)/j^power.
    unit = 10**18
    low, high = 0, 0
    for j, c in poly.items():
        k = isqrt(j*unit**2)
        # Use one common denominator after interval enclosure of each term.
        numerator = scale*c
        p, q = sorted((numerator*k, numerator*(k+1)))
        low += p//j**power
        high -= (-q)//j**power
    return Q(low, unit), Q(high, unit)


def bound():
    fourth = defaultdict(int)
    transverse = defaultdict(int)
    for x, y, z in product(range(-N, N+1), repeat=3):
        m = x*x+y*y+z*z
        if m == 0:
            continue
        fourth[m] += 105*x**4-90*x*x*m+9*m*m
        den = (D*x-1)**2+(D*y-1)**2+(D*z)**2
        transverse[den] += 3*((x-y)**2-2*z*z)
    # Fourth derivative and finite-offset tangential split divided by |y|^2.
    tail = Q(12, N**2)+Q(1, 2*N**4)
    lo, hi = sqrt_interval_sum(fourth, 5, 1)
    low, high = lo-24*tail, hi+24*tail
    # Individual axial derivative polynomial on [0,1].
    for u in [0, Q(3, 7), 1]:
        assert abs(105*u*u-90*u+9) <= 24
    assert 73 < low < high < 76
    # For large k, pair k and -k. Second derivative of the tangential
    # difference has magnitude <= 408/(|k|-|y|)^5. Use |y|<1/10.
    p, q = sqrt_interval_sum(transverse, 3, D**5)
    err = 204*tail/(1-Q(1, 10*N))**5
    L, U = p/2/delta-err, q/2/delta+err
    assert 35 < L < U < 58
    print("Infinite lattice: 73 < A < 76, 35 < transverse split / |y|^2 < 58 (rational bounds).")
    print("Cube N=16 before tails: A=%.8f, split / |y|^2=%.8f." %
          (float(lo), float(p/2/delta)))
    return float(p/2/delta)


def readings(n, axis):
    k, y, mass = sample(n)
    i = np.flatnonzero(np.all(k == [axis*n//4, 0, 0], axis=1)).item()
    keep = np.arange(len(y)) != i
    a = field(y[i:i+1], y[keep], mass[keep])[0].item()
    sigma = n**3*mass[i]
    basis = np.eye(3)
    jumps, gaps = [], []
    plane = np.zeros((3, 3))
    for j in range(3):
        w, u, v = basis[j], basis[(j+1)%3], basis[(j+2)%3]
        for s, t in product((-1, 1), repeat=2):
            point = y[i]+(s*u+t*v)/(D*n)
            tangent = (s*u-t*v)/np.sqrt(2)
            plane += np.outer(tangent, tangent)-np.outer(w, w)
            d = point-y
            r2 = np.einsum("ij,ij->i", d, d)
            value = mass/(2*np.sqrt(r2))
            f = 1+value.sum()
            g = -np.einsum("i,ij->j", value/r2, d)
            hess = 3*np.einsum("i,ij,ik->jk", value/r2**2, d, d)
            hess -= np.eye(3)*(value/r2).sum()
            E = -2*hess/f**5+(6*np.outer(g, g)-2*(g@g)*np.eye(3))/f**6
            assert abs(np.trace(E)) < 4.e-10
            jumps.append(tangent@E@tangent-w@E@w)
            gaps.append(min(np.diff(np.linalg.eigvalsh(E))))
    assert np.linalg.norm(plane) < 1.e-14
    return -np.mean(jumps)*a**5/(sigma*float(delta)), max(gaps)


def short_time():
    import sympy as sp
    # Rotate the local frame to n=e1 by isotropy of the coordinate formula.
    n = sp.Matrix([1, 0, 0])
    z = sp.Matrix(sp.symbols("z:3"))
    b = sp.Matrix(sp.symbols("b:3"))
    D = 1-2*b.dot(z)+b.dot(b)*z.dot(z)
    num = z-z.dot(z)*b
    pole = 1+2*(n-b).dot(z)+(n-b).dot(n-b)*z.dot(z)
    assert sp.expand((num+D*n).dot(num+D*n)-D*pole) == 0
    # The radial amplitude of the exact model is proportional to 1/R^3.
    # Check signs in K'=-E-K^2 from the normal congruence of Schwarzschild.
    t, m = sp.symbols("t m", positive=True)
    R = sp.Function("R")(t)
    J = sp.Function("J")(t)   # radial Jacobi field
    for length, d2, E in [(R, -m/R**2, m/R**3), (J, 2*m*J/R**3, -2*m/R**3)]:
        rate = length.diff(t)/length
        assert sp.simplify((rate.diff(t)+rate**2+E).subs(length.diff(t, 2), d2)) == 0
    # Exact contraction of the cubic tensor with the two transverse axes.
    v = sp.Matrix([1, 1, 0])/sp.sqrt(2)
    u = sp.Matrix([1, -1, 0])/sp.sqrt(2)
    w = sp.Matrix([0, 0, 1])
    def comp(a):
        return sum(a[i]*a[j]*v[k]*v[l]*(
            1 if len({i,j,k,l}) == 1 else
            -sp.Rational(1, 2) if all((i,j,k,l).count(x) % 2 == 0 for x in range(3)) else 0)
            for i, j, k, l in product(range(3), repeat=4))
    assert (comp(u)-comp(w))/2 == sp.Rational(5, 8)
    print("Exact checks: cubic coefficient 5/8, transformed pole, both radial and transverse Jacobi signs.")


def run():
    short_time()
    limit_cube = bound()
    print("Full B19, y=(1,1,0)/16 with 12 images. Split normalized, eigenvalue gap physical.")
    for axis in (0, 1):
        for n in (8, 16, 32):
            coefficient, gap = readings(n, axis)
            print("p=%4.2f n=%2d   split=%.7f  max gap=%.7f" %
                  (axis/4, n, coefficient, gap))
            if n == 32:
                assert 35 < coefficient < 58
                assert abs(coefficient-limit_cube) < 2.0 and gap > .01


if __name__ == "__main__":
    run()
