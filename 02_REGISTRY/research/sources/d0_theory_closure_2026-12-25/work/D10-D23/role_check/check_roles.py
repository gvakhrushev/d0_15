"""Finite checks on the original signed names and on a cyclic algebra of words."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product


def rank(rows):
    matrix = [list(map(Q, row)) for row in rows]
    r = 0
    for j in range(len(matrix[0])):
        pivot = next((i for i in range(r, len(matrix)) if matrix[i][j]), None)
        if pivot is None:
            continue
        matrix[r], matrix[pivot] = matrix[pivot], matrix[r]
        for i in range(r+1, len(matrix)):
            k = matrix[i][j]/matrix[r][j]
            if k:
                matrix[i] = [u-k*v for u, v in zip(matrix[i], matrix[r])]
        r += 1
    return r


def signed(name, sides=2, signs=(-1, -1), bit=1):
    axes = [(1, *v) for v in product(range(sides), range(2), range(bit))]
    one = axes[0]

    def neg(x):
        return (-x[0], *x[1:])

    def mul(x, y):
        p, i, j, u = x
        q, k, l, v = y
        if sides == 2:
            s, t = signs
            return (p*q*(-1)**(j*k)*s**(i*k)*t**(j*l), i ^ k, j ^ l, u ^ v)
        return (p*q, (i+(-1)**j*k) % sides, j ^ l, u ^ v)

    names = axes + list(map(neg, axes))
    inv = {x: next(y for y in names if mul(x, y) == one) for x in names}
    assert all(mul(mul(x, y), z) == mul(x, mul(y, z))
               for x, y, z in product(axes, repeat=3))
    assert all(mul(inv[x], x) == one for x in names)

    def ell(x):
        return (x == one)-(x == neg(one))

    def B(x, y):
        return ell(mul(x, y))

    t = (1, 1, 0, 0)
    y = (1, 0, 1, 0)
    a = inv[mul(t, y)] if sides == 2 else y
    b = inv[mul(a, t)]
    g = mul(mul(a, t), inv[mul(t, a)])

    def D(x, y):
        return B(mul(a, x), y)-B(mul(a, y), x)

    assert rank([[B(x, y) for y in axes] for x in axes]) == len(axes)
    count = rank([[D(x, y) for y in axes] for x in axes])
    orbit = [one]
    while mul(g, orbit[-1]) != one:
        orbit.append(mul(g, orbit[-1]))
    weight = 1-Q(sum(map(ell, orbit)), len(orbit))
    if count == 2:
        assert len(axes)*weight == 4
        assert len(axes) == (4 if g == neg(one) else {3: 6, 2: 8}[len(orbit)])
    print(f"{name:9} axes={len(axes)}  rank={count}  return={len(orbit)}"
          f"  opposite={int(g == neg(one))}  weight={weight}")
    if sides != 2:
        if count > 2:
            assert D(t, b) == 1

            def scale(v, k):
                return [v if k > 0 else neg(v)]*abs(k)

            def project(v):
                return [v]+scale(t, -D(v, b))+scale(b, -D(t, v))

            def pair(X, Y):
                return sum(D(i, j) for i, j in product(X, Y))

            C, F = next((project(u), project(v)) for u, v in product(axes, repeat=2)
                        if pair(project(u), project(v)) > 0)
            assert len(C)+len(F) <= 4
            triple = [[b]+C, [b]+F, [b]+list(map(neg, C+F))]
            for n in (5, 8):
                padded = [z+[one]*(n-len(z)) for z in triple]
                assert all(len(z) == n and pair([t], z) == 1 for z in padded)
                assert all(pair(padded[j], padded[(j+1) % 3]) >= 1 for j in range(3))
            print("mixtures  distinct names  five=cycle  eight=cycle")
        return
    assert b == y and D(t, b) == 2
    assert all(D(mul(b, mul(z, w)), t) == -2*B(z, w) for z, w in product(axes, repeat=2))
    s, u = signs
    basis = (one, t, b, mul(t, b))
    assert tuple(B(x, x) for x in basis) == (1, s, u, -s*u)
    assert all(not B(x, y) for x, y in product(basis, repeat=2) if x != y)
    if bit == 1:
        return

    def d_mix(X, Y):
        return Q(sum(D(x, y) for x in X for y in Y), len(X)*len(Y))

    def anchor(X):
        return d_mix((t,), X)

    pairs = [x for x in combinations_with_replacement(names, 2) if anchor(x) > 0]
    assert not any(d_mix(x, y) > 0 and d_mix(y, z) > 0 and d_mix(z, x) > 0
                   for x, y, z in product(pairs, repeat=3))
    extra = [r for r in names if r[-1]]
    for r in extra:
        x = r if mul(a, r) != mul(r, a) else mul(r, t)
        y = inv[mul(a, x)]
        for n in (3, 4):
            common = (b,)*(n-2)
            X, Y, Z = common+(x, one), common+(y, one), common+(neg(x), neg(y))
            assert anchor(X) == anchor(Y) == anchor(Z) == Q(2*(n-2), n)
            assert d_mix(X, Y) == d_mix(Y, Z) == d_mix(Z, X) == Q(D(x, y), n*n)
            assert D(x, y) >= 1
    print(f"mixtures  two=no_cycle  three=cycle  four=cycle  extra_signed={len(extra)}")


def truncated():
    # Matrix units multiplied by degrees 0,1,2 of a formal variable, t^3=0.
    items = [(0, 0, 0), (1, 1, 0), (0, 1, 1), (1, 0, 1), (0, 0, 2), (1, 1, 2)]
    units = [tuple(int(i == j) for j in range(6)) for i in range(6)]
    one = (1, 1, 0, 0, 0, 0)
    zero = (0,)*6
    a = (1, -1, 0, 0, 0, 0)
    x = (1, -1, 1, 1, Q(-1, 2), Q(1, 2))

    def mul(u, v):
        out = [0]*6
        for (i, j, d), z in zip(items, u):
            for (k, l, e), w in zip(items, v):
                if j == k and d+e <= 2:
                    out[items.index((i, l, d+e))] += z*w
        return tuple(out)

    def comm(u, v):
        return tuple(i-j for i, j in zip(mul(u, v), mul(v, u)))

    def ell(u):
        return Q(u[0]+u[1], 2)+u[4]+u[5]

    def B(u, v):
        return ell(mul(u, v))

    assert mul(a, a) == mul(x, x) == one
    assert all(B(u, v) == B(v, u) for u, v in product(units, repeat=2))
    assert rank([[B(u, v) for u in units] for v in units]) == 6
    assert rank([[B(comm(a, u), v) for u in units] for v in units]) == 2
    assert rank([sum((comm(u, v) for v in units), ()) for u in units]) == 3
    ideal = [mul(u, mul(comm(a, w), v)) for u, v, w in product(units, repeat=3)]
    assert rank(ideal) == 4 and all(z[:2] == (0, 0) for z in ideal)
    assert all(not B(u, v) for u in units[2:] for v in units[4:])
    assert rank([[B(u, v) for v in units[2:]] for u in units[2:]]) == 2
    assert all(mul(u, v)[:2] == (0, 0) for u in units[2:4] for v in units)
    c = comm(a, x)
    c2 = mul(c, c)
    assert ell(c2) == -8 and mul(c2, c2) == zero
    g = mul(mul(a, x), mul(a, x))
    assert g[2:4] == (2, -2)
    print("truncated axes=6  rank=2  dim(I)=4  rank(B|I)=2  ell(c^2)=-8  c^4=0")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without -O")
    signed("Q8")
    signed("split", signs=(1, 1))
    signed("mixed", signs=(1, -1))
    signed("S3 sign", sides=3)
    signed("D4 sign", sides=4)
    signed("D5 sign", sides=5)
    signed("Q8 bit", bit=2)
    truncated()
