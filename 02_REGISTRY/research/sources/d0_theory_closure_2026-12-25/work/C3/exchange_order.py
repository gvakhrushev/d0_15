"""Finite cross-checks of (2042)-(2097), not a proof of the PDE estimates."""

from fractions import Fraction as Q
from itertools import combinations_with_replacement

import sympy as s


def transport():
    # Basis of vectors l, R, N, lbar with g(l,lbar)=-1.
    # T=l/6+lbar, normalized k(T)=-1, g(T,T)=-1/3.
    g = s.Matrix([[0, 0, 0, -1], [0, 1, 0, 0], [0, 0, 1, 0], [-1, 0, 0, 0]])
    l, er, en, lb = (s.eye(4)[:, j] for j in range(4))
    T = l/6+lb
    k = g*l
    assert (T.dot(k), T.dot(g*T)) == (-1, -s.Rational(1, 3))
    conn = (l*er.T+er*lb.T)*s.sqrt(3)/9
    assert conn.T*g+g*conn == s.zeros(4)
    basis = list(combinations_with_replacement(range(4), 2))
    def pair(a, b):
        return (a*b.T+b*a.T)/2
    def coord(h):
        return s.Matrix([h[i, j] for i, j in basis])
    def test(Y, C, sy, sc):
        # Independent ten-component matrix. h now has covariant components.
        def apply(h):
            B = h*l-k*s.trace(g*h)/2
            ec = sc*(2*pair(g*T, B)-g*T.dot(B))
            ey = sy*2*pair(k, h*T)
            return (conn.T*h+h*conn+Y*ey-C*ec)/3
        return s.Matrix.hstack(*[coord(apply(pair(s.eye(4)[:, i], s.eye(4)[:, j])
                                            *(1+(i != j)))) for i, j in basis])
    y, c, v = s.symbols("y c v")
    mat = test(y, c, 1, -1)
    expected = v**2*(v+y/3)**3*(v+2*y/3)*(v+c/3)**3*(v+2*c/3)
    assert s.factor((v*s.eye(10)-mat).det(method='berkowitz')-expected) == 0
    print("10 components:", s.factor((v*s.eye(10)-mat).det(method='berkowitz')))
    for Y, C in [(1, 1), (1, 2), (3, 2)]:
        eq = mat.subs({y: s.Rational(Y, 100), c: s.Rational(C, 100)})
        assert eq.rank() == (eq*eq).rank() == 8
        for sy, sc in [(-1, -1), (1, 1)]:
            bad = test(s.Rational(Y, 100), s.Rational(C, 100), sy, sc)
            assert any((lam*s.eye(10)-bad).rank() < 10
                       for lam in (s.Rational(Y, 300), s.Rational(C, 300)))
    assert test(0, 0, 1, -1).rank() > (test(0, 0, 1, -1)**2).rank()
    print("three amplitude pairs: neutral kernel 2, no Jordan growth there")
    print("each individual sign flip has positive growth, undamped system nilpotent")


def escape():
    r, b, v, p, K, x, xi, t = s.symbols("r b v p K x xi t", positive=True)
    V = (1-2/r)/r**2
    accel = -b**2*s.diff(V, r)/2
    assert s.simplify(v**2+(r-3)*accel-(v**2+b**2*(r-3)**2/r**4)) == 0
    # Regular time tau=t_BL-F, so xi_BL=xi+p*F', p=-xi_tau.
    f, fp, ang = s.symbols('f fp ang')
    ham = -p**2/f+f*(xi+p*fp)**2+ang
    dp = -ham.diff(xi)/ham.diff(p)
    w = f*(xi+p*fp)/p
    trap = {xi: -p*fp}
    assert s.simplify(dp.subs(trap)) == 0
    assert s.simplify((w.diff(xi)+w.diff(p)*dp).subs(trap)-f/p) == 0
    # First Weyl correction to a scalar square, second to a commutator.
    a = s.Function('a')(x, xi)
    q = s.Function('q')(x, xi)
    def op(j, A, B):
        return sum((-1)**k*s.binomial(j, k)*s.diff(A, xi, j-k, x, k)*
                   s.diff(B, x, j-k, xi, k) for k in range(j+1))
    assert op(1, a, a) == 0 and s.expand(op(2, a, q)-op(2, q, a)) == 0
    print("escape identity and transverse derivative f/E OK, Weyl cancellations OK")


def order():
    # Check all admissible high commutators and product splits in a range.
    for n in range(160, 331):
        m = n//2+10
        assert m+70 <= n and 2*(m+1) > n+1
        for nu in (0, 1):
            j = n-1-nu
            assert j+nu == n-1
            assert j+1+nu == n
            if nu:
                assert j+2 == n
            for i in range(1, j+1):
                assert max(i, j-i+2) <= n-nu
                assert min(i, j-i+2) <= m
            assert n-2+2 == n
    a = Q(2, 3)
    for zone, ends in enumerate(((Q(0), a), (a, a), (a, Q(1)))):
        for x in ends:
            e, ep = Q(-5, 2), Q(-3)
            B = (Q(1, 2), Q(3, 2)-x, Q(3, 2)-2*x)[zone]
            assert B+ep <= -2 and B+e-x <= -2
            assert max(Q(1, 2)+x/2-2, 2*x-3, x-2) <= -1
            assert -1+e < ep
    print("orders 160..330: no upper derivative beyond n, all relative losses <= -1")


if __name__ == "__main__":
    transport()
    escape()
    order()
