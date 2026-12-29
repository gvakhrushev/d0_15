"""C3. Signs, principal part and a direct sphere flux, (2534)–(2566).

Finite checks only. No evolution or proof of compactness is inferred here.
"""

from fractions import Fraction as Q
from itertools import combinations_with_replacement as pairs, product
from math import erfc, exp, fsum, pi, sqrt
import sympy as sym


def lattice():
    # Split the theta integral at 1 and invert in the part below 1.
    def value(M):
        return (-3 + fsum(erfc(sqrt(pi*k))/sqrt(k)+exp(-pi*k)/(pi*k)
                          for p in product(range(-M, M+1), repeat=3)
                          if (k := sum(x*x for x in p))))/2
    C = value(5)
    assert abs(C-value(4)) < 1.e-13 and C < 0
    c = -2*C/3
    print(f"theta sum C_lat = {C:.10f}, gradient coefficient = {c:.10f}")
    # Direct punctured sum of F_1 with sigma(x)=x_1 exp(-pi |x|^2).
    # This local test for the coefficient is not a density for B19.
    def direct(n):
        weights = [1]+[2]*(5*n)
        return fsum(weights[i]*weights[j]*weights[l] * exp(-pi*k/n**2)
                    * (i*i/k-1+2*pi*i*i/n**2)/(2*sqrt(k))
                    for i, j, l in product(range(5*n+1), repeat=3)
                    if (k := i*i+j*j+l*l))
    approx = [direct(n) for n in (4, 8, 16)]
    err = [abs(c-v) for v in approx]
    assert 0 < err[2] < err[1]/3 < err[0]/9 < .01
    assert min(abs(c+v) for v in approx) > 1
    print("direct nodal gradient test (4, 8, 16) =",
          *(f"{x:.8f}" for x in approx))


def pulse():
    s, c, d1, d2, d3 = sym.symbols("s c d1 d2 d3")
    x = sym.symbols("x1:4")
    for xi, di in zip(x, (d1, d2, d3)):
        assert (s*s*di/2).diff(s)-(s*(c+di*xi)).diff(xi) == 0
        assert (s*s*di/2).diff(s)+(s*(c+di*xi)).diff(xi) != 0
    # Gradient at the centre of cos(s|D|)(x1*zeta(r)).
    z = sym.Function("z")(s)
    avg = z + s*z.diff(s)/3
    out = sym.expand((s*avg).diff(s))
    assert out.subs(z, 1).doit() == 1 and out.subs(z, 0).doit() == 0
    # For z=1+r^2 the wave can also be computed by two Laplacians.
    assert sym.expand(out.subs(z, 1+s*s).doit()-1-5*s*s) == 0
    print("mixed gauge residuals 0. Pulse force / B before and after = 0, -2")


I = range(4)
sg = (-1, 1, 1, 1)
eta = lambda i, j: sg[i] if i == j else 0


def principal():
    # Arbitrary independent symmetric second jets, with first jets zero.
    cases = 0
    for (i, j), (k, l) in product(pairs(I, 2), repeat=2):
        def v(a, b):
            return int((min(a, b), max(a, b)) == (i, j))

        def d(a, b):
            return int((min(a, b), max(a, b)) == (k, l))

        def up(a, b):
            return sg[a]*sg[b]*v(a, b)

        tr = sum(sg[a]*v(a, a) for a in I)

        def T(m, n):
            return sum(d(a, b)*(tr*(eta(m, n)*eta(a, b)-eta(m, b)*eta(a, n))
                                - up(m, n)*eta(a, b)-eta(m, n)*up(a, b)
                                + up(m, b)*eta(a, n)+eta(m, b)*up(a, n))
                       for a, b in product(I, repeat=2))

        def twice_ricci(m, n):
            return sum(sg[a]*(d(a, m)*v(a, n)+d(a, n)*v(a, m)
                              - d(m, n)*v(a, a)-d(a, a)*v(m, n)) for a in I)
        R2 = sum(sg[a]*twice_ricci(a, a) for a in I)
        for m, n in pairs(I, 2):
            assert 2*T(m, n) == sg[m]*sg[n]*(2*twice_ricci(m, n)-eta(m, n)*R2)
            cases += 1
    print("double divergence vs twice Einstein, second-jet components =", cases)


def flux():
    # At the north pole of a unit sphere. The quadratic part of T-2DE
    # can use affine metrics with arbitrary prescribed first derivatives.
    # U=1/r, V=B.x. g00=-1+2U+4V, gij=(1+2U)delta_ij.
    def q(u, b, j):
        a = (0, 0, 0, -2*u)
        w = tuple(a[i]+4*b*int(i == j) for i in I)

        def dg(k, m, n):
            return (w[k] if m == 0 else a[k]) if m == n else 0

        def gamma(i, j, k):
            return sg[i]*(dg(j, i, k)+dg(k, i, j)-dg(i, j, k))//2

        def dgamma(l, i, j, k):
            return -sg[i]*dg(l, i, i)*gamma(i, j, k)

        def ricci(m, n):
            return (sum(dgamma(i, i, m, n)-dgamma(n, i, m, i) for i in I)
                    + sum(gamma(i, i, k)*gamma(k, m, n)-gamma(i, n, k)*gamma(k, m, i)
                          for i, k in product(I, repeat=2)))
        R = sum(sg[i]*ricci(i, i) for i in I)
        # Spatial double divergence is (delta_ij Delta-d_ij)(-g00 g11).
        T3j = w[3]*a[j]+w[j]*a[3]-2*int(j == 3)*sum(w[i]*a[i] for i in I)
        return T3j-(2*ricci(3, j)-R*int(j == 3))

    tang, norm = [q(1, 1, j)-q(1, 0, j)-q(0, 1, j) for j in (1, 3)]
    mean = Q(2*tang+norm, 3)
    assert mean == -8 and mean != 8
    assert 4*mean == 16*(-2)
    print("mixed radial flux tangential, normal, mean, integral/pi =",
          tang, norm, mean, 4*mean)


def powers():
    # Worst powers for lambda=h^2, N=o(h^(-1/2)).
    # The small-o in the last square is essential.
    def powers_of_h(terms):
        return [p+2*Q(q)-Q(n, 2) for p, q, n in terms]
    wave = powers_of_h([(1, 0, 0), (2, "-1/2", 1), (3, 0, 2), (0, "1/2", 1)])
    core = powers_of_h([(2, 2, 0), (3, "3/2", 1)])
    force = powers_of_h([(6, 0, 0), (7, "-1/2", 1), (8, 0, 2), (6, 0, 2)])
    assert min(wave) > 0 and min(core) > 5 and min(force[:-1]) > 5
    # The same contradiction on an enlarged spherical cut.
    lam = Q(5, 3)
    assert lam/2-Q(1, 2) > 0 and 2+2*lam > 5
    assert 3+3*lam/2-Q(1, 2) == 5  # little-o, no logarithm in (2557)
    assert force[-1] == 5
    assert powers_of_h([(6, 0, 3)])[0] < 5
    print("lowest powers wave, core, force =", min(wave), min(core), min(force),
          "(last term uses little-o)")


if __name__ == "__main__":
    lattice()
    pulse()
    principal()
    flux()
    powers()
