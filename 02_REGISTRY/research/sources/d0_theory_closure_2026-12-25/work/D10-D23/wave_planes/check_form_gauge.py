"""Finite identities in FORM_GAUGE_RU, with integer and rational arithmetic."""
from fractions import Fraction as Q
from itertools import combinations, product

AXES = range(3)


def step(x, i, t=1, period=None):
    y = list(x)
    y[i] += t
    if period:
        y[i] %= period
    return tuple(y)


def curl(b, x, i, j, period=None):
    return (b[step(x, i, period=period), j] - b[x, j]
            - b[step(x, j, period=period), i] + b[x, i])


def div(b, x, period=None):
    return sum(b.get((step(x, i, -1, period), i), 0)
               - b.get((x, i), 0) for i in AXES)


def edge(x, i, n):
    return x[i] < n - 1


def square(x, i, j, n):
    return edge(x, i, n) and edge(x, j, n)


def reflection(n):
    # Distinct powers of 32 test a linear identity over every edge.
    # Base 32 exceeds the sum of absolute coefficients in each identity.
    m = 2*n
    cube = list(product(range(n), repeat=3))
    torus = list(product(range(m), repeat=3))
    edges = [(x, i) for x in cube for i in AXES if edge(x, i, n)]
    b = {e: 1 << (5*k) for k, e in enumerate(edges)}

    def fold(x):
        return tuple(min(u, m - 1 - u) for u in x)

    def preimage(x, indices):
        y, sign = fold(x), 1
        for i in indices:
            z = fold(step(x, i, period=m))
            direction = z[i] - y[i]
            if direction == -1:
                y = step(y, i, -1)
            sign *= direction
        return y, sign

    lifted = {}
    for x, i in product(torus, AXES):
        y, s = preimage(x, [i])
        lifted[x, i] = s*b.get((y, i), 0)
    for i in AXES:
        assert sum(lifted[x, i] for x in torus) == 0
    for x in torus:
        assert div(lifted, x, m) == div(b, fold(x))
        for i, j in combinations(AXES, 2):
            y, s = preimage(x, [i, j])
            expected = s*curl(b, y, i, j) if s else 0
            assert curl(lifted, x, i, j, m) == expected
    return len(edges), 3*len(torus)


def matrix(entry):
    return tuple(tuple(entry(i, j) for j in AXES) for i in AXES)


I = matrix(lambda i, j: int(i == j))
ZERO = matrix(lambda i, j: 0)


def add(a, b):
    return matrix(lambda i, j: a[i][j] + b[i][j])


def scale(c, a):
    return matrix(lambda i, j: c*a[i][j])


def sub(a, b):
    return add(a, scale(-1, b))


def mul(a, b):
    return matrix(lambda i, j: sum(a[i][k]*b[k][j] for k in AXES))


def transpose(a):
    return matrix(lambda i, j: a[j][i])


def skew(x):
    a, b, c = x
    return ((0, -c, b), (c, 0, -a), (-b, a, 0))


def cayley(x):
    # Rodrigues formula: (I-x/2)^(-1)(I+x/2) for skew x.
    d = 1 + Q(1, 8)*sum(a*a for row in x for a in row)
    r = add(I, scale(1/d, add(x, scale(Q(1, 2), mul(x, x)))))
    assert mul(sub(I, scale(Q(1, 2), x)), r) == add(I, scale(Q(1, 2), x))
    assert mul(r, transpose(r)) == I
    return r


def links():
    n, h, lam = 3, Q(1, 7), Q(2, 5)
    vertices = list(product(range(n), repeat=3))
    v, o, u = {}, {}, {}
    for x in vertices:
        a, b, c = x
        v[x] = skew((1+a*b+c, 2+b*c+a, 3+c*a+b))
        o[x] = cayley(skew((a-b, b+c+1, 1-c*a)))
        u[x] = skew((a+2*c, b-a, c*b+3))
    A, G, B, W = {}, {}, {}, {}
    for x, i in product(vertices, AXES):
        if not edge(x, i, n):
            continue
        y = step(x, i)
        W[x, i] = sub(v[y], v[x])
        A[x, i] = cayley(scale(lam, W[x, i]))
        G[x, i] = mul(mul(o[x], A[x, i]), transpose(o[y]))
        z = B[x, i] = scale(1/h, sub(G[x, i], I))
        assert add(z, transpose(z)) == scale(-h, mul(z, transpose(z)))
        change = scale(1/h, sub(mul(u[x], G[x, i]), mul(G[x, i], u[y])))
        assert change == add(scale(1/h, sub(u[x], u[y])),
                             sub(mul(u[x], z), mul(z, u[y])))

    def diff(a, x, i, j):
        return sub(a[step(x, i), j], a[x, j])

    def cross(a, x, i, j):
        return sub(mul(a[x, i], a[step(x, i), j]),
                   mul(a[x, j], a[step(x, j), i]))

    count = nonzero = 0
    for x in vertices:
        for i, j in combinations(AXES, 2):
            if not square(x, i, j, n):
                continue
            y = step(step(x, i), j)
            assert diff(W, x, i, j) == diff(W, x, j, i)
            defect = cross(G, x, i, j)
            assert defect == mul(mul(o[x], cross(A, x, i, j)), transpose(o[y]))
            rot = sub(diff(B, x, i, j), diff(B, x, j, i))
            assert scale(1/(h*h), defect) == add(scale(1/h, rot), cross(B, x, i, j))
            count += 1
            nonzero += int(defect != ZERO)
    assert nonzero > 0
    return len(B), count, nonzero


if __name__ == "__main__":
    for n in range(2, 6):
        print("reflection", n, *reflection(n))
    print("links", *links())
