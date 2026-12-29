"""Exact certificate for the three moments in THREE_MOMENTS_RU.md."""
from fractions import Fraction
from itertools import combinations, product
from math import comb, gcd, lcm, prod

SIGNS = list(product((-1, 1), repeat=3))
IDX = range(8)
DEG = (10, 15, 15)
V = [(j, k, i*j*k) for i, j, k in SIGNS]


def cross(x, y):
    return tuple(x[j]*y[k]-x[k]*y[j] for j, k in ((1, 2), (2, 0), (0, 1)))


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


PAIRS = [(i, j, cross(V[i], V[j]), [r for r in IDX if r not in (i, j)])
         for i, j in combinations(IDX, 2) if any(cross(V[i], V[j]))]
TRIPLES = [(i, j, k, dot(V[k], z)**2, [r for r in ids if r != k])
           for i, j, z, ids in PAIRS for k in ids if k > j and dot(V[k], z)]


def weight(t, x, y):
    r = t*x*y
    return 18+34*(1/x+1/y)+27*t/(x*y)+73*t+347*r-881*r*r+848*r**3


def value(a, b, c, audit=False):
    # Cauchy-Binet after clearing the positive product of all eight R.
    t, x, y = a*a, b*b, c*c
    r = t*x*y
    p = (18+73*t+347*r-881*r*r+848*r**3)*x*y+34*(x+y)+27*t
    R, d = [], []
    for i, j, k in SIGNS:
        u, v, w = 1+i*a, 1+j*b, 1+k*c
        r = u*v*w
        d.append(v*w)
        R.append((512*18+256*73*u+64*347*r-8*881*r**2+848*r**3)*v*w
                 + 1024*(34*(v+w)+27*u))
        if audit:
            assert R[-1] == 512*v*w*weight(u/2, v/2, w/2)
    Y = (c, b, a)
    first = sum(dot(z, Y)**2*d[i]*d[j]*prod(R[r] for r in ids)
                for i, j, z, ids in PAIRS)
    second = sum(z*d[i]*d[j]*d[k]*prod(R[r] for r in ids)
                 for i, j, k, z, ids in TRIPLES)
    if audit:
        assert p == x*y*weight(t, x, y)
        M = [[sum(v[i]*v[j]*q/z for v, q, z in zip(V, d, R))
              for j in range(3)] for i in range(3)]

        def det(A):
            return dot(A[0], cross(A[1], A[2]))

        aug = [[M[i][j]+Y[i]*Y[j] for j in range(3)] for i in range(3)]
        assert (det(aug)-det(M))*prod(R) == first
        assert det(M)*prod(R) == second
    return first-512*p*second-t*x*y*(1-t)*(1-x)*(1-y)


def interpolation_rows(n):
    # (1+u)^n times each Lagrange polynomial at u/(1+u).
    nodes = [(2*k)**2 for k in range(n+1)]
    den = [prod(x-y for y in nodes if y != x) for x in nodes]
    m = lcm(*den)
    result = []
    for x, b in zip(nodes, den):
        a = [m//b]
        for y in nodes:
            if y != x:
                a = [-y*u+(1-y)*v for u, v in zip(a+[0], [0]+a)]
        result.append(a)
    return m, result


def interpolate():
    total = 1
    p = {(i, j, k): value(2*i, 2*j, 2*k)
         for i, j, k in product(*[range(n+1) for n in DEG])}
    for m, n, r in (DEG, DEG[1:]+DEG[:1], DEG[2:]+DEG[:2]):
        scale, rx = interpolation_rows(m)
        total *= scale
        p = {(j, k, l): sum(rx[i][l]*p[i, j, k] for i in range(m+1))
             for j, k, l in product(range(n+1), range(r+1), range(m+1))}
    for point in ((7, 1, 3), (-3, 2, -5), (2, 1, 11)):
        out = sum(v*prod(z**(2*i)*(1-z*z)**(m-i)
                         for i, z, m in zip(e, point, DEG)) for e, v in p.items())
        assert out == value(*point)*total
    g = gcd(*p.values())
    return {e: v//g for e, v in p.items()}


def split(p, j):
    # Coefficients in x^i(1-x)^(D-i). Positive scale factor 2^D.
    D = DEG[j]
    left, right = {}, {}
    m, n = (j+1) % 3, (j+2) % 3
    for b, c in product(range(DEG[m]+1), range(DEG[n]+1)):
        seq = [(a, b, c)[-j:]+(a, b, c)[:-j] for a in range(D+1)]
        coeff = [p[k] for k in seq]
        for r, e in enumerate(seq):
            left[e] = 2**(D-r)*sum(comb(D-i, r-i)*coeff[i] for i in range(r+1))
            right[e] = 2**r*sum(comb(i, r)*coeff[i] for i in range(r, D+1))
    return left, right


def symmetric_test(p):
    # On each diagonal of fixed total degree, outer symmetric pairs
    # dominate inner pairs. Check all partial sums in that order.
    n, m, h = DEG
    assert m == h
    for t in range(n+1):
        for d in range(2*m+1):
            s = 0
            for j in range(max(d-m, 0), d//2+1):
                v = p[t, j, d-j]
                assert v == p[t, d-j, j]
                s += v*(2 if 2*j < d else 1)
                if s < 0:
                    return False
    return True


def certify(p, path=()):
    depth = len(path)
    if min(p.values()) >= 0:
        return 1, depth, 0
    if depth % 3 == 0 and path[1::3] == path[2::3] and symmetric_test(p):
        return 1, depth, 1
    assert depth < 8
    kids = [certify(q, path+(i,)) for i, q in enumerate(split(p, depth % 3))]
    return sum(a for a, _, _ in kids), max(b for _, b, _ in kids), sum(
        c for _, _, c in kids)


def main():
    a, b, c = Fraction(3, 5), Fraction(5, 13), Fraction(8, 17)
    assert value(a, b, c, audit=True) > 0
    assert 881**2 < 4*347*848
    p = interpolate()
    print("degree bounds", DEG, "coefficients", len(p))
    print("boxes, max depth, symmetric boxes", certify(p))
    print("strict interior lower bound: t*x*y*(1-t)*(1-x)*(1-y)")


if __name__ == "__main__":
    main()
