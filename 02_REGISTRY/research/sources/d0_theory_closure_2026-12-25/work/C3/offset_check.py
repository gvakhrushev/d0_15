"""Exact point tests of the nonconcentric metric. No LTB or diagonal-metric formulas."""

from functools import lru_cache
from itertools import product

import sympy as sy


def curvature(g, coords, at):
    """Use the 2-jet of g at one event. Invert only after evaluation."""
    ran = range(4)

    def value(expr):
        return expr.xreplace(at)

    @lru_cache(None)
    def d(i, j, k, *other):
        if i > j:
            return d(j, i, k, *other)
        if other and other[0] < k:
            return d(i, j, other[0], k)
        expr = g[i, j].diff(coords[k])
        return value(expr.diff(coords[other[0]]) if other else expr)

    met = g.applyfunc(value)
    inverse = met.inv()

    @lru_cache(None)
    def dinv(i, j, k):
        return -sum(inverse[i, a]*d(a, b, k)*inverse[b, j]
                    for a, b in product(ran, repeat=2))

    def lowered(i, j, k, *l):
        return (d(i, j, k, *l) + d(i, k, j, *l) - d(j, k, i, *l))/2

    @lru_cache(None)
    def gamma(i, j, k):
        return sum(inverse[i, a]*lowered(a, j, k) for a in ran)

    def dg(i, j, k, l):
        return sum(dinv(i, a, l)*lowered(a, j, k) +
                   inverse[i, a]*lowered(a, j, k, l) for a in ran)

    def ric(i, j):
        return sum(dg(k, i, j, k) - dg(k, i, k, j) for k in ran) + sum(
            gamma(k, i, j)*gamma(l, k, l) - gamma(k, i, l)*gamma(l, j, k)
            for k, l in product(ran, repeat=2))

    tensor = sy.Matrix(4, 4, ric)
    return tensor - met*(inverse*tensor).trace()/2, gamma, met


def check(mode, point, speed, control=False):
    t, z, x, y = sy.symbols("t z x y")
    coords = (t, z, x, y)
    at = dict(zip(coords, [sy.Integer(0), *[sy.Rational(r) for r in point]]))
    lam = sy.Rational(2, 9)
    # Only the t-jet at 0 is used. Spatial derivatives of the jet are exact.
    q = sy.Rational(1, 2) if mode == "gap" else z
    a0 = 1 + z**2/5 if mode != "layer" else sy.Rational(6, 5)
    v0 = speed if mode == "layer" else speed + (z - at[z])/7
    a = a0 + t*v0 - t**2*lam/(2*a0**2)
    radius = q*a
    d = 1 - (2*lam/a0 - v0**2)*q**2
    n = sy.Matrix([2*x, 2*y, 1-x**2-y**2])/(1+x**2+y**2)
    b = sy.zeros(3, 1) if mode == "gap" else sy.Matrix([z/7, -z**2/8, z/6])
    dipole = n.dot(b)
    area = radius.diff(z) + radius*dipole
    # n.n=1 and n.n_x=n.n_y=0. Stereographic unit-sphere metric.
    angular = 4*radius**2/(1+x**2+y**2)**2
    g = sy.diag(-1, area**2/d + radius**2*(b.dot(b)-dipole**2), angular, angular)
    if not control:
        for idx in (2, 3):
            g[1, idx] = g[idx, 1] = radius**2*dipole.diff(coords[idx])
    tensor, conn, met = curvature(g, coords, at)
    mass = lam*q**3
    rhs = (2*(mass.diff(z) + 3*mass*dipole)/(radius**2*area)).xreplace(at)
    if d.xreplace(at) <= 0 or area.xreplace(at) <= 0 or rhs < 0:
        raise AssertionError("invalid test point")
    diff = tensor - sy.diag(rhs, 0, 0, 0)
    if control:
        if diff == sy.zeros(4):
            raise AssertionError("control did not detect loss of cross terms")
        print("Omitting angular cross terms: detected, G_tz =", diff[0, 1])
        return
    if diff != sy.zeros(4):
        raise AssertionError(diff)
    for i, j in product((0, 2, 3), repeat=2):
        target = (d/radius).xreplace(at)*met[i, j] if i and j else 0
        if -conn(1, i, j)*area.xreplace(at) != target:
            raise AssertionError((i, j))
    print("%-5s  z=%s  a_t=%s  G_ab 16/16  K_ij 9/9  8*pi*rho=%s" %
          (mode, at[z], speed, rhs))


if __name__ == "__main__":
    for kind, place, rate in [
        ("dust", ("1/2", "1/3", "-1/4"), "0"),
        ("dust", ("3/4", "-2/5", "1"), "-3/4"),
        ("dust", ("3/4", "2/5", "-1"), "3/4"),
        ("layer", ("2/3", "1/4", "2/3"), "1/2"),
        ("gap", ("2/3", "1/4", "2/3"), "-1/2"),
    ]:
        check(kind, place, sy.Rational(rate))
    check("dust", ("1/2", "1/3", "-1/4"), sy.Rational(0), control=True)
