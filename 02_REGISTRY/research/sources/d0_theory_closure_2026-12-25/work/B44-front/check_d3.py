"""B44. Integer secants on a flat frame, with and without a change of steps.

The four-node loops here are evaluated in closed form.  Each edit changes
one letter at the centre or one outgoing edge.  Operates on Python integers
including every output rounding, before contraction with the adjugate.
"""
from fractions import Fraction
from itertools import combinations, permutations, product
from math import isqrt

AXES = range(4)
ETA = (1, -1, -1, -1)
ZERO = (0,) * 4
SIGNS = (-1, 1)
PAIRS = tuple(combinations(AXES, 2))
# At the node and its neighbours the sign changes only through this phase.
PROFILE = (1, 1, -1, -1)


def direction(i, s):
    return tuple(s * int(l == i) for l in AXES)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sheared(v, shear):
    return v[0], v[1] + shear * v[2], v[2], v[3]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def rounded(values, den, T):
    # For the actual unrounded column use the full test, not clipping.
    assert den > 0 and max(map(abs, values)) < 8 * den
    return tuple((2 * T * x + den) // (2 * den) for x in values)


def stencils():
    # Index loops by directions and location c of the edited node.
    # x+v[c]=0.  At c, d is the sum of incoming and outgoing directions.
    # For an outgoing physical edge r at 0 retain its orientation and
    # twice the midpoint relative to x, including reverse traversal.
    nodes = []
    edges = [[] for _ in AXES]
    for i, j in permutations(AXES, 2):
        for s, t in product(SIGNS, repeat=2):
            a, b = direction(i, s), direction(j, t)
            v = [ZERO, a, add(a, b), b]
            for c in AXES:
                d = tuple(x - y for x, y in zip(v[(c+1) % 4], v[c-1]))
                nodes.append((i, j, s*t, v[c], d))
                for k, sign in (((c+1) % 4, 1), (c-1, -1)):
                    step = tuple(x - y for x, y in zip(v[k], v[c]))
                    if 1 in step:
                        r = step.index(1)
                        edges[r].append((i, j, s*t, v[c], sign, add(v[c], v[k])))
    assert len(nodes) == 192 and [len(x) for x in edges] == [48]*4
    return nodes, edges


NODES, EDGES = stencils()


def secants(n, phase, shear, active):
    M, T = n**6, n**12 * isqrt(n)
    assert n % 16 == 0 and isqrt(n)**2 == n
    limit = Fraction(73728 * (n//16)**4 * n**8, T)
    assert limit == Fraction(9, 8 * isqrt(n))
    # B=(I + shear e1 e2^t)^(-1). The measured y remains fixed.
    B = [direction(i, 1) for i in AXES]
    B[1] = (0, 1, -shear, 0)
    # q is n*y^0 at the start of the loop, relative to the tested node.
    def q(v):
        x = sheared(v, shear)
        return active * (-1)**(sum(x[1:]) % 2) * PROFILE[(phase-x[0]) % 4]

    def vertex(kind, u, v, sign):
        # Change e_{uv} by sign/M or ell by sign/M.  M*adj(E) and
        # M*det(E) at a changed start follow by the rank-one formula.
        raw = 0
        for i, j, orient, off, d in NODES:
            start = off == ZERO
            if kind == 'e':
                delta = sign * int(start)
                D = M + delta * B[v][u]
                def row(r):
                    return tuple(D * B[r][k] - delta * B[r][u] * B[v][k]
                                 for k in AXES)
                shift, denom = direction(u, sign * d[v]), M
            else:
                D = M
                def row(r):
                    return tuple(M * x for x in B[r])
                shift = tuple(sign*x for x in sheared(d, shear))
                denom = M + sign * int(start)
            # Loop has linear part I and shift h*shift/(2*denom).
            c = 2*n*n*denom
            def col(r):
                return rounded(tuple(c * eta * x + z * q(off) * r[0]
                                     for x, eta, z in zip(r, ETA, shift)), c*D, T)
            rows = [row(k) for k in AXES]
            cols = [col(r) for r in rows]
            raw += orient * (dot(rows[i], cols[j]) - dot(rows[j], cols[i]))
        return raw

    def edge(r, u, v, sign):
        # R-I on the edited Lorentz plane, using Cayley, either orientation.
        raw = 0
        g = -ETA[u]*ETA[v]
        C = 2*n*n
        d = C * (4*M*M-g)
        for i, j, orient, off, sense, mid in EDGES[r]:
            p = sheared(mid, shear)
            def col(b):
                a = [x*e for x, e in zip(b, ETA)]
                # Rotation acts about the edge midpoint.  The unchanged
                # part is integral before thresholding, so include it exactly.
                U = C*a[u] - p[u]*b[0]*q(off)
                V = C*a[v] - p[v]*b[0]*q(off)
                out = [d*x for x in a]
                out[u] += 2*g*U + 4*M*sign*sense*ETA[u]*V
                out[v] += 2*g*V + 4*M*sign*sense*g*ETA[u]*U
                return rounded(out, d, T)
            cols = [col(b) for b in B]
            raw += orient * M * (dot(B[i], cols[j]) - dot(B[j], cols[i]))
        return raw

    slopes = {}
    def put(key, sign, value):
        # Unedited contraction zero. Normalize after both orderings and
        # all four starts. Account for both meters only on the common e.
        slope = Fraction(sign * n*n * value, 32*T)
        integer_gap = value * 16 * (T//M) * T * T
        capacity = 192 * 3 * (16*T)**3 * (n//16)**4
        assert (abs(slope) <= limit) == (abs(integer_gap) <= 16*capacity)
        slopes[key + (sign,)] = slope

    for sign in SIGNS:
        for i, j in product(AXES, repeat=2):
            put(('e', i, j), sign, 2 * vertex('e', i, j, sign))
        for meter in (0, 15):
            put(('ell', meter), sign, vertex('ell', 0, 0, sign))
            for r in AXES:
                # A y-only edit cannot change V: each unedited loop has
                # zero shift and identity rotation at every start.
                put(('y', meter, r), sign, 0)
                for u, v in PAIRS:
                    put(('K', meter, r, u, v), sign, edge(r, u, v, sign))
    assert len(slopes) == 148
    return limit, slopes


def opposite_words(n, shear):
    # Independent increments in calibrated coordinates. With the unedited
    # K=0 and ell=1, the two sides of (Sk21) have a common constant E.
    # Work in units of h. Send both the increment and its reference.
    def step(i):
        return direction(abs(i)-1, 1 if i > 0 else -1)

    def deliver(word, payload):
        u = sheared(tuple(x*n for x in payload), shear)
        for i in reversed(word):
            u = add(u, sheared(step(i), shear))
        return sheared(u, -shear)

    def increment(word, payload):
        return tuple(x-y for x, y in zip(deliver(word, payload), deliver(word, ZERO)))

    words = [(-i, j) for i in (1, 2, 3) for j in (4, -4)]
    words += [(1, 2), (2, 3), (3, 1)]
    assert len(set(words)) == 9
    for w, k in product(words, AXES):
        inverse = (-w[1], -w[0])
        e = direction(k, 1)
        assert add(increment(w, e), increment(inverse, e)) == direction(k, 2*n)


def slow_test(t, k=5):
    # n=2^(6t). On the flat C^(1,1/3) example, the first pair entry
    # is exactly 2/n^(4/3) at x^1=0. Only one receiver output is nonzero.
    n = 2**(6*t)
    M, T = n**6, n**12*isqrt(n)
    x = Fraction(2, 2**(8*t))
    u = x * M / 2**k
    assert u.denominator == 1 and abs(u) <= M//8
    for sign in SIGNS:
        count = 0
        for s, a, o in product(SIGNS, repeat=3):
            v = s*a*o*sign*T*u.numerator
            d = 2*n*M*M
            count += s*a*o*((2*v+d)//(2*d))
        slope = Fraction(sign*n*n*M*count, 32*T)
        assert slope == x*n / (8*2**k)
    ratio = slope / Fraction(9, 8*isqrt(n))
    assert ratio == Fraction(2**(t+1), 9*2**k)
    return ratio


def main():
    if not __debug__:
        raise RuntimeError("Run the check without Python optimization")
    for n in (64, 256, 1024):
        for shear in (0, 1):
            opposite_words(n, shear)
        limit, flat = secants(n, 0, 0, 0)
        _, flat_shear = secants(n, 0, 1, 0)
        assert not any(flat.values()) and not any(flat_shear.values())
        post = []
        for phase in AXES:
            _, old = secants(n, phase, 0, 1)
            _, new = secants(n, phase, 1, 1)
            assert old == flat
            expected = Fraction(PROFILE[(phase+1) % 4]-PROFILE[(phase-1) % 4], 4)
            pair = [new['e', 2, 2, s] for s in SIGNS]
            assert pair == [expected]*2 and abs(expected) > limit
            post.append(pair[0])
        print(f"n={n} cut={limit} S=0 old=flat=148 zeros "
              f"shear_e22_each_sign={','.join(map(str, post))}")
    a, b = slow_test(7), slow_test(8)
    assert a < 1 < b
    print(f"flat C^(1,1/3), k=5, slope/cut at n=2^42,2^48: {a},{b}")
    print("A2 full recoded verdict from 36 probes: FAIL (counterexample verified)")


if __name__ == '__main__':
    main()
