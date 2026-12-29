"""Independent local checks for the finite train of returns (1971)-(2036).

These are symbolic and numerical checks. They do not solve the Einstein system.
"""

from fractions import Fraction as Q
from itertools import product

import mpmath as mp
import sympy as s


def linearized_ricci(h, coords, eps):
    n = len(coords)
    grad = lambda f, i: s.diff(f, coords[i])
    trace = sum(eps[i]*h[i, i] for i in range(n))
    div = [sum(eps[i]*grad(h[i, j], i) for i in range(n)) for j in range(n)]
    def ric(i, j):
        box = sum(eps[k]*grad(grad(h[i, j], k), k) for k in range(n))
        return s.expand((grad(div[j], i)+grad(div[i], j)-box-grad(grad(trace, j), i))/2)
    return s.Matrix(n, n, ric)


def background():
    x, y, z, t = s.symbols("x y z t")
    X = (x, y, z)
    w = (x*x-y*y+3*y*z+x*y*z+3*x**2*y-y**3
         +x**4-6*x*x*z*z+z**4+y*(z**3-3*z*x*x))
    assert s.expand(sum(w.diff(c, 2) for c in X)) == 0
    gamma = 4*w*s.eye(3)
    h0 = linearized_ricci(gamma, X, (1, 1, 1))
    assert (h0+2*s.hessian(w, X)).applyfunc(s.expand) == s.zeros(3)
    g = s.diag(0, gamma-t*t*h0)
    vacuum = linearized_ricci(g, (t,)+X, (-1, 1, 1, 1))
    wrong = linearized_ricci(s.diag(0, gamma+t*t*h0), (t,)+X, (-1, 1, 1, 1))
    assert vacuum == s.zeros(4) and wrong[1:, 1:] == 2*h0 and h0 != s.zeros(3)
    print("linearized 4-Ricci: all 16 zero, opposite sign gives 2 Ric(gamma)")


def cutting():
    t, x = s.symbols("t x")
    U, H, V, a, B = (s.Function(n)(t, x) for n in ("U", "H", "V", "a", "B"))
    L = lambda g: g.diff(t, 2)-(1+x)*g.diff(x, 2)+g.diff(t, x)+g.diff(x)+g
    Qn = lambda g: (B+g)*g.diff(x, 2)+2*g.diff(x)**2+x*g**2
    Fb = s.Function("Fb")(t, x)
    u = a*U
    C = L(u)-a*L(U)
    D = a*Qn(U)-Qn(u)
    z = u-H
    f = -a*Fb+C-L(H)-D-Qn(H)
    F = f-Qn(H+z)+Qn(H)
    assert s.expand(L(z+V)-F-a*(L(U)+Qn(U)+Fb)-L(V)) == 0
    high = s.expand(D).coeff(U.diff(x, 2))
    assert s.simplify(high-a*(1-a)*U) == 0
    print("cut identity OK, nonlinear interface second derivative coefficient a(1-a)U")


def powers():
    d = [Q(-1, 2), Q(-3, 2), Q(-5, 2)]+[Q(-3)]*40
    inf = [Q(-2), Q(-11, 4)]+[Q(-3)]*40
    for j in range(30):
        assert d[j]-1 <= d[j+1]
        # Y of [L,a]U, then linear part of D.
        assert 1+max(-1+d[j+1], -2+d[j]) <= d[j+1]
        assert 1+max(-2+d[j+1], -3+d[j]) <= (d[2] if not j else d[3])
        for i, k in product(range(j+1), repeat=2):
            if i+k != j:
                continue
            # All distributions of the j derivatives on nonlinear factors.
            assert 1+min(inf[i]+d[2+k], d[i]+inf[2+k]) <= d[3]
            assert 1+min(inf[1+i]+d[1+k], d[1+i]+inf[1+k]) <= d[3]
    assert 2*(-Q(5, 2))*-2-3 == 7
    # q times the error of the second derivative integrated in the tube.
    assert Q(-5, 2)+2 < 0 and Q(-5, 3)+1 < 0
    print("collar inequalities j=0..29 OK, physical exponents 7 (error), 3 (full)")


def round_trip():
    mp.mp.dps = 48
    R = mp.mpf(80)
    def impact(a):
        return a/mp.sqrt(1-2/a)
    def phi(a):
        return 4*mp.quad(lambda v: 1/mp.sqrt(2-v*v-2*(3-3*v*v+v**4)/a), [0, 1])
    def I(b):
        return mp.quad(lambda x: b/mp.sqrt(1-b*b*x*x*(1-2*x)), [0, 1/R])
    a0 = mp.findroot(lambda a: phi(a)-2*mp.pi, (3.4, 3.8))
    b0 = impact(a0)
    al = I(b0)
    p = mp.quad(lambda x: (1-b0*b0*x*x*(1-2*x))**(-mp.mpf("1.5")), [0, 1/R])
    q = -mp.diff(phi, a0)/mp.diff(impact, a0)
    expected = sorted([1/p, 1/p-2/(2*p+q), b0*mp.sin(al)**2/mp.sin(2*al)])
    assert min(expected) > 0
    print("R=80, angle", mp.nstr(al, 14), "Hessian eigenvalues",
          *(mp.nstr(x, 14) for x in expected))

    # Independent check: finite differences of total coordinate flight time
    # with the two divergent outer radial times subtracted. No gradient formula.
    def leg(theta):
        b = mp.findroot(lambda b: I(b)-theta, b0)
        def delay(x):
            v = mp.sqrt(1-b*b*x*x*(1-2*x))
            return b*b/(v*(1+v))
        return mp.quad(delay, [0, 1/R])

    def inner(gamma):
        a = mp.findroot(lambda z: phi(z)-2*I(impact(z))+gamma-2*mp.pi, a0)
        def integrand(v):
            u = 1-v*v
            root = mp.sqrt(2-v*v-2*(3-3*v*v+v**4)/a)
            return 4*a*mp.sqrt(1-2/a)/(u*u*(1-2*u/a)*root)
        return mp.quad(integrand, [0, mp.sqrt(1-a/R)])

    def flight(a, b, angle):
        g = mp.acos(mp.cos(a)*mp.cos(b)-mp.sin(a)*mp.sin(b)*mp.cos(angle))
        return leg(a)+leg(b)+inner(g)
    delta = mp.mpf("1e-9")
    v0 = flight(al, al, 0)
    def derivative(i, j, k):
        vp = flight(al+delta*i, al+delta*j, delta*k)
        vm = flight(al-delta*i, al-delta*j, -delta*k)
        assert abs((vp-vm)/(2*delta)) < mp.mpf("1e-12")
        return (vp+vm-2*v0)/(delta*delta*(i*i+j*j+k*k))
    values = sorted(derivative(*p) for p in [(1,1,0), (1,-1,0), (0,0,1)])
    assert max(abs(a-b) for a, b in zip(values, expected)) < mp.mpf("1e-11")
    print("direct optical times: three normal curvatures agree within 1e-11")


if __name__ == "__main__":
    background()
    cutting()
    powers()
    round_trip()
