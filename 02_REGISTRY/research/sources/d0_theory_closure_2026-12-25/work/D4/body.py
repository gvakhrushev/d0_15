"""Д4. Собственная шкала тела, две мерки, компактное решение импульсной связи."""
from fractions import Fraction as Q
from itertools import product
from math import factorial
import sympy as sp
from one_order import hval, decimal

S = 1 << 96


def exp_bounds(x):
    """Integer endpoints for exp(-x)*S. Alternating series then outward squares."""
    if x >= 64:
        return 0, S >> 64
    assert x >= 0
    m = int(x).bit_length()
    t = x/2**m
    assert 0 <= t <= 1
    lo = sum((-t)**i/factorial(i) for i in range(24))
    hi = lo+t**24/factorial(24)
    a, b = lo*S // 1, -(-hi*S // 1)
    for _ in range(m):
        a, b = a*a//S, -(-b*b//S)
    return max(0, a), min(S, b)


def counts(n=2048):
    b = Q(15, 2)
    def endpoints(r):
        if r == 8:
            return 0, 0
        a, z = exp_bounds(hval(0, 4*(r-b))/(8-r))
        return Q(a, S), Q(z, S)

    mid = lambda p: p*p+p**4
    left = b
    pl, pr = endpoints(left)
    assert pl == pr == 1
    l = u = 2*b**3
    for k in range(n):
        right = b+Q(k+1, 2*n)
        ql, qr = endpoints(right)
        l += (right**3-left**3)*mid(ql)
        u += (right**3-left**3)*mid(pr)
        left, pr = right, qr
    results = []
    for bit in (0, 1):
        c = Q(19+bit, 128)
        m0, m1 = c*c*l/4, c*c*u/4
        assert Q(9, 2) < c*c*b**3/2 <= m0 < m1 <= c*c*256 < 7
        assert m1-m0 < Q(1, 1000)
        print('order', bit, 'mass', decimal(m0, digits=8), decimal(m1, True, 8))
        assert 2*m0 > 9 and m1 < 7
        results.append((m0, m1))
    assert results[0][1] < results[1][0]
    print('r=8.25 spacelike outflow for both, leading masses separated')


def slices():
    r = sp.Symbol('r', positive=True)
    v = sp.Function('v')(r)
    a, b = 2*v/r, v.diff(r)+v/r
    assert sp.simplify(a.diff(r)+2*(a-b)/r) == 0
    ham = (a+2*b)**2/2-(a**2+2*b**2)
    assert sp.simplify(ham-4*(r*v*v/2).diff(r)/r**2) == 0
    p, q, d, e, z = sp.symbols('p q d e z')
    P = sp.Matrix([[p, d, e], [d, q, 0], [e, 0, z]])
    A = sp.Symbol('A')
    h = lambda U: sp.trace(U)**2/2-sp.trace(U*U)
    assert sp.expand(h(P+sp.diag(0, A, A))-h(P)-2*A*p) == 0
    print('flat radial constraints and positive collar coefficient: exact')


def six():
    centers = [(0, 0, 0), (1, 0, 0), (0, 1, 0)]
    def Z(x):
        r = sp.Matrix(x)
        return sp.eye(3).row_join(sp.Matrix.hstack(
            *(sp.eye(3)[:, i].cross(r) for i in range(3))))
    for n in (1, 2, 3):
        M = sp.Matrix.vstack(*(Z(p) for p in centers[:n]))
        assert M.rank() == (3, 5, 6)[n-1]
    G = M.T*M
    assert G.det() > 0
    rhs = sp.Matrix([2, -1, 5, 3, -7, 11])
    sol = -G.inv()*rhs/3
    assert -3*G*sol == rhs
    print('centers 1,2,3: ranks 3,5,6; normalized Gram determinant', G.det())


def compact_div():
    # The actual construction on a cube. Compact polynomial bumps with finite
    # regularity stand in for smooth functions only for this algebra test.
    x = sp.symbols('x:3')
    dim = range(3)
    both = list(product(dim, repeat=2))
    def total(p, i):
        return sp.integrate(p, (x[i], -1, 1)).expand()
    def primitive(p, i):
        out = sp.integrate(p, x[i])
        return (out-out.subs(x[i], -1)).expand()
    chi = [sp.Rational(15, 16)*(1-u*u)**2 for u in x]
    def solve(p):
        v = []
        for j in dim:
            q = (chi[j]*total(p, j)).expand()
            v.append(primitive(p-q, j))
            p = q
        assert p == 0
        return v
    def divergence(v):
        return sum(v[i].diff(x[i]) for i in dim).expand()
    psi = sp.prod(chi)
    Y = sp.Matrix(3, 3, lambda i, j: (psi*((i-j)*x[j]+i+j+1)).expand())
    f = [divergence(Y.row(i)) for i in dim]
    U = sp.Matrix([solve(q) for q in f])
    assert U != U.T
    B = {}
    for i, j in both:
        for k, expr in enumerate(solve(U[j, i]-U[i, j])):
            B[i, j, k] = expr
    A = {(i, j, k): (B[i, j, k]-B[j, k, i]+B[k, i, j])/2
         for i, j, k in product(dim, repeat=3)}
    for i, j in both:
        U[i, j] = (U[i, j]+divergence([A[i, j, k] for k in dim])).expand()
    assert U == U.T and [divergence(U.row(i)) for i in dim] == f
    for t, sign in product(x, (-1, 1)):
        assert U.subs(t, sign).is_zero_matrix
    try:
        solve(psi)
    except AssertionError:
        print('compact symmetric correction: divergence, all faces, bad integral rejected')
    else:
        raise RuntimeError('nonzero integral admitted')


if __name__ == '__main__':
    counts()
    slices()
    six()
    compact_div()
