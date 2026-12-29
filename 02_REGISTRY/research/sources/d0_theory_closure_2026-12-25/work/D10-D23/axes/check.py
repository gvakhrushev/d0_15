"""Д18. Точные проверки разностей, исключений и двух моментов."""
from itertools import product
from fractions import Fraction as F

from sympy import Matrix, Poly, eye, symbols, zeros


def chebyshev4(a, b):
    return 8*a**4 - 8*a**2*b**2 + b**4, b**4


def polynomial(u):
    return Poly(u, x, domain="QQ")


def verify_bezout(a, b, wanted):
    p, q, h = a.gcdex(b)
    assert p*a+q*b == h == polynomial(wanted)
    assert a.rem(h).is_zero and b.rem(h).is_zero


def factors(s, d):
    a, b = polynomial(x), polynomial(1)
    u, v = polynomial(s*x+1), polynomial(3*x-s)
    for _ in range(2):
        a, b = chebyshev4(a, b)
        u, v = chebyshev4(u, v)
        yield b*v+d*(a*v+b*u)-3*a*u


def algebra():
    assert F(8, 81)-F(8, 9)+1 == F(17, 81)
    for s, d in product([-1, 1], repeat=2):
        a, _ = factors(s, d)
        assert a.degree() == 8
        for e in [-1, 1]:
            _, b = factors(s, e)
            assert b.degree() == 32
            verify_bezout(a, b, x*(x-s)**2*(x+s) if d == e == 1 else 1)
        verify_bezout(a, a.compose(polynomial(-x)), x*(x-1)*(x+1) if d == 1 else 1)
    print("2 active axes: 8 three-level and 4 conjugation Bezout identities")


def bound():
    # If a single axis survives as the first exception, its order is
    # dyadic. The second axis then has dyadic order on entering as well.
    blocks = []
    for a, b, c, d in product(range(2), range(3), range(2), range(2)):
        if a == 1 and b == 2:
            continue
        blocks.append(a+b+c+d)
    assert max(blocks) == 4
    phases = [[F(1, 4**(j-i+1)) if i <= j else F(0) for i in range(4)]
              for j in range(4)]
    for j, z in enumerate(phases):
        assert z[j] == F(1, 4)
        if j:
            assert [4*u % 1 for u in z] == phases[j-1]
    print("4 consecutive exclusions possible; first regular node at depth <= 4")


def products():
    # Exact indefinite metric compatibility, noncommuting edges.
    H = Matrix.diag(1, -1, -1, -1)
    I = eye(4)
    M = []
    for i in range(7):
        A = I.copy()
        k = 1+i % 3
        A[0, 0] = A[k, k] = F(5, 3)
        A[0, k] = A[k, 0] = F(4, 3)
        assert A.T*H*A == H
        M.append(A)
    assert M[0]*M[1] != M[1]*M[0]
    q = [I]
    for A in M:
        q.append(q[-1]*A)
        assert q[-1].T*H*q[-1] == H
    for n in range(1, len(M)):
        S = M[n]+M[n-1].inv()-2*I
        assert q[n+1]-2*q[n]+q[n-1] == q[n]*S
    for n in range(2, len(M)+1):
        remainder = sum(((n-k)*q[k]*(M[k]+M[k-1].inv()-2*I)
                         for k in range(1, n)), zeros(4))
        assert q[n] == I+n*(M[0]-I)+remainder
    print("7 noncommuting steps: Gram, shifted inverse and telescoping identities")


def moments():
    for i, k in product(range(4), repeat=2):
        r, v = eye(4).col(i), eye(4).col(k)
        terms = [(r, v), (-r, v), (zeros(4, 1), -2*v)]
        assert sum((u for _, u in terms), zeros(4, 1)) == zeros(4, 1)
        assert sum((d*u.T+u*d.T for d, u in terms), zeros(4)) == zeros(4)
    print("16 lists per scale: both moments vanish")


if __name__ == "__main__":
    x = symbols("x")
    algebra()
    bound()
    products()
    moments()
