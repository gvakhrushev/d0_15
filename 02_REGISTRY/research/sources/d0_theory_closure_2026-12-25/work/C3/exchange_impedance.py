"""Finite checks for the signed return budget, not a vacuum evolution."""

from fractions import Fraction as Q

import sympy as sp


def boundary_work():
    s, b, d, v, r, u, p = sp.symbols("s b d v r u p", real=True)
    # Work in two components, where the projection is onto the first.
    # u = d_t u_ext, p = d_t^2 P_ext. Incoming component forced by d+v.
    I = sp.Matrix([(v + d) / s, r])
    p0 = I[0] - (1+b)*u
    p1 = I[1] - (1+b)*p
    O = sp.Matrix([p0+(b-1)*u, p1+(b-1)*p])
    work = -s**2*(u*p0 + p*p1 + b*(u**2+p**2))
    assert sp.expand(4*work-s**2*(O.dot(O)-I.dot(I))) == 0
    out = d-v
    defect = 4*work+4*v*d+s**2*r**2-s**2*O.dot(O)+out**2
    assert sp.expand(defect) == 0
    assert sp.expand(defect-s**2*r**2) != 0
    assert sp.expand(defect+8*s**2*b*(u**2+p**2)) != 0
    t = sp.Symbol("t")
    a, grad = [sp.Function(x)(t) for x in ("a", "grad")]
    L = (a*grad).diff(t, 2)-a*grad.diff(t, 2)
    assert sp.expand(L-a.diff(t, 2)*grad-2*a.diff(t)*grad.diff(t)) == 0
    assert sp.expand(L) != 0
    print("3906/3911: flux cancels with surface subtraction and complement, both sign controls caught")


def divergence_and_lift():
    t, x, y, z = sp.symbols("t x y z", real=True, positive=True)
    X = [x, y, z]
    r = sp.sqrt(sum(q*q for q in X))
    u = sp.Function("u")(t, *X)
    U = [q/r*u.diff(t) for q in X]
    T = -sum(q/r*u.diff(q) for q in X)
    div = T.diff(t)+sum(v.diff(q) for v, q in zip(U, X))
    assert sp.simplify(div-2*u.diff(t)/r) == 0
    b, P, dt = sp.symbols("b P dt")
    for e in (-1, 1):
        cur = P + 2*b*dt + (e-b)*dt
        assert sp.expand(cur-P-(e+b)*dt) == 0
        assert sp.expand(cur-2*b*dt-P-(e+b)*dt) != 0
    s, k = sp.symbols("s k", positive=True)
    m = sp.integrate(sp.exp(-2*k*z), (z, 0, sp.oo))
    L2, H1, cost = s**3*m, s*k**2*m, s**2*k
    assert sp.simplify(2*L2/(s*cost)-1/k**2) == 0
    assert sp.simplify(2*s*H1/cost-1) == 0
    assert sp.simplify(4*L2*H1/cost**2-1/k**2) == 0
    print("3917/3921: 3D divergence 2*u_t/r, two normal traces, lifting and endpoint weights")


def gain():
    for j in range(1, 26):
        eta = Q(1, 4*j)
        ip, iq = Q(2, 3)-eta/6, Q(1, 3)-eta/8
        assert Q(1, 2) < ip < Q(2, 3)
        assert ip-Q(1, 3) < iq < Q(1, 3)
        assert 1-ip < (1+eta)/3 and 2-3*iq < 1+eta
    O, K, X = sp.symbols("O K X")
    assert sp.expand(2*O*(O-K)-(O-K)**2-(O**2-K**2)) == 0
    assert sp.expand((O**2-K**2).subs(K, -O)) == 0
    assert sp.expand(X*(O-K)).subs({X: 1, K: -O}) != 0
    count = 0
    for l in (0, 1, 2, 3, 31, 257, 10**8):
        nu = l*(l+1)
        for e in range(-24, 25):
            freq2 = Q(2)**(2*e)
            W2 = 1+freq2+nu
            den = (1+freq2)*(1+nu)
            assert den**2 >= W2 >= 1+nu
            if l >= 10**8:
                assert W2 > 10**16
            count += 1
    print(f"3928/3932: phase control, 25 exponent pairs, {count} exact filter tests, weak square ratio < 1e-8 at l=10^8")


if __name__ == "__main__":
    boundary_work()
    divergence_and_lift()
    gain()
