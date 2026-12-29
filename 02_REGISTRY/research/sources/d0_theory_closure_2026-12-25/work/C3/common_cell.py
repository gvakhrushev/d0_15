"""C3. Direct B19 measurements with and without the cell-volume subtraction."""

from fractions import Fraction as Q
from math import comb

import numpy as np
from numpy.polynomial.legendre import leggauss
from common_surface import field, rays
from common_sum import sample


def radial(n, lo, hi):
    # Integrate the smooth compact bump against dt and normalize it.
    t, w = leggauss(n)
    w *= np.exp(-1/(1-t*t))
    return (lo+hi)/2+(hi-lo)*t/2, w/w.sum()


def continuum(p):
    # Spherical shell integrals of the smooth continuum profile.
    y, w = leggauss(24)
    def integral(j, a, b):
        x = a+(b-a)*(1+y)/2
        return (b-a)/2*w.dot((1-x*x)**8*x**j)
    inner = integral(2, 0, p)
    return 1+2*np.pi*(inner/p+integral(1, p, 1)), -2*np.pi*inner/p**2


def measure(n, order=10, nr=8):
    h = 1/n
    k, y, alpha = sample(n)
    pole = np.all(k == [3*n//4, 0, 0], axis=1)
    p = y[pole][0]
    a = field(p[None, :], y[~pole], alpha[~pole])[0].item()
    exact = alpha[pole].item()*a**7
    normal, weights = rays(order)
    # kappa=0.08. The outer measurement uses -chi' as the weight in dr.
    radii, wr = radial(nr, .24, .32)
    vchi = 4*np.pi/3*wr.dot(radii**3)
    p0 = 0.
    for r, weight in zip(radii*h, wr):
        f, g = field(p+r*normal, y, alpha)
        dn = (g*normal).sum(axis=1)
        p0 -= weight*2*r*r*weights.dot(f**7*dn)
        assert abs(-2*r*r*weights.dot(dn)/alpha[pole].item()-1) < 2.e-6
    # The inner average is an integral in dr times the angular average,
    # i.e. a smooth normalized volume weight proportional to bump/r^2.
    radii, wa = radial(nr, .16, .24)
    dB = np.zeros(3)
    for r, weight in zip(radii*h, wa):
        f, g = field(p+r*normal, y, alpha)
        # Quarter-turn symmetry makes the two transverse means zero.
        dB[0] += weight*weights.dot(4*f**3*g[:, 0])
    # For a spatial block B*I and zero shift/time derivatives,
    # S00-D^2 G00/(8*pi) = -7/(32*pi) |grad B|^2.
    vol = -7/(32*np.pi)*vchi*np.dot(dB, dB)
    fp, bp = continuum(p[0])
    theory = -7/(2*np.pi)*fp**6*bp**2*vchi
    return np.array([exact/h**3, p0/h**3, vol,
                     p0/h**3-vol-exact/h**3, theory])


def sign():
    # Integrate the spherical polynomial exactly and bound 3 < pi < 22/7.
    r = Q(3, 4)
    s = (1-r*r)**8
    inner = sum((-1)**j*comb(8, j)*r**(3+2*j)/(3+2*j) for j in range(9))
    outer = (1-r*r)**9/18
    assert 1+2*Q(22, 7)*(inner/r+outer) < Q(8, 7)
    assert 6*inner/r**2 > Q(1, 6)
    # Explicit upper bound after removing the positive common factor psi^6.
    bound = s*Q(8, 7)-Q(14, 3)*Q(6, 25)**3*Q(1, 6)**2
    assert bound < 0
    print("Exact upper bound for limiting raw flux / (h^3 psi^6):", bound, "< 0")


def run():
    sign()
    print("Initial B19, p=(3/4,0,0), radii 0.24h--0.32h. All entries normalized by h^3.")
    print("n     alpha*A^7         raw             volume         corrected-true     limiting bias")
    results = []
    for n in (8, 12, 16, 24, 32):
        z = measure(n)
        if n in (8, 16):
            check = measure(n, 14, 14)
            # Compare the corrected results and the predicted continuum
            # limit separately to expose quadrature in the radial bump.
            assert abs(z[3]-check[3]) < 5.e-6
            assert abs(z[4]-check[4]) < 5.e-6
        print(f"{n:2d}  "+"  ".join(f"{a: .8e}" for a in z), flush=True)
        results.append(z)
    start, end = results[0], results[-1]
    assert all(z[1] < 0 < z[1]-z[2] for z in results)
    assert abs(end[3]) < .3*abs(start[3])
    assert abs(end[3]) < .05*abs(end[1]-end[0])
    assert abs(end[2]-end[4]) < .04*abs(end[4])
    print("The unsubtracted flux retains a nonzero volume term.")


if __name__ == "__main__":
    run()
