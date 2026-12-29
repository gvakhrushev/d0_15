"""Recover the variable part from binary verdicts on unknown four-input readers.

The interpolation certificate is over F_1009. Price comparisons use fractions
and the pinned old integer recorder, including the sign of the actual edit.
"""

from fractions import Fraction as Q
from itertools import combinations, combinations_with_replacement, product
from math import isqrt

import numpy as np

from check_gain import recorder

AXES = range(4)
SIGNS = (-1, 1)
ORIGIN = (0,)*4
I = np.eye(4, dtype=object)
ETA = np.diag([1, -1, -1, -1]).astype(object)
MAT = 2**28
CORNERS = tuple((r, t, s, u) for (r, t), s, u in
                product(combinations(AXES, 2), SIGNS, SIGNS))
MARKERS = recorder.late_marker_table()
assert len(CORNERS) == 24
SAMPLES = 969


def dictionary():
    """Yield 2^28 times each matrix and its inverse."""
    axes = tuple(x for x in product((-1, 0, 1), repeat=4) if 0 < sum(map(abs, x)) <= 3)
    pairs = np.array([(a, b) for a, b in product(axes, repeat=2)
                      if not sum(x*y for x, y in zip(a, b))], dtype=np.int64)
    seed = 27314
    k = np.eye(4, dtype=np.int64)*128
    for i in range(SAMPLES):
        e = b = np.eye(4, dtype=np.int64)
        for _ in range(4):
            seed = 48271*seed % 2147483647
            a, v = pairs[seed % len(pairs)]
            p = np.outer(a, v) if i else np.zeros_like(k)
            e, b = e@(k+p), (k-p)@b
        assert np.array_equal(e@b, np.eye(4, dtype=np.int64)*MAT**2)
        for m in e, b:
            assert np.max(np.sum(abs(m-np.eye(4, dtype=np.int64)*MAT), axis=1))*10 < MAT
            assert np.max(np.sum(abs(m-np.eye(4, dtype=np.int64)*MAT), axis=0))*10 < MAT
        yield e, b


def unisolvent(data):
    p = 1009
    assert all(p % i for i in range(2, isqrt(p)+1))
    x = np.array([e for e, _ in data]).reshape(SAMPLES, 16)
    x = np.column_stack([np.full(SAMPLES, MAT), x]) % p
    a, b, c = np.array(list(combinations_with_replacement(range(17), 3))).T
    block = x[:, a]*x[:, b]*x[:, c] % p
    assert block.shape == (SAMPLES, SAMPLES)
    det = 1
    for j in range(SAMPLES):
        k = j + int(np.flatnonzero(block[j:, j])[0])
        if j != k:
            block[[j, k]] = block[[k, j]]
            det = -det
        det = det*int(block[j, j]) % p
        block[j, j:] = block[j, j:]*pow(int(block[j, j]), -1, p) % p
        tail = block[j+1:, j:]
        tail[:] = (tail - block[j+1:, j, None]*block[j, j:]) % p
    assert det == 620
    print(f"degree <= 3, variables=16, samples={SAMPLES}, scaled determinant mod {p} = {det}")


def exact_matrix(pair):
    return tuple(v.astype(object)*Q(1, MAT) for v in pair)


def rotations():
    yield np.zeros_like(I), I, I
    for sign, t in ((1, 2), (-1, 3)):
        p = I[:, 0]+sign*I[:, 1]
        l = (np.outer(p, I[:, t])-np.outer(I[:, t], p))@ETA
        k = l*Q(1, 64)
        w = k@k*Q(1, 2)
        plus, minus = I+k+w, I-k+w
        assert not (k@w).any()
        assert np.array_equal(plus@minus, I)
        assert np.array_equal(plus.T@ETA@plus, ETA)
        assert np.array_equal((2*I-k)@plus, 2*I+k)
        assert all((8192*v).denominator == 1 for v in minus.flat)
        yield k, plus, minus


def check_rotations(rot):
    from sympy import Matrix
    stacked = np.vstack([minus.T-I for _, _, minus in rot[1:]])
    assert Matrix(stacked.tolist()).rank() == 4
    # A single nontrivial return alone is insensitive to two coordinates.
    assert all(Matrix(m.tolist()).rank() == 2 for m in (stacked[:4], stacked[4:]))
    print("two nontrivial returns, individual ranks=2,2, stacked rank=4")


def fields(n):
    assert n >= 4096 and 4**(n.bit_length()//2) == n
    m, t = n**6, n**12*isqrt(n)
    budget = 32*(2*t)**4//n**8
    assert budget*n**8 == 32*(2*t)**4
    return m, t, budget, Q(9, 8*isqrt(n))


def put(data, pos, idx, values, m):
    row = data.setdefault(pos, {})
    for j, v in enumerate(values):
        assert idx+j not in row and int(m*v) == m*v
        row[idx+j] = int(m*v)


def point(i, a):
    return tuple(a*(j == i) for j in AXES)


def combine(x, y):
    return tuple(t+u for t, u in zip(x, y))


def record(n, data, idx, centre=ORIGIN, sides=SIGNS):
    m, t, budget, _ = fields(n)

    def base(x):
        z = [0]*74
        for j in (0, 5, 10, 15, 64, 65):
            z[j] = m
        for j, v in data.get(combine(centre, x), {}).items():
            z[j] = v
        return z

    values = []
    for side in sides:
        edit = [0]*74
        edit[idx] = side
        raw = recorder.issued_differences(n, base, MARKERS, {ORIGIN: edit}, widths=(m, t))
        values.append(Q(side*raw, budget))
    return values


def angle_coordinates(k):
    coords = [k[0, 1], k[0, 2], k[0, 3], k[2, 1], k[3, 1], k[3, 2]]
    assert np.array_equal(sum((c*b.astype(int).astype(object) for c, b in
                               zip(coords, recorder.scene.old.bases)), np.zeros_like(I)), k)
    return coords


def wedge(r, t):
    return np.outer(I[:, r], I[:, t])-np.outer(I[:, t], I[:, r])


def read_y(n, e, a, i, rot, directions):
    m, _, _, limit = fields(n)
    k, _, minus = rot
    beta = Q(2**41, n**5*isqrt(n))
    data = {}
    put(data, ORIGIN, 0, e.flat, m)
    for j, (r, t, s, u) in enumerate(CORNERS):
        v = directions[j]
        corner = combine(point(r, 2*s), point(t, 2*u))
        link = combine(point(r, 2*s), point(t, u))
        put(data, link, 16+24*a+6*t, angle_coordinates(u*k), m)
        w = s*e[:, r]+Q(u, 2)*e[:, t]
        inc = 2*u*(minus@(beta*v)-(minus-I)@w)
        new = e.copy()
        new[:, t] += inc
        assert max(map(abs, inc)) < Q(1, 5)
        put(data, corner, 0, new.flat, m)
        for endpoint in (point(r, 2*s), point(t, 2*u)):
            if endpoint not in data:
                put(data, endpoint, 0, e.flat, m)
    got = record(n, data, 66+4*a+i)
    assert got[0] == got[1]
    return got[0], abs(got[0]) <= limit


def response(b, i, minus):
    return np.stack([s*u*((I+minus.T)@b.T@wedge(r, t)@b)[:, i]
                     for r, t, s, u in CORNERS])


def anchor(i):
    j = (i+1) % 4
    return CORNERS.index((min(i, j), max(i, j), 1, 1)), j


def brackets(n, pair, a, i, rot, direction):
    e, b = exact_matrix(pair)
    target = response(b, i, rot[-1])
    beta = Q(2**41, n**5*isqrt(n))
    test = np.zeros((24, 4), dtype=object)
    test[anchor(i)] = 1 if direction is None else 16
    if direction is not None:
        index, sign = direction
        assert index != anchor(i)
        test[index] = sign
    f = sum((target*test).flat)
    cutoff = Q(36, n*isqrt(n))
    k = cutoff//(abs(f)*beta)
    assert k > 0
    for z in (k, k+1):
        exact = f*beta*z*n/32
        got, passed = read_y(n, e, a, i, rot, z*test)
        assert (got, passed) == (exact, z == k), (exact, got, passed, z == k)
    return 4


def neutral_e(n, pair, a, alpha, d):
    m, _, _, limit = fields(n)
    e, _ = exact_matrix(pair)
    i = alpha if d != alpha else (d+1) % 4
    y = i if d == alpha else d
    orientation = -1 if d == alpha else 1
    for sign in SIGNS:
        data = {}
        put(data, ORIGIN, 0, e.flat, m)
        put(data, point(i, -2), 66+4*a+y, [sign*Q(18, n*isqrt(n))], m)
        got = record(n, data, 4*alpha+d)
        assert got == [sign*orientation*limit]*2, got
    return 4


def joint_e(n, pair, a, a2, i, d, side, k=None):
    """Join two signs by varying a diagonal entry at their common endpoint."""
    m, _, _, limit = fields(n)
    e, b = exact_matrix(pair)
    y = Q(1, 16)
    p = point(i, 2)
    if k is None:
        other = point(d, side*2)
        j = i
        c = b[i, i]*b[d, d]-b[i, d]*b[d, i]
        assert Q(1, 2) < c < Q(3, 2)
        y2 = -2*c*y
    else:
        assert k not in (i, d) and np.array_equal(e, I)
        other = combine(p, point(k, -2*side))
        j = k
        c = 1
        y2 = -side*y
    data = {}
    put(data, ORIGIN, 0, e.flat, m)
    put(data, ORIGIN, 66+4*a+i, [y], m)
    for polarity in SIGNS:
        d2 = {pos: row.copy() for pos, row in data.items()}
        put(d2, other, 66+4*a2+j, [polarity*y2], m)
        val = record(n, d2, 5*d, p)
        exact = (polarity-1)*n*c*y/16
        # The old recorder rounds each delivered column, even at the old centre.
        assert max(abs(v-exact) for v in val) <= Q(1, n**4)
        assert all((abs(v) <= limit) == (polarity == 1) for v in val)
    return 4


def connected():
    """On two interior points per axis. Other cubes overlap by translation."""
    sites = list(product((0, 1), repeat=4))
    vertices = {(x, a, i) for x, a, i in product(sites, (0, 1), AXES)}
    edges = {v: set() for v in vertices}
    for x, a, i in vertices:
        for d, a2 in product(AXES, (0, 1)):
            if i == d:
                continue
            for sign in SIGNS:
                w = (combine(x, point(d, sign)), a2, i)
                if w in vertices:
                    edges[x, a, i].add(w)
            for s, v in product(SIGNS, repeat=2):
                y = combine(combine(x, point(i, s)), point(d, -v))
                if (y, a2, d) in vertices:
                    edges[x, a, i].add((y, a2, d))
    known = {(ORIGIN, 0, 0)}
    while True:
        new = known.union(*(edges[v] for v in known))
        if known == new:
            break
        known = new
    assert known == vertices
    print("connected positions, readings and components on a 2^4 cube =", len(vertices))


def bounds():
    # Supremum of |B^0 - W| in maximum row sum for W a signed coordinate wedge.
    gain = Q(11, 10)
    change = gain**2-1
    spin = Q(2, 64) + Q(2, 64**2)
    error = 2*change+spin*gain**2
    assert error < Q(1, 2)
    lower, upper = 2-error, 2+error
    assert 16*lower-upper > 1 and 16*upper+upper < 43
    assert (1+Q(3, 128))**4 < gain
    assert Q(36*4096**4, 2**41*43) > 100
    assert 2*(spin*gain*Q(3, 2) + (1+spin)*16*Q(36, 4096*64)) < Q(1, 5)
    # Sufficient literal grid denominators for all 969 tables and the full tail.
    for n in (4096, 16384):
        m, t, _, _ = fields(n)
        beta = Q(2**41, n**5*isqrt(n))
        assert t*beta/(m*n) == 2**41
        assert m % (2*8192*MAT) == 0
        assert (m*beta/8192).denominator == 1
        assert m % (16*MAT**2) == 0
        assert (t*Q(18, n*isqrt(n))/(2*n*m)).denominator == 1
    print("all brackets: |f0(anchor)| > 3/2, |f0(test)| < 43, first floor > 100")


def all_y(data, rot, n=4096):
    """Evaluate every prescribed y verdict at one site on the nominal reader.

    A unit beta in the requested corner gives a whole number of threshold
    ticks. This lets us contract directly with the issued markers for the
    two orders, separately from the formula used to prepare the tests.
    """
    m, t, _, limit = fields(n)
    beta = Q(2**41, n**5*isqrt(n))
    tick = t*beta/(n*m*MAT)
    assert tick == 2**13
    cap = limit*32*t*MAT/(m*n**2)
    assert cap == 36*n**4*MAT
    cap = int(cap)
    den = MAT**2*int(tick)
    b = np.array([inv for _, inv in data], dtype=object)
    passed = refused = 0
    for i in AXES:
        j = np.ravel_multi_index(anchor(i), (len(CORNERS), 4))
        for _, _, minus in rot:
            reverse = (minus*int(tick)).astype(np.int64).astype(object)
            assert np.array_equal(reverse, minus*int(tick))
            nominal, counted = [], []
            for r, q, s, u in CORNERS:
                # (6), with inverse frame b/MAT and common denominator den.
                g = b[:, r, :]*b[:, q, i, None]-b[:, q, :]*b[:, r, i, None]
                nominal.append(s*u*(int(tick)*g+g@reverse))
                # (Ск19,23,35) on actual old signatures. The inverse order
                # takes minus R^{-1} v; the two tick multipliers differ.
                raw = np.zeros_like(g)
                for w1, w2, d in (((r, s), (q, u), int(tick)*I),
                                  ((q, u), (r, s), -reverse)):
                    for lost in (r, q):
                        delivered, polarity = MARKERS[w1, w2, lost]
                        raw += polarity*(b[:, lost, :]@d)*b[:, delivered, i, None]
                counted.append(raw)
            f, a = (np.stack(cols, axis=1).reshape(SAMPLES, -1)
                    for cols in (nominal, counted))
            assert np.array_equal(f, a)
            for predicted, actual in zip(f.tolist(), a.tolist()):
                base = predicted[j]
                assert 2*abs(base) > 3*den
                lower = cap//abs(base)
                assert lower*abs(actual[j]) <= cap < (lower+1)*abs(actual[j])
                for k, component in enumerate(predicted):
                    if k == j:
                        continue
                    for sign in SIGNS:
                        f0 = abs(16*base+sign*component)
                        scaled = cap//f0
                        z = abs(16*actual[j]+sign*actual[k])
                        assert scaled >= 100 and scaled*z <= cap
                # Independent, identical expenditures on each of two measures.
                passed += 2*191
                refused += 2
    assert passed+refused == 4_465_152
    print(f"n={n}, nominal y verdicts from integer corner ticks: pass={passed}, refuse={refused}")


def main():
    data, rot = list(dictionary()), list(rotations())
    unisolvent(data)
    check_rotations(rot)
    connected()
    bounds()
    all_y(data, rot)
    total = 0
    for t, i in product(range(3), AXES):
        a = (t+i) % 2
        n = (4096, 16384)[(t+i//2) % 2]
        pair = data[(t*313 + 129*i) % SAMPLES]
        total += brackets(n, pair, a, i, rot[t], None)
        for sign in SIGNS:
            total += brackets(n, pair, a, i, rot[t], (((t+6*i) % 24, i), sign))
    print("signed integer y readings, including trials above the boundary =", total)
    total = 0
    for i, d in product(AXES, AXES):
        total += neutral_e(4096, data[(39*i+208*d) % SAMPLES], i % 2, i, d)
        if i != d:
            total += joint_e(4096, data[(153*i+73*d) % SAMPLES], d % 2,
                             (d+i) % 2, i, d, SIGNS[(d+i) % 2])
            k = min(set(AXES)-{i, d})
            total += joint_e(4096, data[0], d % 2, 1-d % 2, i, d, SIGNS[i % 2], k)
    print("signed integer frame readings, including opposite-sign controls =", total)
    print("prescribed y verdicts per origin and level =", SAMPLES*2*4*3*192)
    print("A single overall reversal leaves every unsigned verdict unchanged.")


if __name__ == "__main__":
    main()
