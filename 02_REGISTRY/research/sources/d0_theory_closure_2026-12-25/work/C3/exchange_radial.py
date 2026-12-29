"""Independent algebra and lattice sums for C3, (2827)–(2851)."""
from math import fsum, isqrt, pi

import sympy as s


def tensor():
    p, grad, V, density, area, C = s.symbols("p grad V sigma Hess33 C", positive=True)
    rho = density/p**5
    # Approach the pole on the third axis. Spatial derivatives are Euclidean.
    f0 = s.diag(V, V, -2*s.pi*density-2*V)
    plane = s.diag(1, 1, 0)
    cell = s.diag(-C/2, -C/2, C)
    I = s.eye(3)
    Q = s.diag(-2*grad**2, -2*grad**2, 4*grad**2)
    fdiscrete = f0+2*s.pi*density*I/3+density*cell
    assert s.simplify(fdiscrete.trace()) == 0
    a = -2*fdiscrete/p**5+Q/p**6
    b = -2*(f0+f0.trace()*I)/p**5+Q/p**6
    assert s.simplify(a-b+rho*(16*s.pi*I/3+2*cell)) == s.zeros(3)
    K = 2*s.diag(V, V, area)/p-Q/p**2
    acc = (plane*K).trace()/(2*p**4)
    x = s.symbols("x", positive=True)
    gamma = 1+2*x*grad/p
    mass = x*p**2*(1-gamma**2)/2
    assert s.simplify(acc.subs(V, grad/x)+mass/(x**3*p**6)) == 0
    old = acc+(plane*a).trace()/2+4*s.pi*rho/3
    assert s.simplify(old-C*rho) == 0
    assert s.simplify(old+rho*(plane*cell).trace()) == 0
    assert s.simplify(old-rho*(plane*cell).trace()) != 0
    print("transverse acceleration agrees with -M/R^3. Dropping the correction leaves +C33*rho. Opposite sign fails")


def flux():
    x, y, z, t = s.symbols("x y z t")
    a = s.Function('A')(x, y, z)
    hessian = s.hessian(a, [x, y, z])
    d = s.eye(3)+t*hessian
    variation = d.adjugate().diff(t).subs(t, 0)
    assert s.simplify(variation-hessian.trace()*s.eye(3)+hessian) == s.zeros(3)
    for j in range(3):
        assert s.simplify(sum(variation[j, k].diff(v)
                              for k, v in enumerate([x, y, z]))) == 0
    assert s.simplify(sum(hessian[0, k].diff(v)
                          for k, v in enumerate([x, y, z]))) != 0
    print("all three cofactor divergences vanish on Hessians. Removing trace fails")


def plane_total(R):
    # One quadrant of a disk, including one semi-axis. Sum is absolutely convergent.
    return 4*fsum(1/(a*a+b*b)**1.5 for a in range(1, R+1)
                  for b in range(isqrt(R*R-a*a)+1))


def zone(n, first):
    # Reindex with center (0,0,n). Include a node using only integer comparisons.
    # 2/n+1/n^4 is in (0,1), n+1/4 is in (n,n+1).
    radius2 = n*n+(0 if first else n)

    def summands():
        for z in range(-n, n+1):
            k = z-n
            for x in range(isqrt(radius2-z*z)+1):
                ymax = isqrt(radius2-z*z-x*x)
                for y in range(ymax+1):
                    r = x*x+y*y+k*k
                    if r:
                        mult = (1 if x == 0 else 2)*(1 if y == 0 else 2)
                        yield mult*(3*k*k-r)/(2*r**2.5)

    return fsum(summands())


def limits():
    u = s.symbols("u")
    assert s.integrate(s.pi*(s.Rational(1, 2)-u**2/8), (u, 0, 2)) == 2*s.pi/3
    for n in (4, 7, 10):
        for first in (True, False):
            m = s.Rational(1, n**2) if first else s.Rational(1, 2)
            explicit = fsum((2*k*k-a*a-b*b)/(2*(k*k+a*a+b*b)**2.5)
                            for a in range(-n, n+1)
                            for b in range(-n, n+1)
                            for k in range(-2*n, 1)
                            if (k or a or b) and a*a+b*b+(n+k)**2 < (n+m)**2)
            assert abs(zone(n, first)-explicit) < 1e-12
    # A rigorous interval bound for the sign uses the 8j lattice points on each
    # square of max norm j. For j>R/sqrt(2) the tail costs <= 8/floor(R/sqrt(2)).
    R = 512
    Z = plane_total(R)
    lo = Z/4
    hi = lo+2/isqrt(R*R//2)
    # Separate rational lower bound, independent of floating-point disk sums.
    bound = sum(isqrt(10**12//(a*a+b*b)**3)
                for a in range(-16, 17) for b in range(-16, 17) if a or b)
    assert 3*7*bound > 8*22*10**6
    rows = []
    for n in (12, 24, 48, 72):
        rows.append((n, round(zone(n, True), 6), round(zone(n, False), 6)))
    print("finite sums (n, near, half)", rows)
    print("limit estimates from disk and tail", tuple(round(v, 5) for v in
          (2*pi/3+lo, 2*pi/3+hi, 2*pi/3-hi, 2*pi/3-lo)))
    print("exact Z2 lower bound", str(bound)+"/1000000 > 8*pi/3. Two limiting signs are opposite")


if __name__ == "__main__":
    tensor()
    flux()
    limits()
