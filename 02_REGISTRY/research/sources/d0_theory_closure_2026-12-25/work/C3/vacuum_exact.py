"""Independent exact checks for the local vacuum calculation in C3."""

from functools import lru_cache
from itertools import combinations, product

import sympy as sy


def eq(actual, expected=0):
    difference = sy.factor(sy.cancel(actual-expected))
    if difference != 0:
        raise AssertionError(difference)


def riemann(n, d, inv):
    """Lower all four indices. d(i,j,k,l) denotes spatial derivatives of g_ij."""
    pairs = list(product(range(n), repeat=2))

    @lru_cache(None)
    def connection(i, j, k):
        return (d(i, j, k) + d(i, k, j) - d(j, k, i))/2

    @lru_cache(None)
    def tensor(i, j, k, l):
        second = (d(i, l, j, k)+d(j, k, i, l)-d(i, k, j, l)-d(j, l, i, k))/2
        quadratic = sum(inv[p, q]*(connection(p, i, l)*connection(q, j, k)
                                   - connection(p, i, k)*connection(q, j, l))
                        for p, q in pairs if inv[p, q] != 0)
        return second + quadratic

    return tensor


def schwarzschild():
    t, s, y, ph, m = sy.symbols("t s y phi m", positive=True)
    coords = [t, s, y, ph]  # y=cos(theta)
    f = 1-2*m/s
    g = sy.diag(-f, 1/f, s**2/(1-y*y), s**2*(1-y*y))
    inv = g.inv()

    @lru_cache(None)
    def d(i, j, *axes):
        return g[i, j].diff(*(coords[k] for k in axes))

    tensor = riemann(4, d, inv)
    square = 0
    for inds in product(range(4), repeat=4):
        value = sy.factor(tensor(*inds))
        if value:
            square += value**2 * sy.prod(inv[a, a] for a in inds)
    eq(square, 48*m*m/s**6)
    w = m/s**3
    eq(inv[1, 1]*w.diff(s)**2/(9*w**2)+2*w, 1/s**2)
    print("Schwarzschild: Riemann^2 = 48 m^2/s^6, F_* = 1/s^2")


def local_jet(sites):
    # Use actual BL potentials with rational distances from the test point.
    x = sy.symbols("x0:3")
    origin = {v: sy.S.Zero for v in x}
    psi = sy.S.One
    for point, mass in sites:
        distance2 = sum((v-p)**2 for v, p in zip(x, point))
        psi += sy.Rational(mass)/(2*sy.sqrt(distance2))
    n = 3
    grad = sy.Matrix([psi.diff(v) for v in x])
    hess = sy.hessian(psi, x)
    eq(hess.trace().xreplace(origin))
    # Build the metric g0 + u * g2 with u=t^2. The Ricci tensor and
    # its u-derivative below are computed through the full Riemann tensor.
    ric0_field = -2*hess/psi + (6*grad*grad.T-2*grad.dot(grad)*sy.eye(n))/psi**2
    g0 = psi**4*sy.eye(n)
    g2 = -ric0_field
    g = g0.xreplace(origin)
    c2 = g2.xreplace(origin)
    inv0 = g.inv()
    u = sy.Symbol("u")
    inv = inv0-u*inv0*c2*inv0

    @lru_cache(None)
    def jet(i, j, axes):
        args = [x[k] for k in axes]
        return (g0[i, j].diff(*args).xreplace(origin) +
                u*g2[i, j].diff(*args).xreplace(origin))

    def d(i, j, *axes):
        return jet(min(i, j), max(i, j), tuple(sorted(axes)))

    tensor = riemann(n, d, inv)
    ric = sy.Matrix(n, n, lambda j, l: sy.expand(sum(
        inv[i, k]*tensor(i, j, k, l) for i, k in product(range(n), repeat=2))))
    s = ric.subs(u, 0)
    for z in c2+s:
        eq(z)
    eq((inv0*s).trace())
    # Evaluate the vacuum equation at order t^2; do not use Codazzi to compute g4.
    g4 = -4*ric.diff(u).subs(u, 0)+8*c2*inv0*c2
    op = inv0*s
    for z in inv0*g4 - (14*op**2-2*(op**2).trace()*sy.eye(n)):
        eq(z)
    series = g+u*c2+u*u*g4/24
    count = 0
    for axes in list(combinations(range(n), 2))+[(0, 1, 2)]:
        det = sy.expand(series.extract(axes, axes).det()/g.extract(axes, axes).det())
        j2 = det.coeff(u, 1)
        j4 = 12*det.coeff(u, 2)-3*j2**2
        if len(axes) == 3:
            eq(j2)
            eq(j4, -2*(op**2).trace())
        else:
            k = 3-sum(axes)
            plane = op.extract(axes, axes)
            eq(j2, op[k, k])
            eq(j4, op[k, k]**2 - (plane**2).trace() +
               3*sum(op[k, i]**2 for i in axes))
            count += 1
    print("BL ends=%d: Ricci and g'''' 9/9, area jets %d/3, volume jet 1/1" %
          (len(sites), count))


def cap():
    u = sy.symbols("u", real=True)
    e = sy.Matrix([sy.sqrt(1-u*u), 0, u])
    op = sy.eye(3)-3*e*e.T
    p = sy.expand(op[2, 2]**2 - (op[:2, :2]**2).trace() +
                  3*(op[2, 0]**2+op[2, 1]**2))
    eq(p, -4+33*u**2-27*u**4)
    value = sy.integrate(u**3*p, (u, 0, 1))
    eq(value, sy.Rational(9, 8))
    # For a centred Schwarzschild geodesic sphere m/R^3 = 1 here.
    eq(p.subs(u, 1)/2-3, -2)
    print("Cap: P =", p, " integral 2*pi*int(u^3 P) =", 2*sy.pi*value)


if __name__ == "__main__":
    schwarzschild()
    local_jet([((1, 0, 0), "1/5")])
    local_jet([((1, 0, 0), "1/5"), ((0, 3, 4), "1/9"), ((2, 2, -1), "1/7")])
    cap()
