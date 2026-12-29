"""Independent algebra and finite controls for the C3 proper-time argument."""

from fractions import Fraction as Q
from itertools import product
from math import comb
import sympy as s


def density_and_clock():
    # The temporal connection is not (log N)' in the presence of a shift.
    t, x, p = s.symbols("t x p")
    N, B, C = (s.Function(f)(t, x) for f in ("N", "B", "C"))
    g = s.Matrix([[-N*N, B], [B, C]])
    a = g.inv()*s.Matrix([g[0, 0].diff(t)/2, B.diff(t)-g[0, 0].diff(x)/2])
    err = s.factor(N.diff(t)/N-a[0]+B*a[1]/N**2)
    assert err == 0 and s.factor(N.diff(t)/N-a[0]) != 0
    # (2305) at t=0, including D and both lapse factors.
    psi, sig, n, pi = s.symbols("psi sig n pi", nonzero=True)
    f = (n*psi**6)*(16*pi*sig/psi**5)/(16*pi*n*n)
    assert s.cancel(n*f-sig*psi) == 0
    # g = -d tau^2 + gamma with a spatially varying clock.
    a, b, r, G = s.symbols("a b r G", positive=True)
    u = s.Matrix([a, b, 1])
    gamma = s.diag(G, r*r, r*r)
    M = gamma-u*u.T
    g0 = -n*u
    assert (M+g0*g0.T/n**2-gamma).applyfunc(s.expand) == s.zeros(3)
    assert s.factor((M[1:, 1:].trace()-2*r*r)/2) != 0
    print("clock identity error", err, "mass", s.simplify(n*f), "shift omission detected")


def bianchi():
    # Independent Taylor coefficients of g in normal coordinates.
    # Store twice each component to avoid division in the integer test.
    axes, space = range(4), range(1, 4)
    sign = [-1, 1, 1, 1]

    def eps(a, b, c):
        return (a-b)*(b-c)*(c-a)//2

    def sample(seed, a, b, *derivs):
        val = 17*seed
        for j in (*sorted((a, b)), *sorted(derivs)):
            val = (val*val+23*j+7) % 997
        return val-498

    def riem(k, a, b, c, d):
        return (sample(k, a, d, b, c)+sample(k, b, c, a, d)
                -sample(k, a, c, b, d)-sample(k, b, d, a, c))

    n = 0
    flipped = 0
    for seed in range(1, 10):
        for a, b, c, d in product(space, repeat=4):
            def q(i, j):
                return sum(riem(seed, k, i, k, j) for k in space)

            R = ((a == c)*q(b, d)+(b == d)*q(a, c)-(a == d)*q(b, c)-(b == c)*q(a, d))
            tr = sum(q(k, k) for k in space)
            assert 2*riem(seed, a, b, c, d) == (
                2*R-((a == c)*(b == d)-(a == d)*(b == c))*tr)
            n += 1

        def D(i, a, b, c, d):
            return (sample(seed, a, d, b, c, i)+sample(seed, b, c, a, d, i)
                    -sample(seed, a, c, b, d, i)-sample(seed, b, d, a, c, i))

        def Ric(i, a, b):
            return sum(sign[j]*D(i, j, a, j, b) for j in axes)

        def E(i, a, b):
            return D(i, a, 0, b, 0)

        def H(i, a, b):
            return sum(eps(a, c, d)*D(i, c, d, b, 0) for c, d in product(space, repeat=2))//2

        for a, b in product(space, repeat=2):
            def curl(M):
                return sum(eps(a, c, d)*M(c, d, b) for c, d in product(space, repeat=2))
            src = Ric(b, a, 0)-Ric(0, a, b)
            assert E(0, a, b)-curl(H) == src
            assert H(0, a, b)+curl(E) == 0
            flipped += E(0, a, b)+curl(H) != src
    assert flipped > 0
    print("spatial Riemann identities", n, "Bianchi pairs", 81, "reversed curl failures", flipped)
    # Non-orthogonal t, timelike covector of norm squared -1.
    A = s.Matrix([[0, -12, 4], [12, 0, -3], [-4, 3, 0]])
    d = s.sqrt(170)
    M = (d*s.eye(3)).row_join(-A).col_join(A.row_join(d*s.eye(3)))
    assert M == M.T and s.simplify(M.det()) == 170
    assert all(s.simplify(M[:j, :j].det()) > 0 for j in range(1, 7))
    print("tilted time matrix determinant", s.simplify(M.det()), "all leading minors positive")


def stationary_background():
    # (2339) in isotropic z with V=harmonic quadrupole c*(x*x-y*y).
    # Evaluate radial/tangential Hessians on the positive x-axis at m=r/8.
    x, m, c = s.symbols("x m c", positive=True)
    u = 1+m/(2*x)+c*x*x
    n = (1-m/(2*x))/(1+m/(2*x))
    u1, n1 = u.diff(x), n.diff(x)
    u2 = (u.diff(x, 2), -m/(2*x**3)-2*c, -m/(2*x**3))
    n2 = (n.diff(x, 2), n1/x, n1/x)
    assert s.simplify(sum(u2)) == 0
    raw, reduced = [], []
    for j in range(3):
        ric = -2*u2[j]/u+(6*(j == 0)-2)*u1*u1/u**2
        hess = n2[j]-2*(2*(j == 0)-1)*u1*n1/u
        raw.append(ric)
        reduced.append(ric-hess/n)
    reduced.append(n/u**4*(sum(n2)+2*u1*n1/u))
    assert all(s.factor(a.subs(c, 0)) == 0 for a in reduced)
    bad = s.factor(s.limit((x**2*raw[0]).subs(m, x/8), x, 0))
    limits = [s.limit(s.cancel(a.subs(m, x/8)), x, 0) for a in reduced]
    assert bad != 0 and limits[0] != 0 and all(a.is_finite for a in limits)
    print("static Schwarzschild Ricci zero, tidal limit xx", limits[0], "unit lapse x^2 Ricci", bad)


def kernel():
    # Exact spherical average of 1/d, integral along a polar cosine.
    r, b, z, t = s.symbols("r b z t", positive=True)
    d = s.sqrt(r**2+b**2-2*r*b*z)
    antideriv = -d/(2*r*b)
    assert s.simplify(antideriv.diff(z)-1/(2*d)) == 0
    assert s.cancel(((r+b)-(r-b))/(2*r*b)-1/r) == 0  # r>b
    a = s.Function("a")(t-r)
    assert s.expand((a/r).diff(r, 2)-(a.diff(t, 2)/r+2*a.diff(t)/r**2+2*a/r**3)) == 0
    # Endpoint obstruction: a cube of side s/h in each dyadic sector
    # has (s/h)^3 points. On it, d<=3s and the first component >=s.
    for n in (4, 8, 16, 64):
        h = Q(1, 2**(n+3))
        p3, lower = Q(0), Q(0)
        for j in range(2, n+2):
            s0, count = h*2**j, 2**(3*j)
            p3 += h**3*count/s0**3/n
            lower += h**3*count/s0*(s0/(3*s0)**3)
        assert p3 == 1 and lower**3/n == Q(n**2, 27**3)
    print("Newton average and retarded Hessian exact, p=3 lower bound grows as J^(2/3)")
    # Verify binomial count of temporal orders with first order 2.
    values = list(range(2, 82))
    for m in range(80):
        assert values[0] == sum(comb(m, k)*(k+2) for k in range(m+1))
        values = [a+b for a, b in zip(values, values[1:])]
    print("binomial time orders m=0..79, no terms below 2")


def cone():
    # Disjoint balls and concentric shells for (2343), (2344).
    for j in (2, 8, 24, 64):
        h = Q(1, 2**j)
        scales = [h/2**k for k in range(2*j+1)]
        assert scales[-1] == h**3
        first = sum(b/h for b in scales)  # majorizes sum (b/h)^(3/2)
        assert first < 2
        for t in (h**3, h, Q(1, 5), Q(1)):
            integral = sum(b if t <= b else (b*b/t)*(1+t*t/(h*h)) for b in scales)
            assert integral <= 2*h+Q(4, 3)*t
    print("early shells through h=2^-64, sums <2 and <=2h+4t/3 (normalized)")


if __name__ == "__main__":
    density_and_clock()
    bianchi()
    stationary_background()
    kernel()
    cone()
