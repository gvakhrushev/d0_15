"""Exact identities and failure controls for C3, (2756)–(2791)."""
from fractions import Fraction as Q
from itertools import product

import sympy as s


def transport():
    # Moving inner boundary in (2775), independent of the wave current.
    t, v, a, x = s.symbols("t v a x")
    center = v*t + a*t**2/2
    speed = s.diff(center, t)
    # Time-dependent conserved density and flux on a line.
    potential = (1+x+t)**4 + x*t**2 + x**2*t
    rho = s.diff(potential, x)
    flux = -s.diff(potential, t)
    assert s.diff(rho, t) + s.diff(flux, x) == 0
    left, right = center-1, center+1

    def sides(f):
        return s.expand(f.subs(x, right)-f.subs(x, left))

    change = s.diff(sides(potential), t)
    assert s.expand(change+sides(flux-speed*rho)) == 0
    assert s.expand(change+sides(flux+speed*rho)) != 0
    # Actual shifted Schwarzschild metric in the small oscillation test (2763).
    h, j, phase = s.symbols("h j phase", positive=True)
    delta = (1-s.cos(phase))**2
    f = (1+1/(j+1-delta))**2
    df = s.diff(f, phase).subs(phase, s.pi/2)*h**(-s.Rational(3, 4))
    assert s.simplify(df*h**s.Rational(3, 4)-4*(1+1/j)/j**2) == 0
    convective = s.diff(f, phase)+s.diff(delta, phase)*s.diff(f, j)
    assert s.trigsimp(convective) == 0
    print("moving charge flux sign verified. Wrong sign fails. Static speed grows as h^(-3/4), transported speed zero")


def current():
    # Compare direct divergence against (2783), independent polynomial data.
    y = s.Matrix(s.symbols("t x1 x2 x3"))
    t = y[0]
    a0 = s.Matrix([[-4, 1, -2, 1], [1, 3, 1, 0],
                   [-2, 1, 4, -1], [1, 0, -1, 2]])
    a = a0+s.Matrix(4, 4, lambda i, j: sum(
        y[k]*((i+j+2)*(k+1)-i*j) for k in range(4)))
    hessian = s.Matrix(4, 4, lambda i, j: i*j-3*(i+j)+1)
    w = (y.T*hessian*y)[0]/2 + s.Matrix([3, 2, 1, -1]).dot(y)
    X = s.Matrix([1, s.Rational(1, 4)+t+y[2],
                  s.Rational(1, 8)-2*y[2]+t,
                  -s.Rational(1, 5)+y[3]+y[1]+y[0]])
    origin = {k: 0 for k in y}

    def grad(f):
        return s.Matrix([s.diff(f, v) for v in y])

    def div(v):
        return sum(s.diff(f, z) for f, z in zip(v, y))

    p = grad(w)
    d = X.dot(p)
    e = -(a*p)*d+X*p.dot(a*p)/2
    da = sum((a.diff(z)*u for z, u in zip(y, X)), s.zeros(4))
    deformation = div(X)*p.dot(a*p)/2 - p.dot(X.jacobian(y)*a*p)
    rhs = -div(a*p)*d+p.dot(da*p)/2+deformation
    assert div(e).subs(origin) == rhs.subs(origin)
    assert deformation.subs(origin) != 0
    # Check flux across non-coordinate moving walls on independent directions.
    for unit in (s.Matrix([2, 2, -1])/3, s.Matrix([2, -3, 6])/7):
        conormal = s.Matrix([-unit.dot(X[1:, 0]), *unit])
        assert conormal.dot(X) == 0
        assert s.expand(conormal.dot(e)+conormal.dot(a*p)*d) == 0
        wrong = -(a*p)*p[0]+s.eye(4)[:, 0]*p.dot(a*p)/2
        assert s.simplify((conormal.dot(wrong)+conormal.dot(a*p)*p[0]).subs(origin)) != 0
    # Leading matrix of the translated scalar equation and unit determinant.
    P = s.eye(4)
    P[1:, 0] = -X[1:, 0]
    assert P.det() == 1
    q = s.Matrix([3, -1, 2, 7])
    assert s.expand(q.dot(P*a*P.T*q)-(P.T*q).dot(a*(P.T*q))) == 0
    print("wave divergence and two moving normals verified with shift. Frozen multiplier leaves a nonzero square")


def clock():
    # The tangent derivative in (2791) vanishes exactly at rest, not at a shift.
    z = s.symbols("v1:4")
    U = s.Matrix([1, *z])
    zero = dict.fromkeys(z, 0)
    gamma = s.Matrix([[2, 1, 0], [1, 4, 1], [0, 1, 3]])
    g = s.diag(-1, gamma)

    def projected(A):
        v = (A*U)[1:, 0]
        return A[1:, 1:]-v*v.T/U.dot(A*U)

    for a, b, v in product(range(3), range(3), z):
        assert s.diff(projected(g)[a, b], v).subs(zero) == 0
    g[0, 1] = g[1, 0] = s.Rational(1, 4)
    assert s.diff(projected(g)[0, 0], z[0]).subs(zero) != 0
    print("27 clock projection derivatives vanish at rest. Nonzero shift gives a nonzero derivative")


def exponents():
    b, r, ell = Q(3, 2), Q(2), Q(3)
    for k in range(1, 41):
        alpha = Q(1, k)
        beta = 1-alpha/4
        powers = [alpha-b*(1-beta), r-ell+b*beta, alpha+2*b*beta-ell,
                  b*(1+2*beta)-ell, ell-r, 2*r-ell, alpha]
        assert beta > Q(2, 3) and min(powers) > 0
        if k == 2:
            assert beta == Q(7, 8) and min(powers) == Q(1, 8)
            assert alpha+2*b*Q(3, 4)-ell == -Q(1, 4)
    print("40 exponent choices. At speed h^(1/2), transition costs h^(1/8) with beta=7/8, h^(-1/4) with beta=3/4")


if __name__ == "__main__":
    transport()
    current()
    clock()
    exponents()
