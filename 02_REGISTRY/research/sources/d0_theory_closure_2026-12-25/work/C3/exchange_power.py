"""Exact local checks for (2138)-(2238). These are not a PDE solver."""

from fractions import Fraction as Q
from itertools import product
from math import factorial
import sympy as s


def horizon():
    # Integrate on the sphere in a unit normalized eigenspace. Treat the
    # eigenvalue as a free symbol, keeping t, r as actual variables.
    r, t, j, ell = s.symbols("r t j ell")
    u = s.Function("u")(t, r)
    x, y = u.diff(t), u.diff(r)
    f = 1-2/r
    b, A, d, c = 1-f, 2-f, 1/r**2, 3
    z2 = ell*u**2
    P = A*x.diff(t)-2*b*x.diff(r)-f*y.diff(r)+d*ell*u-j*f.diff(r)*y
    E = c*A*x**2/2-A*x*y+(b+c*f/2)*y**2+c*d*z2/2
    F = (A/2-c*b)*x**2+f*y**2/2-c*f*x*y-d*z2/2
    bulk = ((-A.diff(r)/2+c*b.diff(r))*x**2 + (j-s.Rational(1,2))*f.diff(r)*y**2
            + c*(1-j)*f.diff(r)*x*y + d.diff(r)*z2/2)
    err = s.expand((c*x-y)*P-E.diff(t)-F.diff(r)-bulk)
    assert err == 0
    # An inconsistent radial sign must fail for the same fields.
    assert s.expand(err+2*j*f.diff(r)*y*(c*x-y)) != 0
    assert (c*A/2*(b+c*f/2)-A**2/4).subs(r, 2) == 2
    delta = s.factor(((A/2-c*b)*f/2-c**2*f**2/4).subs(r, s.Rational(199,100)))
    assert delta > 0
    print("horizon divergence error", err, "inner radial determinant", delta,
          "reversed sign fails")
    # (2145), (2146). Compare formal derivatives without commuting rotations.
    for m in range(1, 7):
        ywords, zwords, lap = set(), set(), set()
        for a in range(m+1):
            for word in product(range(3), repeat=m-a):
                if a < m:
                    ywords.add((a+1, word))
                for w in range(3):
                    zwords.add((a, (w,)+word))
                    if a:
                        lap.add((a-1, (w, w)+word))
        assert ywords == {item for item in zwords if item[0]}
        assert lap <= zwords
    print("ordered words m=6", len(ywords), len(lap), len(zwords))


def adjoint():
    t, r, b, v, d = s.symbols("t r b v d")
    q = lambda time, rad: time**2+time*rad+3*rad**2+1
    phi = s.integrate(q(t+r-v, v)/2, (v, b, r))
    power = s.expand(2*(phi.diff(t)-phi.diff(r)))
    assert power == -q(t, r) and phi.subs(r, b) == 0
    assert s.expand(phi.diff(r).subs(r, b)-q(t, b)/2) == 0
    # First variation of the shifted radial principal term, including a
    # mixed coefficient. Test a nonstationary off-diagonal metric.
    a, c = t*r+1, t-r
    w = q(t, r)-a-2*c
    g = s.Matrix([[1+d*a, d*c], [d*c, -1+d*w]])
    def defect(sign):
        u = t+r+sign*d*phi
        n = s.Matrix([u.diff(t), u.diff(r)])
        return s.expand((n.T*g*n)[0]).coeff(d, 1)
    assert defect(1) == 0 and s.expand(defect(-1)-2*q(t, r)) == 0
    assert s.expand(defect(0)-q(t, r)) == 0
    print("phase, first coefficient", defect(1), "opposite sign", s.factor(defect(-1)))
    # Check (2194) pointwise before the radial boundary term is discarded.
    A, B = r**3+1, 2*t*r+3
    y, z, cut = t**3+r**2, t*r**2-1, r**5+2
    op = lambda h: A*h.diff(r, 2)+B*h.diff(r)+t*r*h
    flux = z*A*y.diff(r)-(z*A).diff(r)*y+z*B*y
    comm = op(cut*y)-cut*op(y)
    div = (z*A*cut.diff(r)*y).diff(r)
    assert s.expand(z*comm-flux*cut.diff(r)-div) == 0
    assert s.expand(z*comm+flux*cut.diff(r)-div) != 0
    # Moving upper endpoint in (2200). x=r, psi=0 at both ends.
    psi = (r-1)*(2-r)*(r-s.Rational(3,2))
    y = 1+r**2
    z = r**3*t+r*t**2
    integral = lambda h: s.integrate(h, (r, 1, 2))
    lhs = integral(y*s.integrate(z.diff(r, 2), (t, 0, psi)))
    fixed = -integral(y.diff(r)*s.integrate(z.diff(r), (t, 0, psi)))
    edge = -integral(y*psi.diff(r)*z.diff(r).subs(t, psi))
    assert lhs == fixed+edge and edge != 0
    print("commutator flux exact, moving endpoint contribution", edge)
    # The sign in (2214) must cancel the entire commutator, including
    # the principal coefficient differentiated against the cut.
    comm = op(cut*y)-cut*op(y)
    assert s.expand(op((1-cut)*y)+comm-(1-cut)*op(y)) == 0
    assert s.expand(op((1-cut)*y)-comm-(1-cut)*op(y)) != 0


def prices():
    half, th = Q(1,2), Q(1,20)
    gamma = Q(1,1000)
    rc = 1-th
    # Exponents relative to D R_k e', before B^P and C_1 rho.
    phase = Q(3,2)-2+4*th
    true = 1-Q(3,2)+gamma
    flux = half-3*rc/2
    graph = max(th-rc/2, half+th-1+2*th)
    cap = half-rc/2-th
    fixed_time = Q(3,4)-rc/2-th
    assert max(phase, true, flux, graph, cap) == -th/2
    assert graph < -Q(1,4) and flux < -half
    assert cap+th/10 < -th/3
    assert cap+th > 0 and fixed_time == Q(9,40)
    print("incoming exponents (phase, true, flux, graph, other hole)",
          phase, true, flux, graph, cap)
    print("no angular gain", cap+th, "same bound at fixed physical time", fixed_time)
    # R=L^x. The maximum of each convex piecewise affine price on an
    # interval lies at an endpoint. Keep both one-sided prices at M.
    M = Q(2,3)
    places = ((0, half), (M, half), (M, 3*half-M), (M, 3*half-2*M),
              (rc, 3*half-2*rc))
    def price(x,b):
        # Columns of (2208) using Z_1, then (2207) relative to e'.
        z1 = half-half*x+b-3
        z2 = half+x+b-3
        z3 = half+x+b-3
        H = max(3*x-3+max(0,half-Q(15,8)*x), x-3+half)
        return z1, z2, z3, H
    z1, z2, z3, H = [max(col) for col in zip(*(price(x,b) for x,b in places))]
    assert (z1,z2,z3,H) == (-2, -1, -1, -3*th)
    assert 2-3*rc < 0 and half+2-3*rc < 0
    worst = max(half+z1-Q(5,3), half-Q(5,3)-2, z2-Q(13,6),
                half-Q(5,3)-Q(13,6), half-Q(2,3)-2*Q(13,6))
    assert worst == -Q(19,6) and worst+gamma < -3
    assert Q(1,8)-half < -gamma
    assert -half+3*gamma < 0
    print("inner Z norms, JZ and JH relative prices", z1, z2, z3, H)
    print("worst quadratic source before D^2", worst)


def blocks():
    # Test the index with the extra spatial derivative in (2174),(2222).
    count = 0
    for k in range(1, 601):
        p = k+2
        for l in range(1, p+1):
            i, j = max(0,p-l-1), max(0,l-2)
            assert i+j <= k and i <= p-l and j <= l
            count += 1
    # Independently enumerate the normalized factorial bound for all
    # ordered compositions through 14 derivatives.
    def compositions(n):
        if not n:
            yield ()
        for a in range(1,n+1):
            for rest in compositions(n-a):
                yield (a,)+rest
    tests = 0
    for j in range(1,15):
        for parts in compositions(j):
            val = factorial(len(parts))
            for n in parts:
                val *= factorial(n)
            assert val <= factorial(j)
            tests += 1
    print("extra spatial derivative splits", count, "factorial tests", tests)
    # At one fixed m compare the sums of the array powers in (2169).
    # Endpoint cases allow a large block and a small block in either order.
    n, N = 160, 158
    for k in (1, 3, 18, 347):
        for l in (1, k+2):
            v = n+k+1
            for a in range(1, v):
                b = v-a
                for c in {max(0, N+l+1-b), min(a, N+l+1)}:
                    d = N+l+1-c
                    i = (0 if a > v-4 else 1 if b > v-4 else
                         int(d > c) if max(c,d) >= N-2 else int(b > a))
                    cost = max(0,a-n+3*i)+max(0,b-n+3*(1-i))
                    rad = max(0,c-N+3*i)+max(0,d-N+3*(1-i))
                    assert cost <= k and rad <= l+1
    # Excess growth per adjacent derivative is small only because J=B^2.
    for B in (128, 256, 512, 1024):
        J = B*B
        for k in (J//2+1, J):
            assert Q(10*k,J) > 3+1
        assert B**10 < 2**B and B**10 > 2
    print("strip weights, top growth covered, adjacent ratio bounded")


def pairs():
    # Uniform-ball flux kernel. Integrate r^-2 times the cross-sectional
    # solid angle of a ball of radius R at distance d from its center.
    r, d, R, u = s.symbols("r d R u", positive=True)
    cap = s.pi*(R**2-(r-d)**2)/(r*d)
    vol = s.integrate(s.cancel(cap*r**2), (r, d-R, d+R))
    assert s.simplify(vol-4*s.pi*R**3/3) == 0
    # For d>=2 R the time integrated spatial norm squared is bounded by
    # vol/(d-R)^2. Equality scaling for the model retarded signal.
    assert s.simplify(s.integrate((u-1)**2*u**2, (u,0,1))) == s.Rational(1,30)
    # Compare the row sum for a cubic lattice in the max norm to the
    # Euclidean norm. Its exact value bounds the Euclidean sum from above
    # and, divided by sqrt(3), from below.
    for n in (1, 2, 4, 8, 16, 32):
        shell = sum(Q((2*j+1)**3-(2*j-1)**3,j) for j in range(1,n+1))
        direct = sum(Q(1, max(map(abs, p))) for p in product(range(-n,n+1),repeat=3) if any(p))
        assert shell == direct == 12*n*(n+1)+2*sum(Q(1,j) for j in range(1,n+1))
        assert 12*n*n <= shell <= 26*n*n
    print("ball volume", s.factor(vol), "relay exponent", -Q(1,20))
    print("cube max-norm shell sum n=32", shell, "bounds", 12*n*n, 26*n*n)


if __name__ == "__main__":
    horizon()
    adjoint()
    prices()
    blocks()
    pairs()
