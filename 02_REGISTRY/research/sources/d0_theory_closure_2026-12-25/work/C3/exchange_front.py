"""Check the first outgoing front and the reset in the same geometry."""

from fractions import Fraction as F
import sympy as s


def chart():
    m, r, rho = s.symbols("m r rho", positive=True)
    R = r+m
    u = m/r
    time = (1-u)/(1+u)
    rad = 1/time
    tan = (1+u)**2
    q = rho+m*m/(4*rho)
    f = 1+m/(2*rho)
    assert s.cancel(s.diff(q, rho)**2*rad.subs(r, q)-f**4) == 0
    assert s.cancel((q/rho)**2*tan.subs(r, q)-f**4) == 0
    assert s.cancel(((1-m**2/(4*rho**2))/f**2)**2-time.subs(r, q)) == 0
    # Test independently via the radial coefficients of the scalar d'Alembertian.
    assert s.cancel(time.diff(r, 2)+2*time.diff(r)/R) == 0
    assert s.cancel(1-time-R*time.diff(r)) == 0
    assert s.cancel((R**2*time).diff(r)-2*r) == 0
    # Stationary harmonic chart and the initial chart give different quadratic data.
    original = -(1+u/2)**(-4)
    assert s.simplify((original+time).diff(m, 2).subs(m, 0)+r**(-2)) == 0
    for block, coeff in ((rad, -1), (tan, 1)):
        diff = (1+u/2)**4-block
        assert s.simplify(diff.diff(m, 2).subs(m, 0)-coeff/r**2) == 0
    print("static chart: vacuum, harmonicity, induced metric and lapse exact")
    print("initial g-S at order m^2/r^2: time, radial, tangential = -1/2,-1/2,+1/2")


def emitted():
    r, q, m, A = s.symbols("r q m A", positive=True)
    t = s.Symbol("s", real=True)

    def wave(l, value):
        return s.simplify(-value.diff(t, 2)+value.diff(r, 2)
                          +2*value.diff(r)/r-l*(l+1)*value/r**2)

    # Use the 1D d'Alembert integrals independently for l=0 and l=1.
    potential = ((r+t)*s.log(r+t)+(r-t)*s.log(r-t))/(2*r)
    z0 = -m*m*(s.log(r+t)-s.log(r-t))/(8*r)
    z1 = -m*m*potential.diff(r)/4
    assert wave(0, z0) == wave(1, z1) == 0
    assert s.simplify(z1.subs(t, 0)+m*m/(4*r)) == 0
    assert s.simplify(z1.diff(t).subs(t, 0)) == 0
    assert s.simplify(z0.subs(t, 0)) == 0
    assert s.simplify(z0.diff(t).subs(t, 0)+m*m/(4*r**2)) == 0
    # Direct Lie derivative of the flat metric along -zeta, in radial axes.
    components = [2*z0.diff(t), z0.diff(r)-z1.diff(t), -2*z1.diff(r), -2*z1/r]
    for value, coeff in zip(components, (-1, 0, -1, 1)):
        assert s.simplify(value.subs(t, 0)-coeff*m*m/(2*r*r)) == 0
        assert s.simplify(value.diff(t).subs(t, 0)) == 0
    assert s.simplify(components[0].diff(t)+m*m*t/(r*r-t*t)**2) == 0
    # Normalize the third derivatives of metric components by D4=m^2/(r*q^4).
    def front(expr):
        return s.limit(s.cancel(expr.subs(t, r-q)*r*q**4/m**2), q, 0, dir="+")

    jet = [front(a.diff(t, 3)) for a in components]
    assert jet[0] == -s.Rational(3, 2)
    assert [front(a.diff(t, 2, r)) for a in components] == [-a for a in jet]
    flux = sum(-A**(-8)*v*(-A**4*v) for v in jet)
    assert flux.is_positive
    print("flat scalar waves, zero mixed velocity and (443) exact")
    print("third time derivatives / D4 (00,0r,rr,tangent) =", jet,
          "outgoing flux sign positive")


def reset():
    m, r, t = s.symbols("m r s", positive=True)
    x, y, z = coords = s.symbols("x y z")
    b = s.symbols("b0:3")

    def lap(f):
        return sum(f.diff(u, 2) for u in coords)

    dot = sum(u*v for u, v in zip(b, coords))
    for i in range(3):
        quad = 2*coords[i]*dot-b[i]*sum(a*a for a in coords)
        assert s.expand(lap(quad)+2*b[i]) == 0
        assert s.expand(lap(quad+b[i]*sum(a*a for a in coords)/3)) == 0

    def operator(angular, f):
        return -((r+m)**3/(r-m))*f.diff(t, 2)+(
            (r*r-m*m)*f.diff(r)).diff(r)-angular*(angular+1)*f

    assert s.expand(operator(1, r*t)) == 0
    assert s.expand(operator(2, r*r-m*m/3)) == 0
    assert s.expand(operator(2, r*r)) != 0
    rhs = -2*((r+m)**3/(r-m)-r*r)-2*m*m/3
    assert s.cancel(operator(0, -r*r/3-t*t)+rhs) == 0
    assert s.cancel(rhs) != 0
    assert s.cancel(rhs+8*m*r+s.Rational(44, 3)*m**2+16*m**3/(r-m)) == 0
    print("clock and label reset: all l=0,1,2 equations exact")
    print("negative control: both l=0 and l=2 fail without the stationary correction")


def exponents():
    pos = lambda a: max(a, 0)
    power = lambda k: pos(k-F(5, 2))
    trace = lambda k: (power(k)+power(k+1))/2
    assert tuple(trace(k) for k in range(5)) == (0, 0, F(1, 4), 1, 2)
    for k in range(1, 65):
        assert 2*trace(k) <= trace(k+1)+trace(k-1)
    for j in range(61):
        e = pos(j-F(3, 2))
        assert power(j+2)-e <= 1
        assert trace(j+2)-e <= F(3, 2)
        for k in range(2, j+3):
            assert trace(j+2-k)+pos(k-F(7, 2)) <= e
    # Check the lower bound (447) after substitution M=h^3, lambda=M L^2.
    for p in (F(3), F(10, 3), F(4), F(12)):
        assert 3/p-1+(3-2)*2/p+2*3-1-2*3 == 5/p-2 < 0
    # Integrated over one angular cap and over the passage time.
    assert 2+2*(3-2)+3+4*3-2-8*3 == -7
    assert 4+2-16 == -10
    print("sector powers checked through j=60; cap flux powers = h^(-7) L^(-10)")
    print("h=2^-k   lambda/h       1/(h L^4)    M*L/lambda")
    for k in (12, 24, 48, 96):
        h = 2.0**(-k)
        log = 1+k*float(s.log(2))
        print(f"k={k:2d}     {h*h*log**2:.5e}    {1/(h*log**4):.5e}    {1/log:.5e}")


if __name__ == "__main__":
    chart()
    emitted()
    reset()
    exponents()
