"""C3. Independent checks of conformal mass, TT projection and lattice limit."""

from math import pi
import numpy as np
import sympy as sp
from numpy.polynomial.legendre import leggauss
from scipy.fft import irfftn, next_fast_len, rfftn
from scipy.special import beta, betainc


def mass_factor():
    # Smooth axisymmetric Brill seed q=rho^2 exp(-rho^2-z^2).
    # All Fourier transforms below omit pi^(3/2) exp(-|k|^2/4).
    x, y, z, k, c = sp.symbols("x y z k c", real=True)
    rho, s = x*x+y*y, 1-c*c
    pol = 2 + (4*(rho+z*z)-12)*rho
    def fourier(P):
        def factor(m, t):
            if m == 0:
                return sp.Integer(1)
            if m == 2:
                return sp.Rational(1, 2)-t/4
            assert m == 4
            return sp.Rational(3, 4)-3*t/4+t**2/16
        return sp.expand(sum(a*factor(i, k*s)*factor(j, sp.Integer(0))*factor(l, k*c*c)
                             for (i, j, l), a in sp.Poly(P, x, y, z).terms()))
    p = fourier(pol)
    assert p.subs(k, 0) == 0
    # k denotes the square of frequency. Azimuthal frequency coordinate is zero.
    difference = c*c*fourier(2*x*x)+s*fourier(2*rho)-fourier(2*y*y)
    def ball_mean(poly):
        # Expectation over independent standard Gaussian frequencies.
        poly = sp.integrate(sp.cancel(poly), (c, -1, 1))/2
        return sum(a*sp.factorial2(2*i+1) for (i,), a in sp.Poly(poly, k).terms())
    # ratio of two integrals must be 2 for coefficient 1/(256 pi).
    lap = ball_mean(p**2/k)
    tt = ball_mean(k*difference**2/2)
    assert tt == 2*lap and tt > 0
    print("Brill seed, Gaussian Fourier moments   Poisson", lap, " TT", tt, " ratio", tt/lap)


def radial_data():
    x, u = sp.symbols("x u", positive=True)
    anti = lambda j: sp.integrate(u**(j-4)*(1-u)**2, (u, x, 1))
    d = sp.Matrix([7*x**6*(1-x)**2+21*x*anti(8)/(1-x), -168*x*anti(9)/(1-x)])
    G = (d*d.T*x**2/(1-x)**4).applyfunc(lambda a: sp.integrate(sp.cancel(a), (x, 0, 1)))
    assert G.det() > 0 and G[0, 0] > 0
    print("radial Gram", G.tolist(), " determinant", G.det())
    return G


def poisson_ell_two(c1, c2):
    # Alternate real-space TT energy by double divergence, without (1153).
    x = sp.Symbol("x", positive=True)
    deriv = lambda h: (1-x)**2*sp.diff(h, x)
    inv = (1-x)/x
    f = c1*(x**7-1)
    d = -sp.Rational(21, 2)*c1*inv*x**8+84*c2*inv*x**9
    g = deriv(f)-2*d*inv/3
    h = 2*deriv(d)/3+8*d*inv/3
    source = sp.factor(deriv(g)-g*inv+deriv(h)+2*h*inv)
    grad = deriv(f)**2+sp.Rational(4, 15)*deriv(f)*deriv(d)
    grad += sp.Rational(4, 45)*deriv(d)**2+sp.Rational(16, 15)*inv**2*d**2
    div = g**2/3+sp.Rational(2, 15)*(2*g*h+h*h)
    # Symmetry of the Green kernel for -Delta at l=2 makes the two triangles equal.
    z = sp.Symbol("z")
    outer = sp.integrate(sp.cancel(source.subs(x, z)/(z*(1-z))), (z, x, 1))
    kernel = 2*source*outer/(75*inv**2)
    value = sp.cancel(x**2*(grad-2*div+kernel)/(1-x)**4)
    assert value.is_polynomial(x)
    return sp.Rational(5, 2)*sp.integrate(value, (x, 0, 1))


def lattice(n, G):
    # All regular first and second derivatives by zero-padded convolutions.
    # The origin coefficient of every convolution is exactly zero.
    side = next_fast_len(4*n+1)
    s = (side,)*3
    j = np.arange(side)
    w = np.where(j <= side//2, j, j-side)/n
    grid = [a.reshape(tuple(side if i == k else 1 for i in range(3)))
            for k, a in enumerate([w, w, w])]
    rr = sum(a*a for a in grid)
    a = .3*np.maximum(1-rr, 0)**8/n**3
    take = a > 0
    a_hat = rfftn(a)
    rr[0, 0, 0] = np.inf
    ri = rr**(-.5)
    def probe(kernel):
        return irfftn(rfftn(kernel)*a_hat, s=s)[take]/2
    A = 1+probe(ri)
    b = [probe(y*(-ri**3))/A for y in grid]
    bb = sum(y*y for y in b)
    cross = 0.
    for i in range(3):
        for j in range(i, 3):
            H = probe(3*grid[i]*grid[j]*ri**5-(i == j)*ri**3)/A
            B = b[i]*b[j]-(i == j)*bb/3
            cross += (2-(i == j))*(G[0, 0]*H**2+2*G[0, 1]*H*B+G[1, 1]*B**2)
    return take.sum(), (16*pi/5)*np.sum(a[take]*cross*A**(-13))


def limit(n, G):
    x, w = leggauss(n)
    r = (x+1)/2
    sig = .3*(1-r*r)**8
    I = .15*beta(1.5, 9)*betainc(1.5, 9, r*r)
    u = 1+2*pi*(I/r+.3*(1-r*r)**9/18)
    H = 2*pi*(3*I/r**3-sig)/u
    B = (2*pi*I/r**2/u)**2
    C = (G[0, 0]*H**2+2*G[0, 1]*H*B+G[1, 1]*B**2)*2/3
    return (16*pi/5)*np.sum(w*2*pi*r*r*sig*u**(-13)*C)


if __name__ == "__main__":
    mass_factor()
    exact = radial_data()
    G = np.array(exact, dtype=float)
    for pair in ((1, 0), (0, 1), (1, 1), (4, 1), (5, 1)):
        v = sp.Matrix(pair)
        val = poisson_ell_two(*pair)
        gram = (v.T*exact*v)[0]
        print("l=2  H,B", pair, " Poisson", val, " Gram", gram)
        assert val == gram
    ref = limit(128, G)
    assert ref > 0 and abs(limit(76, G)-ref) < 1.e-11
    print(f"radial limit L {ref:.10f}  m/t^4 {ref/(256*pi):.12f}")
    prev = np.inf
    for n in (4, 6, 8, 12, 16, 24):
        count, val = lattice(n, G)
        print(f"n={n:2d}  holes={count:5d}  leading local sum {val:.9f}  ratio {val/ref:.7f}")
        assert abs(val-ref) < prev
        prev = abs(val-ref)
    assert prev < .03*ref
