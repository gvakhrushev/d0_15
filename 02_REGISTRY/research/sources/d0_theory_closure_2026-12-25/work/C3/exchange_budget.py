"""C3. Independent balance, scaling and adverse tests for (2470)–(2533)."""

from fractions import Fraction as Q
from itertools import product
import sympy as s


def local_balance():
    t, x, y, z = s.symbols("t x y z")
    space = (x, y, z)
    I = range(3)
    g = s.Function("g")(t, *space)
    u = g.diff(t, 2)
    A = s.Matrix(3, 3, lambda i, j: s.Function(f"a{min(i,j)}{max(i,j)}")(t, *space))
    b = s.Matrix([s.Function(f"b{i}")(t, *space) for i in I])
    grad = lambda q: s.Matrix([q.diff(i) for i in space])
    div = lambda v: sum(v[i].diff(space[i]) for i in I)
    contract = lambda a, q: (a*s.hessian(q, space)).trace()
    P = lambda q: q.diff(t, 2)-contract(A, q)-2*b.dot(grad(q.diff(t)))
    N = P(g)
    D = (N.diff(t, 2)+contract(A.diff(t, 2), g)+2*contract(A.diff(t), g.diff(t))
         + 2*b.diff(t, 2).dot(grad(g.diff(t)))+4*b.diff(t).dot(grad(u)))
    assert s.expand(P(u)-D) == 0
    assert s.expand(P(u)-D+2*b.diff(t).dot(grad(u))) != 0

    v, G = u.diff(t), grad(u)
    e = (v*v+G.dot(A*G)+u*u)/2
    flow = -v*A*G-b*v*v
    work = (v*(D+u)+G.dot(A.diff(t)*G)/2-v*sum(div(A[:, j])*G[j] for j in I)
            - div(b)*v*v)
    residual = s.expand(e.diff(t)+div(flow)-work)
    assert residual == 0
    assert s.expand(residual+2*div(b*v*v)) != 0
    assert s.expand(residual-div(b)*v*v) != 0
    print("general 3D commutator and signed local balance residuals = 0.",
          "Three changes to mixed terms detected")


def sides():
    # A single radial field in an annulus, omit common factor 4 pi.
    r, t = s.symbols("r t")
    u = t+t*t+2*r*r*t
    E = (u.diff(t)**2+u.diff(r)**2+u*u)/2
    J = -u.diff(t)*u.diff(r)
    W = u.diff(t)*(u.diff(t, 2)-u.diff(r, 2)-2*u.diff(r)/r+u)
    m, d = s.Rational(1, 2), s.Rational(5, 4)
    change = s.integrate((E.subs(t, 1)-E.subs(t, 0))*r*r, (r, m, d))
    flow = lambda p: s.integrate(J.subs(r, p)*p*p, (t, 0, 1))
    bulk = s.integrate(W*r*r, (r, m, d), (t, 0, 1))
    assert change+flow(d) == flow(m)+bulk
    assert flow(m) != 0 and flow(d) != 0 and change != 0
    print("radial balance without 4pi. Delta =", change, "outer =", flow(d),
          "inner =", flow(m), "bulk =", bulk)


def weights():
    # Green kernel sums on quasi-dyadic shells (ratio 16), including
    # the case with the largest admissible distributed source.
    tests = 0
    for n in range(1, 49):
        a = Q(1, 16**n)
        omega = Q(1, 2**n)
        H = kernel = raw = Q(0)
        for j in range(n+1):
            r = a*16**j
            k = Q(1, 16**j)+Q(1, 2**j)
            w = Q(1, 8**j)+Q(1, 2**j)
            H += r*(omega+k*Q(1, 4**(n-j))+w*w)
            kernel += r*r*k
            raw += r*Q(1, 16**j)
            assert H <= 10*(a+r*Q(1, 2**j))
            assert kernel <= 2*r*r*k
            assert raw/a == j+1
            tests += 1
    print("shell checks", tests, "uncorrected logarithmic test factor", raw/a)


def scaling():
    # b=2^(-2n). A single large W_i saturates the l2 condition.
    for n in range(1, 20):
        b = Q(1, 4**n)
        m, area, invroot = b**3, b*b, 2**n
        count, heavy = 1/m, 8**n
        for W, number in ((Q(1), count), (heavy, 1)):
            first = invroot*W*area
            omega = m*W
            second = heavy*omega
            assert number*first**2 == 1
            assert number*second**6 <= 1
            assert omega*invroot <= b
        # H^2 for the first unknown alone cannot pay the exponent 6
        # for the velocity error at the thin end.
        assert count*(heavy*area)**6 == 1
        assert (heavy**2*area)**6 > 1
    print("slice L2 and L6 sums: diffuse and single-node concentration both pass")


def early():
    # Integrate W^3 exactly in physical units, retaining the logarithm.
    # Test the bound using log(x)<=x-1 when h>=R ell.
    tested = 0
    for k, p in product(range(2, 36), range(1, 16)):
        h, R = Q(1, 2**k), Q(2**p)
        ell = h**3
        m = R*ell
        if m > h:
            continue
        price = ((h**4-m**4)/(4*ell)+3*(h*h-m*m)/2
                 + 3*ell*(h/m-1)+ell*ell*(1/m**2-1/h**2)/2
                 + (h-m)+ell*(1/m-1/h))
        assert 0 <= price <= 6*(h+1/R)
        tested += 1
    print("early work integral upper bound", tested, "cases")


if __name__ == "__main__":
    local_balance()
    sides()
    weights()
    scaling()
    early()
