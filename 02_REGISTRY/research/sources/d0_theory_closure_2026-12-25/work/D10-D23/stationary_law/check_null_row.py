"""Exact controls for NULL_ROW_RU.md. Uses only the standard library."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import prod


def cross(x, y):
    return tuple(x[j]*y[k]-x[k]*y[j] for j, k in ((1, 2), (2, 0), (0, 1)))


def dot(x, y):
    return sum(u*v for u, v in zip(x, y))


def y3(B, a, r):
    # Omega^{12}=a_0, Omega^{20}=a_1, Omega^{01}=a_2.
    Omega = ((0, a[2], -a[1]), (-a[2], 0, a[0]), (a[1], -a[0], 0))
    return sum(r[i]*dot(Omega[i], B[i]) for i in range(3))


def matrix(h):
    return ((0, h[2], h[1]), (h[2], 0, h[0]), (h[1], h[0], 0))


def distinct():
    signs = list(product((-1, 1), repeat=3))
    lines = [e for e in signs if e[0] == 1]
    for u, v in combinations(lines, 2):
        n = cross(u, v)
        assert sorted(map(abs, n)) == [0, 2, 2]
        assert [w for w in lines if not dot(n, w)] == [u, v]

    c = (Q(3, 5), Q(5, 13), Q(8, 17))
    t = (Q(4, 5), -Q(12, 13), Q(15, 17))
    assert all(x*x+y*y == 1 for x, y in zip(c, t))
    # First test the row directly, then let it vanish on all eight children.
    for h in ((2, -3, 5), tuple(x/y for x, y in zip(c, t))):
        p = tuple(b*y for b, y in zip(h, t))
        B = matrix(h)
        count = 0
        for e in signs:
            s = tuple(i*y for i, y in zip(e, t))
            r = tuple(i*x for i, x in zip(e, c))
            lhs = y3(B, s, r)
            assert lhs == prod(e)*dot(cross(c, e), p)
            count += int(lhs == 0)
        assert count == (0 if h[0] == 2 else 8)

    def tangent(e):
        return tuple(i*y/(1+i*x) for i, x, y in zip(e, c, t))

    # Force one exceptional child and exclude a second one.
    for e in signs:
        matches = [w for w in signs if len(set(
            a/b for a, b in zip(tangent(w), tangent(e)))) == 1]
        assert matches == [e]
    print("distinct cosines: four sign lines, y3, unique exceptional child")


def equal():
    b, c = Q(3, 5), Q(5, 13)
    t, u = Q(4, 5), Q(12, 13)
    x, y = b*b, c*c
    for delta, diag in product((-1, 1), (0, -1)):
        # B=beta beta^t-A for beta=(1,1,delta), A=diag(1,1-diag,1).
        B = ((0, 1, delta), (1, diag, delta), (delta, delta, 0))
        a = (2*b*t, 2*c*u, delta*2*c*u)
        assert y3(B, a, (2*x-1, 2*y-1, 2*y-1)) == 0
        children = []
        for i, j in product((-1, 1), repeat=2):
            tau = (1+i*b+j*c+i*j*b/c)/2
            aq = (i*t*tau, j*u*tau, j*delta*u*tau)
            r = (i*b, j*c, j*c)
            assert y3(B, aq, r) == 0
            children.append((tau, aq, r))
        assert sum(tau for tau, _, _ in children) == 2
        assert all(sum(v[j] for _, v, _ in children) == a[j] for j in range(3))
        for j in range(3):
            D = tuple(a[k]-sum(r[j]*v[k] for _, v, r in children)
                      for k in range(3))
            assert cross(D, B[j]) == (0, 0, 0)
            assert any(D) == (j == 0)
        diff = sum(v[0]**2+v[1]**2 for _, v, _ in children)-a[0]**2-a[1]**2
        assert diff == (2-x-y)*(x+y)*(1-y)/y+2*(x-y)**2
    print("equal cosines: both signs, both diagonal cases, exact growth")


if __name__ == "__main__":
    distinct()
    equal()
