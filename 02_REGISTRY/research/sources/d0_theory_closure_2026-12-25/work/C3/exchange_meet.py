"""Checks for (1722)-(1774). These are not simulations of the Cauchy problem."""

from fractions import Fraction as F
import sympy as s


def zero(expr):
    expr = s.cancel(s.expand(expr))
    if expr != 0:
        raise AssertionError(expr)


def radial_reversal():
    q, r, upper, y, t = s.symbols("q r R y t", positive=True)
    for p in (2, 3):
        source = sum(q**j * r**(p-1-j) for j in range(6))
        primitive = 0
        for j in range(4):
            jet = s.diff(source, q, j).subs({q: 0, r: y})
            initial = 1 if j <= p else upper
            primitive += q**j / s.factorial(j) * s.integrate(jet, (y, initial, r))
        fourth = s.diff(source, q, 4).subs({q: t, r: y})
        tail = s.integrate(fourth, (y, r, upper))
        primitive -= s.integrate((q-t)**3 * tail / 6, (t, 0, q))
        zero(s.diff(primitive, r) - source)
        jet4 = s.diff(primitive, q, 4).subs({q: 0, upper: 2*r})
        scaled = s.simplify(r**(4-p)*jet4)
        wrong = s.integrate(fourth.subs(t, 0), (y, 1, r))
        bad = s.limit(wrong, r, s.oo)
        assert scaled == {2: -9, 3: -12}[p]
        assert bad == {2: 12, 3: 24}[p]
        print("p", p, "scaled jet 4", scaled, "lower-limit jet 4 at infinity", bad)
    # (1728) on a Jordan block with zero eigenvalue.
    j = s.Matrix([[0, 1, 0], [0, 0, 1], [0, 0, 0]])
    m = s.log(r/y)
    prop = y/r * (s.eye(3) - m*j + m**2*j*j/2)
    for v in r*prop.diff(r)+(s.eye(3)+j)*prop:
        zero(v)


def cone():
    # z=cos(theta), g=-dt^2+dr^2+a(r)^2 dOmega^2. Past cone t=-r.
    t, r, z = s.symbols("t r z")
    for k in (0, F(1, 9)):
        a = r + k*r**3
        app = s.diff(a, r, 2)
        w = 2+2*t+r**2+a*z*(1+t*t)+a**2*(3*z*z-1)
        angular = s.diff((1-z*z)*s.diff(w, z), z)
        # Independent evaluation of Box via divergence form.
        wave = (-s.diff(w, t, 2)
                + (s.diff(a*a*s.diff(w, r), r)+angular)/a**2)
        lower = 1+z/4
        b = -s.diff(w, t)-s.diff(w, r)

        def at_edge(v):
            return s.cancel(v.subs(t, -r).subs(r, lower))

        def on_cone(v):
            return s.integrate(s.cancel(v.subs(t, -r)), (r, 0, lower))

        def average(v):
            return s.integrate(s.cancel(v), (z, -1, 1))/2

        lhs = average(on_cone(a*wave))
        edge = average(at_edge(-a*b + s.diff(a, r)*w))
        vertex = w.subs({r: 0, t: 0})
        extra = -average(at_edge((1-z*z)*s.diff(w, z)/a)*s.diff(lower, z))
        bulk = -average(on_cone(app*w))
        zero(lhs-edge+vertex-extra-bulk)
        assert extra != 0 and (bulk == 0) == (k == 0)
        print("cone k", k, "vertex", vertex, "angular edge", extra, "bulk", bulk)


def clocks():
    h, x, t = s.symbols("h x t")
    # The spatial coordinate x is in spacing units. C^1 data with lambda'=O(h).
    lam = 2+h*x+2*h**2*x**2
    n = 1/lam
    v = s.cancel(n*s.diff(n, x)/lam**2)
    old_x, old_t = x+t**2*v/2, n*t
    jac = s.Matrix([old_t, old_x]).jacobian([t, x])
    g = jac.T*s.diag(-1, lam.subs(x, old_x)**2)*jac
    err = g-s.diag(-n**2, lam**2)
    for u in err:
        zero(u.subs(t, 0))
        zero(s.diff(u, t).subs(t, 0))
        zero(u.subs(h, 0))
        zero(s.diff(u, h).subs(h, 0))
    wrong = -n*t*s.diff(n, x)
    assert s.diff(wrong, h).subs(h, 0) == t/8
    print("clock jets exact, missed mixed term without spatial change", t/8)


def margins():
    # (1756), (1763), (1765), for a family of rational tolerances.
    for j in range(2, 101):
        d = F(1, j)
        b = d/2000
        assert 12*b+(1+d/32)*(1-d/3) < 1-d/8
        assert 16*b+1-d/8 < 1-d/32
        assert 1-d < 1-d/2 < 1-2*d/5 < 1-d/3
        if j > 2:
            tau = F(3, 4)-d/2
            arrival = (tau-F(1, 2))/2 + F(1, 2)
            assert arrival < tau < 1-d
    print("time margins: 99 cases, two arrivals: 98 cases")


if __name__ == "__main__":
    radial_reversal()
    cone()
    clocks()
    margins()
