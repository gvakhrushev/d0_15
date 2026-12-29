"""Independent exact checks for (2348)–(2395), without evolving a lattice."""

from fractions import Fraction as Q
from itertools import product
import sympy as s


def spherical_density():
    # Differentiate the radial and both angular connections of the LTB
    # spatial metric. No use of the contracted Bianchi shortcut in (2387).
    r = s.Symbol("r", positive=True)
    u = s.Function("u")(r)
    dr = lambda f: f.diff(r)
    R = r*u**2
    G = 1 + 2*r*dr(u)/u
    M = R*(1-G**2)/2
    A = s.cancel(dr(R)/G)
    Rtt = -M/R**2
    Att = dr(Rtt)/G
    rr = dr(Att/A)
    ang = -(Rtt*dr(R) + R*dr(Rtt) - 2*R*dr(R)*Att/A)/A**2
    dtt = s.cancel(rr/A**2 + 2*ang/R**2)
    rho = -(dr(dr(u))+2*dr(u)/r)/(2*s.pi*u**5)
    expected = -4*s.pi*dr(rho)/A**2
    assert s.cancel(dr(M)-4*s.pi*rho*R**2*dr(R)) == 0
    assert s.cancel(dtt-expected) == 0
    assert s.cancel(dtt+expected) != 0
    # Check a nontrivial jet at one point of a decreasing density.
    polynomial = 2-r**2/8+r**4/100
    value = s.cancel(dtt.subs(u, polynomial).doit().subs(r, 1))
    assert value > 0
    print("LTB radial D'' + 4*pi*grad(rho) = 0; D'' at sample", value,
          "reversed sign fails")


def target():
    r, m, A = s.symbols("r m A", positive=True)
    Z = r*(1+m**2/(4*r**2))
    assert s.expand(Z-(r*(1+m/(2*r))**2-m)) == 0
    assert s.diff(r*r-2*m*r, r)-2*(r-m) == 0
    assert s.diff(r*r-2*m*r, r)-2*r != 0
    Y, U = s.symbols("Y:3"), s.symbols("U:3")
    b = [-x/A**3 for x in U]
    length = sum(y*y for y in Y)
    den = 1-2*sum(z*y for z, y in zip(b, Y))+sum(z*z for z in b)*length
    P = [(y-z*length)/(A**2*den) for y, z in zip(Y, b)]
    zero = {y: 0 for y in Y}
    wrong = 0
    for k, a, j in product(range(3), repeat=3):
        got = -A**4*P[k].diff(Y[a], Y[j]).subs(zero)
        expected = 2*(int(k == j)*U[a]+int(k == a)*U[j]-int(a == j)*U[k])/A
        assert s.cancel(got-expected) == 0
        wrong += int(s.cancel(got+expected) != 0)
    assert wrong == 21
    print("harmonic Z and 27 components of target at centre; sign failures", wrong)


def equations():
    # Independent formal arrays at a point. The source has to cancel in
    # (2360) for arbitrary F and L, not just a homogeneous equation.
    a0, au, av, u2, w2, bu, bv, lu, lw, f = s.symbols(
        "a0 au av u2 w2 bu bv lu lw f")
    v2 = u2-w2
    residual = au*u2-bu-lu-f
    predicted = av*v2-bv-(lu-lw)-f
    right = residual+(a0-au)*w2+(av-au)*v2+bu-bv+lw
    assert s.expand(right-a0*w2-predicted) == 0
    assert s.expand(right-a0*w2-predicted-lw) != 0
    # Mode of the model exterior which would be lost by a logarithm.
    a, r, b, h, k, R = s.symbols("a r b h k R", positive=True)
    v = a/r
    assert s.diff(r**2*v.diff(r), r) == 0
    assert s.cancel((v/b**2).subs({a: R*h**3/b, r: 1}).subs(b, k*h/8)
                    - R*(8/k)**3) == 0
    x, time = s.symbols("x time", positive=True)
    assert s.integrate((time-x)**2, (x, 0, time)) == time**3/3
    print("tube residual, exact a/r mode, physical rescaling, time primitive OK")


def powers():
    # Interpolation at s=delta/G in (2352), where G=delta^(1/3) M^(2/3).
    assert (2-Q(3, 2)+Q(3, 2)*Q(1, 3), Q(3, 2)*Q(2, 3)) == (1, 1)
    # Morrey to potential, gradient and local Hessian.
    assert [2+Q(3, 2)-k for k in (2, 3, 4)] == [Q(3, 2), Q(1, 2), -Q(1, 2)]
    # a=16^-n, b=4^-n. Physical constants omitted. Evaluate every inner
    # cutoff, not just the largest interval, with exact dyadic weights.
    tested = 0
    for n in range(1, 57):
        a, b = Q(1, 16**n), Q(1, 4**n)
        weak, strong, square, mixed, cut = [Q(0)]*5
        for j in range(n+1):
            d, m = a*16**j, Q(1, 8**j)
            weak += d*m
            strong += d*(a/d)
            square += d*m*m
            mixed += d*(a/d)*d
            cut += d*b*m*d
            assert weak < 2*d*m
            assert strong/a == j+1   # loss in the naive endpoint estimate
            assert square < 2*a
            assert mixed < 2*a*d
            assert cut < 2*a
            tested += 1
        assert (1+2*n)*b*m <= 2*a
        assert a/b**2 == 1 and m/b**2 == 2**n
    print("exact shell sums", tested, "naive endpoint factor", strong/a,
          "squared weak part/a < 2; no endpoint loss after parts")


if __name__ == "__main__":
    spherical_density()
    target()
    equations()
    powers()
