"""C3 (3172)–(3223). Exact local tests. No discretization of the evolution."""
from itertools import product

import sympy as s


eta = s.diag(-1, 1, 1, 1)
n = s.Matrix([1, 0, 0, 0])


def sym(a):
    return s.Matrix([[a[0], a[1], a[2], a[3]], [a[1], a[4], a[5], a[6]],
                     [a[2], a[5], a[7], a[8]], [a[3], a[6], a[8], a[9]]])


def high(a):
    return sym([-(a[0]+a[1]+a[2]), 0, 0, 0, a[0], a[3], a[4], a[1], a[5], a[2]])


def frechet():
    # Orthogonal axes along B suffice since the formula is spatially invariant.
    b = s.Symbol("b", positive=True)
    lam = 1/(1-b**2)
    B = s.Matrix([0, b, 0, 0])
    e = n+B
    cols = [high(s.eye(6)[:, i]) for i in range(6)]
    T = s.Symbol("t")

    def D(H):
        # Differentiate the actual mass map, before inserting kernel relations.
        G = eta+T*H
        N2 = -(e.T*G*e)[0]
        numerator = N2*G+2*(G*e)*(G*e).T
        k = -s.sqrt(-G.det())*G.inv()[0, 0]
        raw = numerator/(s.sqrt(N2)*k)
        return (raw.diff(T).subs(T, 0)/s.sqrt(1-b**2)).applyfunc(s.cancel)

    def inner(H, S, factor):
        return (H*S).trace()+factor*b*(H[0, 0]*S[0, 1]+S[0, 0]*H[0, 1])

    derivs = list(map(D, cols))
    for H in cols:
        assert H*eta*n-n*(eta*H).trace()/2 == s.zeros(4, 1)
    errors = 0
    for i, j in product(range(6), repeat=2):
        H, Z = cols[i], cols[j]
        R, S = derivs[i], derivs[j]
        err = s.cancel(inner(H, S, 0)-inner(Z, R, 0))
        assert s.cancel(err-lam*b**2*(H[0, 0]*Z[1, 1]-Z[0, 0]*H[1, 1])) == 0
        errors += int(err != 0)
        k = 1/(2+lam*b**2)
        assert s.cancel(inner(H, S, k)-inner(Z, R, k)) == 0
    assert errors > 0
    print("arbitrary shift magnitude: 36 pairs, skew entries before correction",
          errors, "after", 0)


def time_symbol():
    # Direct contraction of the Christoffel variation with two dt covectors.
    d = s.Matrix([1, 0, 0, 0])
    S = s.Matrix([[2, 0, 0, 0], [1, 2, 1, 0], [0, 1, 2, 0], [0, 0, 1, 3]])
    G = S.T*eta*S
    A = G.inv()
    H = sym(s.symbols("X:10"))
    J = range(4)
    def christ(k, a, b):
        return sum(A[k, l]*(d[a]*H[l, b]+d[b]*H[l, a]-d[l]*H[a, b])/2 for l in J)
    R = s.Matrix(4, 4, lambda i, j: sum(
        d[k]*christ(k, i, j)-d[i]*christ(k, k, j) for k in J))
    f = H*A*d-d*(A*H).trace()/2
    assert (2*R+A[0, 0]*H-d*f.T-f*d.T).expand() == s.zeros(4)
    den = s.sqrt(-G.det())
    C = den*A*(R-G*(A*R).trace()/2)*A
    assert C[0, :].expand() == s.zeros(1, 4)
    # Stationary moment gives -V C, followed by a minus from the spatial operator.
    I = -C
    flux = -2*(G*I*G-G*(G*I).trace()/2)/den/(-A[0, 0])
    assert (flux-H-(d*f.T+f*d.T)/(-A[0, 0])).expand() == s.zeros(4)
    for a in range(6):
        Z = S.T*high(s.eye(6)[:, a])*S
        rule = {H[i, j]: Z[i, j] for i, j in product(J, repeat=2)}
        assert f.subs(rule) == s.zeros(4, 1)
        assert flux.subs(rule) == Z
    print("time symbol: 10 directions, C^0nu zero, 6 projected coefficients +1")


def variable_energy():
    # Generic two-component fields and a varying matrix in the two transfers.
    t, x = s.symbols("t x")
    u = s.Matrix([1+x**2+t*x+3*t, t**2+2*x**2-3*x])
    w = s.Matrix([s.integrate(v, t)+x for v in u])
    m = s.Matrix([[2+t**2, t*x], [t*x, 2+x**2]])
    L = s.Matrix([2*x*t**2+1, t*x**3-x])
    B = s.Matrix([w[0].diff(x)**2, w[0].diff(x)*w[1].diff(x)])
    ut, ux = u.diff(t), u.diff(x)
    def dot(p, q, g=m):
        return (p.T*g*q)[0]
    lhs = dot(ut, L.diff(x)+B)
    rhs = (dot(ut, L).diff(x)-(dot(ux, L)-dot(u, B)).diff(t)
           +dot(ux, L.diff(t))-dot(u, B.diff(t)))
    price = -dot(ut, L, m.diff(x))+dot(ux, L, m.diff(t))-dot(u, B, m.diff(t))
    assert s.expand(lhs-rhs-price) == 0
    assert price.subs({x: 1, t: 2}) != 0
    print("variable inner product, both transfers exact. Omitted terms at (1,2)",
          price.subs({x: 1, t: 2}))

    # Reduction of the mixed boundary term at a single point of the sphere.
    c, z, b, p, A, W = s.symbols("c z b p A W")
    taken = -(c+z)*p-b*(c+z)**2
    target = -c*(p+2*b*(c+z)+A+W)
    residual = -z*p-b*z**2+b*c**2+c*(A+W)
    assert s.expand(taken-target-residual) == 0
    assert s.expand(taken-target-residual-b*c*z) != 0
    # Time-dependent inner product at the two endpoints of (3209).
    end = -dot(u, u).diff(t)/2+dot(u, u, m.diff(t))/2
    assert (end+dot(u, ut)).expand() == 0

def flat():
    # At the origin the spherical wave f(t)*sin(q)/q has a regular Taylor jet.
    t, x, y, z, r = s.symbols("t x y z r", real=True)
    q2 = x**2+y**2+z**2
    coords = (t, x, y, z)
    assert s.simplify((s.sin(r)/r).diff(r, 2)+2*(s.sin(r)/r).diff(r)/r
                      +s.sin(r)/r) == 0
    potential = s.sin(t)*(1-q2/6+q2**2/120-q2**3/5040)
    P = s.hessian(potential, coords)
    linear = -P*eta-eta*P
    assert linear[0, 1:] == s.zeros(1, 3)
    origin = {x: 0, y: 0, z: 0}
    for a in coords[1:]:
        assert linear.diff(t, 2).diff(a).subs(origin) == s.zeros(4)
    speed = linear.diff(t, 3).subs(origin)
    assert speed == s.cos(t)*s.diag(2, -s.Rational(2, 3), -s.Rational(2, 3),
                                   -s.Rational(2, 3))
    assert speed*eta*n == n*(eta*speed).trace()/2
    wrong = eta*P
    mixed = -wrong.T*eta-eta*wrong
    assert mixed.diff(t, 2).diff(x).subs(origin)[0, 1] != 0
    for k, duration in [(s.Rational(1, 2), 0), (s.Rational(2, 3), s.Rational(2, 3))]:
        assert duration+2*(1-2*k) == 0
        assert duration-4*k == -2
        print("delta=rho^", k, "time width power", duration,
              "integral grad^2 power 0, integral c^2 power", duration-2*k,
              "peak c power", -k)


if __name__ == "__main__":
    frechet()
    time_symbol()
    variable_energy()
    flat()
