"""Symbolic checks of the identities used in section 7hw.

These identities test the analytic argument. They do not supply a physical
choice of action, scale invariance of its zeros or a continuum error bound.
"""
from functools import lru_cache

import sympy as sp

N = range(4)
ETA = sp.diag(1, -1, -1, -1)
K = sp.Matrix(4, 4, lambda i, j: sp.Symbol(f"k{min(i, j)}{max(i, j)}"))


def check(test, name):
    if not test:
        raise ValueError(name)


def zero(matrix, name):
    check(matrix.applyfunc(sp.expand) == sp.zeros(*matrix.shape), name)


def brinkmann():
    """HW3,7,8. Compute the curvature and two scalar equations from the metric."""
    u, v, x, y, lam, eps = sp.symbols("u v x y lambda epsilon")
    b0, b1, d0, d1 = sp.symbols("b0 b1 d0 d1")
    psi = sp.Matrix([b0*u + d0*u**2/2, b1*u + d1*u**2/2])
    speed = psi.diff(u)
    profile = (eps - lam*speed.dot(speed))*(x**2 + y**2)
    metric = sp.Matrix([[profile, 1, 0, 0], [1, 0, 0, 0],
                        [0, 0, -1, 0], [0, 0, 0, -1]])
    inv = metric.inv()
    coords = (u, v, x, y)

    @lru_cache(maxsize=None)
    def connection(i, j, k):
        return sum(inv[i, r]*(metric[r, j].diff(coords[k])
                              + metric[r, k].diff(coords[j])
                              - metric[j, k].diff(coords[r])) for r in N)/2

    def ricci(i, j):
        return sum(connection(a, i, j).diff(coords[a])
                   - connection(a, i, a).diff(coords[j])
                   + sum(connection(a, a, c)*connection(c, i, j)
                         - connection(a, j, c)*connection(c, i, a)
                         for c in N) for a in N)

    ric = sp.Matrix(4, 4, ricci)
    jac = psi.jacobian(coords)
    stress = 2*jac.T*jac - metric*sp.trace(inv*jac.T*jac)
    zero(ric - metric*sp.trace(inv*ric)/2 + lam*stress
         - sp.diag(2*eps, 0, 0, 0), "HW7 signed residual")
    check(metric.det() == -1, "HW3 volume")
    for field in psi:
        wave = sum((inv[i, j]*field.diff(coords[j])).diff(coords[i])
                   for i in N for j in N)
        check(wave.expand() == 0, "HW8 scalar row")
    t = sp.Symbol("t", positive=True)
    boost = sp.diag(t, 1/t, 1, 1)
    zero(boost.T*metric.subs(u, t*u)*boost
         - metric.subs({u: t*u, x: t*x, y: t*y}), "HW3 boost")
    slopes = [(0, 0, 1, 0), (0, 0, 0, 1), (1, 0, 0, 0),
              (0, 1, 0, 0), (1, 1, 0, 0)]
    rows = [[c, d, a*a, 2*a*b, b*b] for a, b, c, d in slopes]
    check(sp.Matrix(rows).rank() == 5, "HW7 independent probes")


def quadratic_lift():
    """HW9. Prescribe all components in the normal frame."""
    a, lam = sp.symbols("a lambda", nonzero=True)
    hess = sp.trace(ETA*K)*ETA/(6*a) - K/(2*a)
    zero(2*a*(sp.trace(ETA*hess)*ETA - hess) - K, "HW9 metric rows")
    for target in sp.symbols("s0 s1"):
        scalar_hess = -target*ETA/(8*a*lam)
        check(-2*a*lam*sp.trace(ETA*scalar_hess) == target, "HW9 scalar row")


def transverse_symbol():
    """HW13-14. Polynomial identities for general momentum, including null k."""
    k = sp.Matrix(sp.symbols("p:4"))
    k2 = (k.T*ETA*k)[0]
    screen = k2*ETA - k*k.T

    def project(tensor):
        return (screen*ETA*tensor*ETA*screen
                - screen*sp.trace(ETA*screen*ETA*tensor)/3)

    ph = project(K)
    zero(ph*ETA*k, "HW13 transverse")
    check(sp.trace(ETA*ph).expand() == 0, "HW13 trace")
    zero(project(ph) - k2**2*ph, "HW13 scaled projector")
    ell = sp.Matrix([1, 0, 0, 1])
    zero((project(ell*ell.T) - k2**2*ell*ell.T).subs(k[0], k[3]),
         "HW14 entire null hyperplane")
    circle = [(1, 0), (-1, 0), (0, 1), (0, -1),
              (sp.Rational(3, 5), sp.Rational(4, 5))]
    rays = [sp.Matrix([1, c, d]) for c, d in circle]
    cols = [(z*z.T).reshape(9, 1) for z in rays]
    check(sp.Matrix.hstack(*cols).rank() == 5, "HW13 span of null squares")


def trace_control():
    s, alpha, box, grad = sp.symbols("s alpha box grad")
    f = s + alpha*s**4
    fp = f.diff(s)
    trace = 2*s*fp - 4*f + 3*(fp.diff(s)*box + fp.diff(s, 2)*grad)
    expected = s*(-2 + 4*alpha*s**3 + 36*alpha*s*box + 72*alpha*grad)
    check((trace - expected).expand() == 0, "HW15 trace")
    pair = sp.Matrix([[1, 4*s**3], [-s/2, s**4]])
    check(pair.det() == 3*s**4, "HW15 nonprojective correction")


def coframe():
    """HW17. Differentiate the inverse metric at a nondiagonal frame."""
    e = sp.Matrix([[2, 1, 0, 1], [0, 3, 2, 0], [0, 0, 1, 1], [1, 0, 0, 2]])
    check(e.det() > 0, "orientation")
    inv = e.inv()
    m = sp.Symbol("m", positive=True)
    metric = m*e.T*ETA*e/e.det()
    w = sp.Matrix([sp.symbols("w:4")])
    op = metric.inv()*K - sp.trace(metric.inv()*K)*sp.eye(4)/2
    zero(metric*op - op.T*metric, "HW17 symmetric pairing")
    for i in N:
        de = sp.eye(4)[:, i]*w
        dinv = -inv*de*inv
        dgi = (e.det()/m)*(sp.trace(inv*de)*inv*ETA*inv.T
                           + dinv*ETA*inv.T + inv*ETA*dinv.T)
        value = sp.trace(K*dgi)/2
        predicted = -(w*op*inv[:, i])[0]
        check((value - predicted).expand() == 0, f"HW17 volume in row {i}")
        check((value + (w*metric.inv()*K*inv[:, i])[0]).expand() != 0,
              f"HW17 omitted volume should fail in row {i}")


if __name__ == "__main__":
    for test in (brinkmann, quadratic_lift, transverse_symbol, trace_control, coframe):
        test()
        print(test.__name__, "OK")
