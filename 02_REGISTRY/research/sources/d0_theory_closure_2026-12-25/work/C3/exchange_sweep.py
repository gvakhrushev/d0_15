"""Local checks for (1367)-(1381). The curves need not be solutions of GR."""

from fractions import Fraction as Q
from itertools import product

import sympy as sp


def tilted_planes():
    # A tilted graph in flat spacetime. The coordinates have lapse L, shift b
    # and nonorthogonal spatial axes C. Coordinate verticals are timelike.
    s = sp.Rational
    c = sp.Matrix([[1, s(1, 4), 0], [0, 1, -s(1, 5)], [s(1, 6), 0, 1]])
    L = s(4, 5)
    axes = (sp.Matrix([1, 0, 0]), sp.Matrix([1, -2, 2])/3, sp.Matrix([4, 0, 3])/5)
    shifts = (sp.zeros(3, 1), sp.Matrix([s(1, 6), s(-1, 7), s(1, 12)]))
    eta = sp.diag(-1, 1, 1, 1)
    total = 0
    for k in (1, 8, 1024, 10**9):
        v = s(k*k+1, 2*k)
        for axis, shift in product(axes, shifts):
            p = axis*s(k*k-1, k*k+1)
            normal = v*sp.Matrix([1, *p])
            assert (normal.T*eta*normal)[0] == -1
            # Compute the graph from orthogonality to the chosen normal.
            vertical = sp.Matrix([L, *(c*shift)])
            space = sp.zeros(1, 3).col_join(c)
            df = -(normal.T*eta*space)/(normal.T*eta*vertical)[0]
            graph = space+vertical*df
            induced = graph.T*eta*graph
            assert normal.T*eta*graph == sp.zeros(1, 3)
            V = graph[1:, :]
            assert induced == V.T*(sp.eye(3)-p*p.T)*V
            assert induced.det()*v**2 == V.det()**2
            assert s(1, 2) < V.det() < 2
            for m in (induced-sp.eye(3)/(16*v*v), 16*sp.eye(3)-induced):
                assert all(m[:j, :j].det() > 0 for j in [1, 2, 3])
            total += 1
        print(f"1375 k={k} v={float(v):.6g} weight for exponent 1/3 = 1,"
              f" for 1/4 = {float(v)**0.25:.6f}")
    print("1375: exact determinant and both quadratic-form bounds on", total, "graphs")


def logarithmic_cost():
    r, a, b = sp.symbols("r a b", positive=True)
    log_profile = sp.log(r/a)/sp.log(b/a)
    linear = (r-a)/(b-a)
    cost = lambda f: sp.simplify(sp.integrate(r*r*sp.diff(f, r)**3, (r, a, b)))
    first = cost(log_profile)
    second = cost(linear)
    assert sp.simplify(first-1/sp.log(b/a)**2) == 0
    assert sp.limit(second, a, 0, dir="+") == sp.Rational(1, 3)
    print("1377: integral / (4*pi), log = 1/log(b/a)^2, linear limit = 1/3")


def window():
    # Triangular short pulses with a quiet middle in every period.
    # Period h^(3/2), pulse width h^4, height h. Total variation diverges.
    for n in (4, 8, 16, 32):
        h = Q(1, n*n)
        period = Q(1, n**3)
        width = h**4
        ell, gap = period/2, period*2
        # Any interval of length 2 periods contains a full period.
        assert period-width >= ell
        assert ell/h**2 == Q(n, 2) and gap/h == Q(2, n)
        speed = 2*h/width
        variation = 2*h/period
        assert speed == 2*n**6 and variation == 2*n
        # A different path sweeps an amplitude h every h^3; it has
        # no quiet interval even of length h^2 on this scale.
        assert h**3 < h**2 < ell
        print(f"1367 h=1/{n*n} ell/h^2={float(ell/h**2):.1f} b/h={float(gap/h):.5f}"
              f" speed={int(speed)} variation={int(variation)}")


def topology():
    # Winding number by the flux of the unit solid angle form,
    # on a sphere centred distance D from the puncture.
    x = sp.Symbol("x")
    for d, r, want in [(0, 1, 1), (1, 2, 1), (2, 1, 0), (7, 3, 0), (3, 7, 1)]:
        val = sp.integrate(r**2*(r+d*x)/(2*(r*r+d*d+2*r*d*x)**sp.Rational(3, 2)),
                           (x, -1, 1))
        assert sp.simplify(val-want) == 0
    print("1381: exact solid angle flux 1 inside, 0 outside (5 spheres)")


if __name__ == "__main__":
    tilted_planes()
    logarithmic_cost()
    window()
    topology()
