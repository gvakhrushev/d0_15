"""Exact checks for one-sided second differences and signed work."""

from fractions import Fraction as Q

import sympy as sp


def initial_crossing():
    t, x, z, u, a, p = sp.symbols("t x z u a p")
    f = z+t*x+t**2*u/2+t**3*p
    gap = sp.Symbol("h", positive=True)
    delta = lambda F, r: F-F.subs(t, t-r)
    diff = lambda F, r: delta(delta(F, r), r)
    assert sp.expand(2*delta(f, gap/2)-delta(f, gap)-diff(f, gap/2)) == 0
    v, w = sp.symbols("v w")
    avg = sp.integrate(f.diff(t, 2).subs(t, t-v-w), (v, 0, gap), (w, 0, gap))
    assert sp.expand(diff(f, gap)-avg) == 0
    jet = z+t**2*u/2
    assert sp.simplify(diff(jet, gap).subs(t, 0)-gap**2*u) == 0
    assert sp.simplify(diff(jet.diff(t), gap).subs(t, 0)) == 0
    # The negative continuation of the spatial flux is constant.
    assert diff(a*z, gap) == 0
    assert sp.simplify((diff(a*z, gap)-a*diff(jet, gap)).subs(t, 0)
                       + a*gap**2*u) == 0
    # Exact triangular weights on the three positions of a step across launch.
    for r in (Q(1, 2), Q(1, 8), Q(1, 64)):
        for n in range(25):
            T = n*r/8
            y = lambda s: max(s, Q(0))**3
            L = y(T)-2*y(T-r)+y(T-2*r)
            # Integral of 6*(T-v-w)_+ in the step square, split by v+w.
            X = sp.Symbol("X")
            hi, hi2 = min(r, T), min(2*r, T)
            integral = sp.integrate(6*(T-X)*X, (X, 0, hi))
            if hi2 > r:
                integral += sp.integrate(6*(T-X)*(2*r-X), (X, r, hi2))
            assert L == integral
    print("4055/4061/4088: initial correction, halving and 75 one-sided cubic tests")


def commutator():
    a, b, c, x, y, z = sp.symbols("a b c x y z")
    L = a*x-2*b*y+c*z-a*(x-2*y+z)
    cross = (a-b)*(y-z)
    assert sp.expand(L-(a-2*b+c)*z-2*cross) == 0
    assert sp.expand(L-(a-2*b+c)*z-cross) != 0
    assert sp.expand(L-(a-2*b+c)*z-2*(a-b)*(x-y)) != 0
    print("4073: exact product on 3 samples, both wrong coefficients and offsets detected")


def energy():
    t, x, y = sp.symbols("t x y")
    d = (x, y)
    q = 1+t**3*x+y*t**2+t*x*y+x**3*y
    v = q.diff(t)
    g = sp.Matrix([q.diff(j) for j in d])
    a = sp.Matrix([[3+y*t, t*x], [t*x, 4+x**2-t]])
    b = sp.Matrix([x*y+t, y*t-x])
    L = sp.Matrix([x*t**2+y, t**2*x+y**2])
    flow = a*g+2*b*v+L
    div = lambda U: sum(U[i].diff(d[i]) for i in range(2))
    source = v.diff(t)-div(flow)
    e = (v**2+q**2+g.dot(a*g))/2
    J = -v*flow+b*v**2
    lhs = (e+g.dot(L)).diff(t)+div(J)
    rhs = (v*(q+source)+g.dot(a.diff(t)*g)/2+div(b)*v**2+g.dot(L.diff(t)))
    assert sp.expand(lhs-rhs) == 0
    assert sp.expand(lhs-rhs+2*div(b)*v**2) != 0
    assert sp.expand(lhs-rhs-g.dot(L).diff(t)) != 0
    n = sp.Matrix([Q(3, 5), Q(4, 5)])
    I = n.dot(flow)+(1-n.dot(b))*v
    O = n.dot(flow)+(-1-n.dot(b))*v
    assert sp.expand(4*n.dot(J)-O**2+I**2) == 0
    assert sp.expand(4*n.dot(J)-(O+2*n.dot(b)*v)**2+(I+2*n.dot(b)*v)**2) != 0
    G = 1+t*y
    k = t+x*y
    u = v.diff(t)
    assert sp.expand(G*u*k-(G*v*k).diff(t)+G.diff(t)*v*k+G*v*k.diff(t)) == 0
    print("4078/4086: anisotropic energy, signed flux and both endpoint terms")


def powers():
    for i in range(1, 50):
        alpha = Q(1, 2)+Q(i, 100)
        P = 2+2*alpha
        m = (3+P)/2
        beta = 1-3/m
        gamma = (1-alpha)/2
        assert 3 < m < P < 4 and P/2 == 1+alpha
        assert 2-3/m == 1+beta and 0 < beta < Q(1, 4)
        assert (1+beta)/(3+2*beta) > beta
        assert 2*(gamma+alpha-1) < 0 < 2*gamma
        assert 2-2*alpha > 0
    beta = 1-Q(3, 1)/Q(15, 4)
    assert beta/(3+2*beta) == Q(1, 17) and (1+beta)/(3+2*beta) == Q(6, 17)
    print("4066/4087/4093: 49 exponent choices, 1/17 and 6/17 at m=15/4")


def pulse():
    # Exact mean signed response to the fundamental shear on a plane.
    # For a 4*N period, dyadic shift N gives a right angle.
    # The second difference multiplies amplitude by |1-i|^2.
    alpha = Q(3, 4)
    gamma = Q(1, 8)
    for j in (0, 1, 4, 8):
        N = 2**(8*j)
        root = 2**(2*j)
        assert root**4 == N and 2*gamma == Q(1, 4) == -2*(gamma+alpha-1)
        c = sp.pi/2
        lam = c*N
        p = 4-sp.Rational(gamma.numerator, gamma.denominator)
        old = sp.simplify(4*lam**(8-2*p)/(4*c**(8-2*p)))
        shift = (1-sp.I)**2*(1+sp.I)**2
        new = sp.simplify(4*lam**(4-2*p)*shift*N**sp.Rational(7, 2)/(4*c**(4-2*p)))
        assert old == 4**j and new == Q(4, 4**j)
    assert sp.expand((1-sp.I)**2*(1+sp.I)**2) == 4
    print("4026 vs 4056: normalized old/new fundamental powers at N=2^64: 65536 and 1/16384")


if __name__ == "__main__":
    initial_crossing()
    commutator()
    energy()
    powers()
    pulse()
