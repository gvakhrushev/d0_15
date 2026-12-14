"""Exact HQ5–6 kernel test. Work bits 0..5, port 0, quaternion Spin bits 6,7.

Words are chronological. Both readings keep the signs of matrix entries.
The second replaces the two G magnitudes by their squares; it is not normalized.
"""
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '2026-12-12'))
from check_early_work import A, ONE, P, Z, angle_word, check, conditional_word, mul, neg, plus


def transpose(word):
    return tuple(({'G': 'T', 'T': 'G', 'CX': 'CX'}[op], *w)
                 for op, *w in reversed(word))


def macro(gate):
    op, i, *_ = gate
    if op != 'T':
        return (gate,)
    route = (('CX', i, 0), ('CX', 0, i), ('CX', i, 0)) if i else ()
    z = (('SourceI', 0, 6, 7),)*2
    return route + z + (('G', 0),) + z + route


def primitive(word, column, c, s):
    v = {column: ONE}
    for op, i, *w in word:
        if op == 'CX':
            v = {x ^ (((x >> i) & 1) << w[0]): a for x, a in v.items()}
        elif op == 'SourceI':
            # L_i on Spin maps 0→1, 1→−0, 2→3, 3→−2 when port=1.
            v = {x ^ ((x & 1) << 7): neg(a) if x & 1 and x & 128 else a
                 for x, a in v.items()}
        else:
            check(op == 'G', op)
            out = {}
            for x, a in v.items():
                y = x ^ (1 << i)
                out[x] = plus(out.get(x, Z), mul(c, a))
                out[y] = plus(out.get(y, Z), mul(neg(s) if x >> i & 1 else s, a))
            v = {x: a for x, a in out.items() if a != Z}
    return v


W, D = tuple(angle_word()), tuple(conditional_word())
E = (transpose(W), D, W)
DE, ED = E + (D,), (D,) + E
tail = tuple(transpose(w) for w in reversed(ED))
loop, reference = DE + tail, ED + tail


def literal(blocks):
    return tuple(g for block in blocks for gate in block for g in macro(gate))


def apply(blocks, matrices, column):
    v = {column: ONE}
    for block in blocks:
        out = {}
        for i, a in v.items():
            for j, b in matrices[block][i].items():
                out[j] = plus(out.get(j, Z), mul(a, b))
        v = {i: a for i, a in out.items() if a != Z}
    return v


def verify(c, s):
    # Prove every rotation macro is Spin-independent before contracting Spin.
    for i in range(6):
        for op, sine in [('G', s), ('T', neg(s))]:
            for x in range(256):
                y = x ^ (1 << i)
                want = {x: c, y: neg(sine) if x >> i & 1 else sine}
                check(primitive(macro((op, i)), x, c, s) == want, (op, i, x))
    matrices = {b: [primitive(literal((b,)), x, c, s) for x in range(64)]
                for b in set(loop + reference)}
    r = plus(mul(c, c), mul(s, s))
    scale = ONE
    for _ in range(78):
        scale = mul(scale, r)
    off, trace = 0, Z
    for i in range(64):
        check(apply(reference, matrices, i) == {i: scale}, ('reference', i))
        v = apply(loop, matrices, i)
        trace = plus(trace, v.get(i, Z))
        if c == A:
            check(scale == ONE and v == {i: ONE}, ('golden loop', i))
        norm = Z
        for j, a in v.items():
            off += int(j != i)
            norm = plus(norm, mul(a, a))
        check(norm == mul(scale, scale), ('same absolute factor', i))
    check(off == (0 if c == A else 64*63), 'off-diagonal test')
    print('G magnitudes', c, s, 'scale =', r, '^78; work off-diagonal entries:', off)
    if c == P:
        # HV3: compare trace/scale in Q(p) first, then apply p ↦ -1-p.
        t = 32*F(112896, 390625)**2/3125
        expected = (64-184*t, 0, 84*t, 0)  # sqrt(5)=1+2p
        check(trace == mul(scale, expected), 'normalized trace')
        x, y, z, w = trace
        m, n, r, s = scale
        check(y == w == n == s == 0, 'trace field')
        tr_pair = F(2*x*m-x*r-z*m-2*z*r, m*m-m*r-r*r)
        check(tr_pair == 128-452*t and 127 < tr_pair < 128, 'HV3 conjugate sum')
        print('HV3: trace plus conjugate =', tr_pair)


def archive():
    # Coefficients in the product Bernoulli basis: factor out every coarse
    # q_i or 1-q_i. Fine slots are 00, 01, 10; each word has its own flag.
    p2 = mul(P, P)
    fine = (P, p2, ONE)
    words = list(product(range(3), range(3), range(2)))

    def hit(u):
        return u[0] == u[1] == 2

    def bits(u):
        return (int(u[0] == 2), int(u[1] == 2))

    def positive(m, n):
        # 2(m+n*p) = 2m-n + n sqrt(5); compare without rounding.
        v = 2*m-n
        return (v > 0 or 5*n*n > v*v) if n >= 0 else v > 0 and v*v > 5*n*n

    weight = {u: mul(mul(fine[u[0]], fine[u[1]]), (P, p2)[u[2]]) for u in words}
    first, last, discount = {}, {}, {}
    early = late = 0
    for x, y in product(words, repeat=2):
        key = bits(x)+bits(y)
        v = mul(weight[x], weight[y])
        if hit(x) == hit(y):
            first[key] = plus(first.get(key, Z), v)
            early += 1
            continue
        for z in words:
            h = key+bits(z)
            a = mul(v, weight[z])
            last[h] = plus(last.get(h, Z), a)
            # Arbitrary nonconstant positive tail weights eta*j/7; sum in
            # units eta/7. Saturating every weight gives the upper envelope.
            j = 1 + late % 7
            discount[h] = plus(discount.get(h, Z), tuple(j*b for b in a))
            late += 1
    check((early, late) == (260, 1152), 'all physical leaves')
    cube = list(product((0, 1), repeat=4))
    for h in cube:
        match = h[0]*h[1] == h[2]*h[3]
        check(first.get(h, Z) == (ONE if match else Z), ('early', h))
        for suffix in product((0, 1), repeat=2):
            seq = h+suffix
            check(last.get(seq, Z) == (Z if match else ONE), ('late', seq))
            if not match:
                a, b, c, d = discount[seq]
                check(b == d == 0 and positive(a, c) and not positive(a-7, c),
                      ('discounted mass', seq))
    # Multi-affine identities follow on the whole box from its vertices.
    for q in product((F(0), F(1, 2)), repeat=4):
        B, grad = F(0), [F(0)]*4
        for h in first:
            f = [v if bit else 1-v for v, bit in zip(q, h)]
            B += f[0]*f[1]*f[2]*f[3]
            for i in range(4):
                grad[i] += (2*h[i]-1)*f[i-3]*f[i-2]*f[i-1]
        u, v = q[0]*q[1], q[2]*q[3]
        check(B == 1-u-v+2*u*v and B >= F(5, 8), 'HV8')
        for i in range(4):
            check(grad[i] == q[i ^ 1]*(2*(v if i < 2 else u)-1), ('HV9', i))
    print('HV8–9:', early, 'early and', late, 'late leaves; all four rows')


def thresholds():
    """Nonnegative sums of inequality slacks as exact linear forms, M=16."""
    N = 32
    size = 2*N+8
    basis = [tuple(int(i == j) for j in range(size)) for i in range(size)]
    zero = (0,)*size
    f = [zero]+basis[:N]  # F(0)=0
    beta = basis[N:2*N]
    E, C, L, S, lo, hi, U, eps = basis[2*N:]

    def scale(t, v):
        return tuple(t*x for x in v)

    def add(*terms):
        return tuple(map(sum, zip(*terms)))

    def edge(j, d, sign):
        # HV16: sign +1 for the longer, -1 for the shorter increment.
        k = j+d+sign
        check(0 <= k <= N and 0 <= j <= N and 0 <= d < N, 'flag edge')
        return add(E, scale(sign, add(f[k], neg(f[j]), neg(beta[d]))))

    a = scale(F(1, N), f[N])
    limit = scale(2, add(a, E))
    bounds = {}
    for n in range(2, N-1):
        rows = {-1: [], 1: []}
        for i in range(N):
            h = add(f[(i+n) % N], neg(f[i]), f[N] if i+n >= N else zero)
            length = min(n, N-i)
            for t in (-1, 1):
                d = length+t  # includes d=0 at the last base i=N-1
                slack = add(edge(i, d, -t), edge(n-length, d, t))
                check(slack == add(scale(2, E), scale(t, add(f[n+2*t], neg(h)))),
                      ('circular increment', n, i, t))
                rows[t].append(slack)
        for t in rows:
            k = n+2*t
            avg = scale(F(1, N), add(*rows[t]))
            check(avg == add(limit, scale(t, add(f[k], scale(-k, a)))), ('HV17', k, t))
            bounds[k, t] = avg

    # Both sides of all interior integer ties, including the exact ties.
    V = add(limit, a, U, eps, eps)
    for j, delta in product(range(16, 23), (-1, 0, 1)):
        s = j+F(delta, 97)
        l, r = ceil(s)-1, floor(s)+1
        check(4 <= l < s < r <= N-4 and r-1 <= s <= l+1, 'strict flag thresholds')
        lower = add(add(S, neg(L), eps), add(lo, eps), add(L, neg(C), neg(f[l]), neg(lo), U),
                    bounds[l, 1], scale(1+l-s, a))
        upper = add(add(L, neg(S)), add(eps, neg(hi)), add(hi, neg(L), C, f[r], U),
                    bounds[r, -1], scale(1+s-r, a), eps)
        err = add(S, neg(C), scale(-s, a))
        check(lower == add(V, err) and upper == add(V, neg(err)), ('HV18', s))
    print('HV16–18: 928 circular increments, 21 threshold pairs including 7 ties')


def transitions():
    g, h = ('G', 0), ('G', 1)
    b, c = (primitive([g], i, A, P)[1] for i in (0, 1))
    p2 = mul(P, P)
    residues = list(product((0, 1), repeat=4))
    for u, x in product(residues, repeat=2):
        # Contract the actual output row against [[1-u,x],[x,u]].
        y = plus(mul(b, plus(mul(b, plus(ONE, neg(u))), mul(c, x))),
                 mul(c, plus(mul(b, x), mul(c, u))))
        diff = plus(y, neg(u))
        check(tuple(t % 2 for t in diff) == (1, 0, 1, 0), ('HV19', u, x))

    # First two G columns prepare the fresh v's. Check the entire Spin
    # Gram matrix at the same port before and after one extra G.
    word = [g, h, ('SourceI', 0, 6, 7), g, h, h, ('CX', 0, 1)]

    def prob(w):
        cols = [primitive(w, i << 6, A, P) for i in range(4)]
        for i, j in product(range(4), repeat=2):
            mass = [Z, Z]
            for k, v in cols[i].items():
                mass[k & 1] = plus(mass[k & 1], mul(v, cols[j].get(k, Z)))
            if i == j == 0:
                u = mass[1]
            check(plus(*mass) == (ONE if i == j else Z), 'Spin isometry')
            check(mass[1] == (u if i == j else Z), 'port effect')
        return u

    d = plus(prob(word+[g]), neg(prob(word)))
    check(d != Z and all((i-j) % 2 == 0 for i, j in zip(d, p2)), 'port difference')
    # d(a)d(-a)=r+s*p. The other pair has product r-s-s*p.
    r, y, s, z = mul(d, (d[0], -d[1], d[2], -d[3]))
    norm = r*r-r*s-s*s
    check(y == z == 0 and norm == -724879, 'HV20 norm')
    # D>2, m=4 for the longer word (two births excluded). The real
    # conjugate is bounded by 1 by isometry, even after a ↦ -a.
    bound = abs(r-s)+abs(s)
    check(bound < 4*2**(8*4+8), 'HV20 complex pair')
    check(bound < abs(norm)*4*2**8, 'HV20 separation even at m=0')
    print('HV19–20: 256 residue pairs, both Spin effects, norm', norm)


if __name__ == '__main__':
    gates = Counter(literal(loop))
    check(gates == Counter(literal(reference)), 'addressed inventory')
    counts = Counter(g[0] for g in literal(loop))
    check(counts == {'G': 156, 'CX': 1144, 'SourceI': 312}, 'literal stages')
    print(dict(counts), 'stages:', sum(counts.values()))
    verify(A, P)
    verify(P, mul(P, P))
    archive()
    thresholds()
    transitions()
