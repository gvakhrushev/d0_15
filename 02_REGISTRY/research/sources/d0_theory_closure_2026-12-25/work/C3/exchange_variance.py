"""Exact local and finite checks. No vacuum evolution or proof of continuation."""

from fractions import Fraction as F

import sympy as sp


def polynomial():
    t, x = sp.symbols("t x")
    g = x**4*t**2-2*x**3+t**3*x+t**2
    w = g.diff(t)
    A = 2+g
    b = g/7
    normal = w.diff(t)-A*g.diff(x, 2)-2*b*w.diff(x)
    source = normal-A.diff(x)*g.diff(x)-2*b.diff(x)*w
    phi = (1-x*x)**2*(1+x/2)*sp.Rational(15, 16)
    avg = lambda f: sp.integrate(sp.expand(f), (x, -1, 1))
    assert avg(phi) == 1
    G, U = avg(phi*g), avg(phi*w)
    assert sp.expand(G.diff(t)-U) == 0
    A0, b0 = 2+G, G/7
    B = A0*avg(phi.diff(x, 2)*g)
    rem = (avg(phi*source)
           -avg(phi.diff(x)*((A-A0)*g.diff(x)+2*(b-b0)*w+2*b0*(w-U))))
    assert sp.expand(U.diff(t)-B-rem) == 0
    assert sp.expand(U.diff(t)+B-rem) != 0
    assert sp.expand(B.diff(t)-U*avg(phi.diff(x, 2)*g)
                     -A0*avg(phi.diff(x, 2)*(w-U))) == 0
    # The identity behind (4172), including the derivative on the time cutoff.
    chi = (1-t)**2
    terms = (chi*B**2+chi*B*rem+(chi.diff(t)*B+chi*B.diff(t))*U)
    assert sp.expand(terms-(chi*B*U).diff(t)) == 0
    assert sp.integrate(sp.expand(terms), (t, 0, 1)) == 0
    assert sp.integrate(chi.diff(t)*B*U, (t, 0, 1)) != 0
    print("4169-4172: variable symbol, mean acceleration, time cutoff and sign")


def divergence():
    t, x = sp.symbols("t x")
    F01 = 1+t*x**3+2*x*t**2+x**2
    J0, J1 = -F01.diff(x), F01.diff(t)
    X = x-sp.Rational(1, 3)
    cut = (1-x**2)**2
    avg = lambda f: sp.integrate(sp.expand(f), (x, -1, 1))
    assert J0.diff(t)+J1.diff(x) == 0
    moment = avg(cut*X*J0)
    edge = -avg(cut.diff(x)*X*J1)
    assert sp.expand(avg(cut*J1)-moment.diff(t)-edge) == 0 and edge != 0
    f = 1+x*t+t**2
    c = f.subs(x, 0)
    assert sp.expand(avg(cut*(f-c)*J1)-avg(cut*(f-c)*F01).diff(t)
                     +avg(cut*(f-c).diff(t)*F01)) == 0
    assert sp.expand(avg(cut*(f-c)*J0)-avg((cut*(f-c)).diff(x)*F01)) == 0
    assert avg(cut*(f-c)*F01).diff(t) != 0
    print("4178/4180: mixed currents, derivative of frozen coefficient and first moment")


def tensor():
    # Normalize 8*pi to one in the moment algebra. Keep a nonzero shift.
    G = sp.Matrix([[-3, 1, 0, 1], [1, 2, 1, 0], [0, 1, 3, -1], [1, 0, -1, 4]])
    assert G.inv()[0, 0] < 0 and G[0, 0] < 0
    e = sp.eye(4)[:, 0]
    q, lapse2, D = sp.Symbol("q"), -G[0, 0], sp.sqrt(-G.det())
    T = q/lapse2 * (e*e.T)
    assert (-(G*T)[0, 0]-q).expand() == 0
    ric = (G*T*G-G*(G*T).trace()/2)/D
    coef = 2*(G*e*e.T*G+lapse2*G/2)/(D*lapse2)
    assert (2*ric-q*coef).applyfunc(sp.simplify) == sp.zeros(4)
    assert (ric-G*(G.inv()*ric).trace()/2-G*T*G/D).applyfunc(sp.simplify) == sp.zeros(4)
    assert 2*ric != -q*coef and 2*ric != q*lapse2*coef
    # All ten components of the reduced wave identity at principal order.
    l = sp.Matrix([-3, 2, 4, 5])
    C = sp.Matrix(4, 4, lambda i, j: (i+1)*(j+1)+(i+j+2)**2)
    a = G.inv()
    dgamma = [sp.Matrix(4, 4, lambda b, j: sum(
        a[b, k]*(l[i]*C[k, j]+l[j]*C[k, i]-l[k]*C[i, j])/2
        for k in range(4))) for i in range(4)]
    ric0 = sp.Matrix(4, 4, lambda i, j: (l.T*dgamma[i])[j]-l[j]*dgamma[i].trace())
    H = G*sum((dgamma[i]*a[:, i] for i in range(4)), sp.zeros(4, 1))
    assert ric0 == ric0.T
    assert l.dot(a*l)*C == -2*ric0+l*H.T+H*l.T
    assert l.dot(a*l)*C != -2*ric0
    print("4181-4185: nonzero shift, 10 Ricci components, trace reversal and gauge terms")


def clock_and_work():
    t = sp.Symbol("t")
    N = 3+2*t+t**3
    q = 2+t**3-3*t**2
    g00 = -N**2
    # In units 8*pi=1, (4186) gives q'=-A/2+e.
    error = 1-t
    A = -2*(q.diff(t)-error)
    rhs = -(A-q*g00.diff(t)/N**2)/(2*N)+error/N
    assert sp.cancel((q/N).diff(t)-rhs) == 0
    assert sp.cancel((q/N).diff(t)-(A-q*g00.diff(t)/N**2)/(2*N)-error/N) != 0
    # An actual finite sum with a different endpoint at each node.
    total = 0
    for i in range(1, 8):
        end = sp.Rational(i, 8)
        u = i*t+t*t
        cut = (1-t/end)**2
        V = 3+i*t*t
        R = t**2-2*t
        integrated = sp.integrate(cut*u*(V.diff(t)+R), (t, 0, end))
        by_parts = sp.integrate(cut*u*R-(cut*u).diff(t)*V, (t, 0, end))
        assert integrated == by_parts
        assert sp.integrate(cut.diff(t)*u*V, (t, 0, end)) != 0
        total += abs(integrated)
    assert total > 0
    print("4187-4190: 7 distinct prefixes and normalized mass, reversed charge sign rejected")


def exponents():
    cutoff = F(1, 5)
    assert (1-cutoff)/4 == cutoff < F(1, 2)-cutoff
    assert cutoff/2 == F(1, 10)
    # For a fixed physical time, B=h^(-2*e) in (4210) cannot be substituted.
    for P in range(1, 51):
        e = F(1, 8*P+4)
        assert 1-2*e-4*P*e == F(1, 2)
        assert 1-2*F(1, 2)-4*P*F(1, 2) < 0
    delta = F(1, 4)
    assert F(3, 2)-1-delta == delta             # filled balls
    assert F(1, 2)-delta/2 == F(3, 8) > delta  # cutoffs
    assert 2-delta > delta and 2-2*delta > delta
    r = F(4, 13)
    assert r/8 == F(1, 2)-3*r/2 == F(1, 26)
    assert 1-1-delta < 0  # h rather than h^(3/2) loses this specific estimate
    print("4174/4198/4206/4210: powers 1/5, 1/4, 3/8, 1/26 and 50 choices of P")


if __name__ == "__main__":
    polynomial()
    divergence()
    tensor()
    clock_and_work()
    exponents()
