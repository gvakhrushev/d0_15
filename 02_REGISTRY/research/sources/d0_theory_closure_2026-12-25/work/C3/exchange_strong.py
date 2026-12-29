"""Finite checks for (1917)-(1970). Does not solve the vacuum PDE."""

from fractions import Fraction as Q

import mpmath as mp
import sympy as s


def commutators():
    # Projected group velocity for a flat half-wave and the horizon sign.
    X = s.Matrix(s.symbols('x0:3'))
    F = s.Matrix(s.symbols('f0:3'))
    r = s.sqrt(X.dot(X))
    v = -F / s.sqrt(F.dot(F))
    theta = X.dot(v)/r
    assert s.simplify(sum(vi*theta.diff(xi) for vi, xi in zip(v, X)) -
                      (1-theta**2)/r) == 0
    R, t = s.symbols("r t", positive=True)
    f = 1-2/R
    u = s.Function('u')(R, t)
    for k in range(1, 7):
        a = -s.diff(f*u.diff(R, 2), R, k).expand()
        assert a.coeff(u.diff(R, k+2)) == -f
        assert a.coeff(u.diff(R, k+1)).subs(R, 2) == -s.Rational(k, 2)
    print("angular speed identity OK, horizon coefficients -j/2 for j=1..6")
    z = s.symbols("z", real=True)
    V = f/R**2
    assert s.factor(V.diff(R)).subs(R, 3) == 0 and V.diff(R, 2).subs(R, 3) < 0
    cub = 1-z**2-2*(1-z**3)/R
    assert s.simplify(cub.subs(R, 3) - (1-z)**2*(1+2*z)/3) == 0
    assert s.simplify(cub.subs(z, 1-t**2)/t**2 -
                      (2-t**2-2*(3-3*t**2+t**4)/R)) == 0
    print("trapping maximum at 3 and critical double root OK")


def ring(x, zone):
    # Relative powers of L after extracting E. x=log_L R.
    b = (Q(1, 2), Q(3, 2)-x, Q(3, 2)-2*x)[zone]
    e, ep = Q(-5, 2), Q(-3)
    c = max(2*x-3, -2, x-Q(11, 4))
    mixed = 2*x+b+e
    zlin = Q(1, 2)+b+c
    zquad = Q(1, 2)+2*b+e
    speed = max(mixed-x, zlin-x, zquad-x, x+b+ep, b+e, b-x+e)
    return mixed, zlin, zquad, speed, b-2*x+e+Q(9, 4)*x, 2*x-3


def powers():
    a = Q(2, 3)
    # Each entry is a maximum of affine functions. Endpoints suffice.
    powers = []
    for zone, ends in enumerate(((Q(0), a), (a, a), (a, Q(1)))):
        powers.extend(ring(x, zone) for x in ends)
    bounds = [max(c) for c in zip(*powers)]
    assert max(bounds[:3]) <= -Q(1, 3) and bounds[3] <= -1
    assert bounds[4] < 0 and bounds[5] <= -1
    print("max relative exponents (1943)-(1945), coefficient, lower:",
          *(str(b) for b in bounds))
    # Sum exactly the dimensionless absorption factors, including small R.
    for j in range(31):
        a = sum(Q(2**k, 2**j)**3 for k in range(j+1))
        assert a == Q(8, 7)*(1-Q(1, 8)**(j+1)) < Q(8, 7)
    print("sum of cubic dyadic factors < 8/7 times largest (levels 0..30)")


def near_turn(a, angle):
    # Independent Binet equation u''=-u+3u^2 for u=1/r,
    # from the turning point. Taylor time stepping in polar angle.
    dt = angle/256
    c, v = 1/a, mp.mpf(0)
    for _ in range(256):
        t = [c, v]
        for n in range(29):
            t.append((-t[n]+3*mp.fsum(t[i]*t[n-i] for i in range(n+1))) /
                     ((n+1)*(n+2)))
        c = mp.polyval(t[::-1], dt)
        v = mp.polyval([k*t[k] for k in range(30, 0, -1)], dt)
    return c, v


def bending():
    def Phi(a):
        return 4*mp.quad(lambda z: 1/mp.sqrt(2-z*z-2*(3-3*z*z+z**4)/a), [0, 1])

    mp.mp.dps = 48
    for k in (1, 2):
        target = 2*k*mp.pi
        a = mp.findroot(lambda z: Phi(z)-target,
                        ((3.4, 3.8) if k == 1 else (3.01, 3.04)))
        b = a/mp.sqrt(1-2/a)
        assert a > 3 and b > 3*mp.sqrt(3) and abs(Phi(a)-target) < mp.mpf('1e-32')
        u, v = near_turn(a, target/2)
        assert abs(u)+abs(v+1/b) < mp.mpf('1e-29')
        print("turn", k, "r_min", mp.nstr(a, 16), "b", mp.nstr(b, 16),
              "Binet endpoint error < 1e-29")


if __name__ == "__main__":
    commutators()
    powers()
    bending()
