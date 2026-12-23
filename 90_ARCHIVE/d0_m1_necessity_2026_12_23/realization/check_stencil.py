"""Uniform polynomial certificate for the pp-wave, independent of the
integer field calculator. All polynomial coefficients are rational.

Enumerate the oriented plane once at a vertex and four times for its four
incident link positions. The loop rotation is a null rotation P. Differentiate
the actual Cayley transform in all six, unrestricted, link directions.
No field equation or continuum expansion is used in the bound.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product, combinations
from sympy.polys.domains import QQ
from sympy.polys.rings import ring

R, x, y, h, d, a = ring("x,y,h,d,a", QQ)
zero, one = R.zero, R.one
axes = range(4)
directions = tuple(combinations(axes, 2))
origin = (0, 0)
identity = tuple(tuple(one if i == j else zero for j in axes) for i in axes)


def check(ok, what):
    if not ok:
        raise AssertionError(what)


def dot(u, v):
    return sum((p*q for p, q in zip(u, v) if p and q), zero)


def transpose(A):
    return tuple(zip(*A))


def mv(A, v):
    return tuple(dot(row, v) for row in A)


def row(u, A):
    return mv(transpose(A), u)


def add(u, v):
    return tuple(p+q for p, q in zip(u, v))


def minus(u):
    return tuple(-p for p in u)


def offset(i, s):
    return (s if i == 2 else 0, s if i == 3 else 0)


@lru_cache(None)
def frame(site):
    X, Y = x+site[0]*h, y+site[1]*h
    f = 4*X*Y+d*X**2+a*(X**4-6*X**2*Y**2+Y**4)
    data = (h*(4*Y+2*d*X+a*(4*X**3-12*X*Y**2)),
            h*(4*X+a*(4*Y**3-12*Y*X**2)))
    e = ((one/2+f, -one/2+f, zero, zero),
         (one, one, zero, zero), identity[2], identity[3])
    b = ((one, -one, zero, zero),
         (one/2-f, one/2+f, zero, zero), identity[2], identity[3])
    z = tuple((v, -w, -u, -t) for v, w, u, t in b)
    check(tuple(mv(b, col) for col in e) == identity, "inverse frame")
    return e, b, z, data


def rotation(v, half=False):
    """P(v), or (I-L(v)/2)^(-1) when half is set."""
    if not any(v):
        return identity
    X, Y = v
    t = (X**2+Y**2)/2
    if half:
        X, Y, t = X/2, Y/2, t/2
    return ((1+t, -t, X, Y), (t, 1-t, X, Y),
            (X, -X, one, zero), (Y, -Y, zero, one))


def corners(r, s, t, u):
    pos = origin
    path = []
    for axis, sign in ((r, s), (t, u), (r, -s), (t, -u)):
        nxt = add(pos, offset(axis, sign))
        path.append((axis, sign, pos, nxt))
        pos = nxt
    check(pos == origin, "closed path")
    return path


def turns(path, start):
    out = []
    for axis, sign, p, _ in path:
        v = frame(add(start, p))[3] if axis == 0 else (zero, zero)
        out.append(v if sign == 1 else minus(v))
    return out


def join(seq):
    z = (zero, zero)
    for v in seq:
        z = add(z, v)
    return z


def vertices(path, r, t, sign, out):
    _, b, z, _ = frame(origin)
    data = turns(path, origin)
    B = rotation(join(data))
    antisymmetric = [[zero]*4 for _ in axes]
    for i, j in directions:
        val = dot(b[i], mv(B, z[j]))-dot(b[j], mv(B, z[i]))
        antisymmetric[i][j], antisymmetric[j][i] = val, -val
    # det(e) and both inverse rows are varied. Two identical meters.
    for i, j in product(axes, repeat=2):
        J = antisymmetric
        out[4*i+j] += 2*sign*(b[j][i]*J[r][t]-b[r][i]*J[j][t]-b[t][i]*J[r][j])
    # The translation is the sum transported along the actual ordered edges.
    # At y=0 it enters only the variation of the last inlet row.
    D = (zero,)*4
    for k, (axis, eps, p, q) in enumerate(path):
        left = mv(rotation(join(data[:k])), frame(p)[0][axis])
        right = mv(rotation(join(data[:k+1])), frame(q)[0][axis])
        D = add(D, tuple(eps*h*w/2 for w in add(left, right)))
    for i in axes:
        val = sign*(dot(b[r], D)*b[t][i]-dot(b[t], D)*b[r][i])
        out[66+i] += val
        out[70+i] += val
    # Both scale variations telescope around the loop.


def links(path, r, t, sign, out):
    for k, (axis, eps, p, q) in enumerate(path):
        # Shift this entire square so that occurrence k is the positive
        # link at the origin, in its actual direction of traversal.
        start = minus(p if eps == 1 else q)
        _, b, z, _ = frame(start)
        data = turns(path, start)
        pre = rotation(join(data[:k]))
        post = rotation(join(data[k+1:]))
        mid = rotation(data[k], half=True)

        def sides(j):
            return row(row(b[j], pre), mid), mv(mid, mv(post, z[j]))

        l, v = sides(r)
        m, w = sides(t)
        # d C_eps[B] = eps*mid*B*mid. Boosts first, then rotations.
        for index, (i, j) in enumerate(directions):
            kappa = 1 if i == 0 else -1
            value = (kappa*(l[i]*w[j]-m[i]*v[j]) + l[j]*w[i]-m[j]*v[i])
            for base in (16, 40):
                out[base+6*axis+index] += sign*eps*value


def derivatives():
    out = [zero]*74
    for r, t in permutations(axes, 2):
        for s, u in product((-1, 1), repeat=2):
            path = corners(r, s, t, u)
            vertices(path, r, t, s*u, out)
            links(path, r, t, s*u, out)
    return tuple(v/32 for v in out)


def bound(poly):
    """Coefficient bound on |remainder|/h for the physical density.
    There is a remaining h^(-2) overall in the raw density.
    """
    total = Q(0)
    for (i, j, k, l, m), value in poly.items():
        check(k >= 3, f"lower-order residual in {poly}")
        total += abs(Q(int(value.numerator), int(value.denominator))) * (
            Q(1, 32)**(i+j) * Q(1, 1024)**(k-3) * Q(1, 64)**l)
    return total


def check_bounds():
    # Triples bound a factor, a first partial and a mixed second partial.
    def prod(p, q):
        a0, a1, a2 = p
        b0, b1, b2 = q
        return a0*b0, a1*b0+a0*b1, a2*b0+2*a1*b1+a0*b2

    # Edge reserve. One step on the coframe, then one step on any row.
    h0, t = Q(1, 1024), Q(1, 128)
    grad = 4*Q(1, 16)+2*Q(1, 64)*Q(1, 16)+16*Q(1, 16)**3
    check(2*h0*grad+2*h0**6 < t, "K bound")
    Z = 1/(1-t/2)
    cayley = (2*Z-1, Z**2, Z**3)
    scale = (Q(101, 99), Q(10100, 99**2), Q(2020000, 99**3))
    linear = prod(scale, cayley)
    translated = prod((1+linear[0], linear[1], linear[2]), (2, 1, 0))
    edge = tuple(B+h0*D/2 for B, D in zip(linear, translated))
    check(all(u < v for u, v in zip(edge, (Q(11, 10), 8, 64))), "edge C2 bound")
    check(3*Q(11, 10)**4 < 8, "no saturation before the threshold")
    step = (2, 8, 64)
    four = prod(prod(step, step), prod(step, step))
    check(four == (16, 256, 5120), "ordered product")
    adj = prod((2, 6, 36), (3, 9, 54))
    single = prod(prod(adj, four), (3, 12, 72))
    check(single[2] == 220608, "one mixed second derivative")
    # 2 contractions x 384 loops / 32. One previous change and the
    # entire tested step. No cancellation used in the error bounds.
    smooth = 2*384//32 * single[2] * 2
    threshold = 2*384*6//32
    check((smooth, threshold) == (10589184, 144), "errors including both endpoints")
    check(smooth+threshold < 11000000, "common error constant")
    err_at_start = h0/16 + 11000000*h0**4
    # s=32 is the smallest allowed value. Each term of s*err decreases.
    check(32*err_at_start < Q(1, 256), "s times the absolute error")
    check(Q(1, 32)+err_at_start < Q(9, 256), "room even after an actual price change")
    print("two endpoints: |error| <= h/16 + 11000000 h^4 < 1/(256 sqrt(n))")


def main():
    results = derivatives()
    check(results[1] == -(2*d+8*a*h**2)*h**2 and results[5] == -results[1],
          "two exact, independently oriented coframe derivatives")
    target = [zero]*74
    target[5] = (2*d+8*a*h**2)*h**2
    target[1] = -target[5]
    for k in (23, 25, 47, 49):
        target[k], target[k+1] = 2*x*a*h**3, 2*y*a*h**3
    check(results == tuple(target), "polynomial identity on all 74 unconstrained rows")
    errors = [bound(poly-h**2*{1: -2*d, 5: 2*d}.get(i, zero))
              for i, poly in enumerate(results)]
    surface, spin = max(errors[:16]+errors[64:]), max(errors[16:64])
    check((surface, spin) == (Q(1, 128), Q(1, 16)), "uniform polynomial remainders")
    print("symbolic: nonzero raw rows", [i for i, v in enumerate(results) if v])
    print("uniform residual/h, vertex and raw link:", surface, spin)
    check_bounds()


if __name__ == "__main__":
    main()
