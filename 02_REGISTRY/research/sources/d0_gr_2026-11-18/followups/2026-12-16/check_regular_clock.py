"""VR. Exact tests in Z[a] with explicit common denominators. No sampling."""
from itertools import product

from check_complete_path_codes import ge
from check_cylinder_transfer import (a, add, all_inputs, execution, f, local,
                                     mul, need, neg, one, p, total, zero)


def bits(n):
    return list(product((0, 1), repeat=n))


def scalar(n, x=one):
    return tuple(n*t for t in x)


def dot(x, y):
    return total(mul(u, v) for u, v in zip(x, y))


def trans(A):
    return list(zip(*A))


def mm(A, B):
    need(len(A[0]) == len(B), "composition")
    C = trans(B)
    return [[dot(x, y) for y in C] for x in A]


def equal(A, B):
    return list(map(tuple, A)) == list(map(tuple, B))


def eye(n, scale=one):
    return [[scale if i == j else zero for j in range(n)] for i in range(n)]


def detail(mask, x, extra=0):
    # Same parity within a block. Norm squared is p^parity.
    t = f.ap(-2*((sum(mask)+extra)//2))
    for j, b in zip(mask, x):
        if j and not b:
            t = mul(t, neg(p))
    return t


def counter():
    old = bits(4)
    split = set(old[:8])
    words = [x+y for x in old for y in (bits(1) if x in split else [()])]
    mu = [f.ap(2*(len(w)+sum(w))) for w in words]
    need(total(mu) == one and len(words) == 24, "no rejected words")
    block = [[], []]
    for m in old:
        block[sum(m) % 2].append([detail(m, x) for x in words])
    for x in sorted(split):
        L = 4+sum(x)
        block[(L+1) % 2].append([detail((1,), w[4:], L) if w[:4] == x else zero
                                 for w in words])
    need([len(b) for b in block] == [12, 12], "parities")
    rt = add(one, scalar(2, p))
    need(mul(rt, rt) == scalar(5), "sqrt 5")
    v = [one]*6 + [rt]*6   # numerator over 6
    d = [add(scalar(6*int(i == 0)), neg(y)) for i, y in enumerate(v)]
    H = [[add(scalar(30*int(i == j)), neg(mul(x, y)))
          for j, y in enumerate(d)] for i, x in enumerate(d)]
    need(mm(H, H) == eye(12, scalar(900)), "reflection")
    rows = mm(H, block[0]) + [[scalar(30, x) for x in row] for row in block[1]]
    weighted = [[mul(t, x) for t, x in zip(mu, row)] for row in rows]
    gram = mm(weighted, trans(rows))
    want = eye(24, scalar(900))
    for i in range(12, 24):
        want[i][i] = scalar(900, p)
    need(gram == want, "full weighted Gram")
    amps = [total(row) for row in weighted]
    need(amps == [scalar(5, x) for x in v]+[zero]*12, "raw constant")
    # Lift the cycles and projections back to indicators (denominator 900).
    left = [row if i < 12 else [mul(f.ap(-2), x) for x in row]
            for i, row in enumerate(weighted)]
    shift = [6*(i//6)+(i+1) % 6 for i in range(24)]
    C = mm(trans([rows[i] for i in shift]), left)
    need(all(total(row) == scalar(900) for row in C), "invariant raw constant")
    need(any(not ge(x, zero) for row in C for x in row),
         "negative entry in the raw basis")
    for r in range(6):
        sub = list(range(r, 24, 6))
        proj = mm(trans([rows[i] for i in sub]), [left[i] for i in sub])
        need(scalar(6, dot(mu, [total(row) for row in proj])) == scalar(900),
             "six equal orthogonal components")
        need(any(proj[i][j] != zero for i in range(24) for j in range(i)),
             "not a raw event")


def sign(i, j):
    return (-1)**(bin(i & j).count("1"))


def encode(g, e, k):
    mask = (1 << k)-1
    return (e << k) | (g ^ (mask if e else 0))


def code(k):
    return [(e, g, encode(g, e, k)) for e in range(2) for g in range(1 << k)]


def walsh(k, perm, phase):
    # Numerator in the normalized Haar basis. 2^(k+1) is the denominator.
    n = 2 << k
    return [[sum(sign(i, encode(perm[g], e, k))*sign(j, x)*phase[g]
                 for e, g, x in code(k)) for j in range(n)] for i in range(n)]


def parity(M):
    return all(not t or sign(i ^ j, i ^ j) == 1
               for i, row in enumerate(M) for j, t in enumerate(row))


def intmm(A, B):
    C = trans(B)
    return [[sum(i*j for i, j in zip(row, col)) for col in C] for row in A]


def scaled(A, n):
    return [[n*x for x in row] for row in A]


def shift(x, y):
    # Dihedral group of order 8. High bit is reflection, then rotation mod 2.
    r, s = (x//2 % 2)+2*(x % 2), (y//2 % 2)+2*(y % 2)
    u = (r+(-1)**(x//4)*s) % 4
    return ((x ^ y) & 4) + 2*(u % 2) + u//2


def order():
    labels = list(range(8))
    need(shift(2, 4) != shift(4, 2), "noncommuting sample")
    perms = [[shift(g, y) for y in labels] for g in labels]
    A = [walsh(3, perm, [1]*8) for perm in perms]
    I = [[int(i == j) for j in range(16)] for i in range(16)]
    for g, P in enumerate(A):
        need(parity(P) and intmm(P, trans(P)) == scaled(I, 256), "orthogonal")
        need([row[0] for row in P] == [16]+[0]*15, "fixes the input")
        small = walsh(2, [z//2 for z in perms[g][::2]], [1]*4)
        need([row[::2] for row in P[::2]] == scaled(small, 2), "prefix")
        need(not any(any(row[1::2]) for row in P[::2]+trans(P)[::2]), "both maps")
        for h in labels:
            need(intmm(P, A[h]) == scaled(A[shift(g, h)], 16), "full action")
    for mask in (0, 2, 4, 6):
        chi = [sign(mask, g) for g in labels]
        K = walsh(3, labels, chi)
        need(parity(K) and intmm(K, K) == scaled(I, 256), "central correction")
        for g, P in enumerate(A):
            need(intmm(K, P) == scaled(intmm(P, K), chi[g]), "all columns")
    bad = [1]*8
    bad[0] = -1
    K = walsh(3, labels, bad)
    need(intmm(K, A[2]) != scaled(intmm(A[2], K), bad[2]), "non-character")
    raw = walsh(2, [1, 0, 2, 3], [1]*4)
    need(parity(raw), "paired encoding")
    need(not parity([[sum(sign(i, y)*sign(j, x)
                          for x, y in enumerate((1, 0, 2, 3)))
                      for j in range(4)] for i in range(4)]), "unpaired control")


def rigidity():
    # Coordinates of V* V j - j at one input. Unknown cost offsets
    # are included at both ends. Test birth and both square gate types.
    from check_cylinder_transfer import packet
    for gate in ("mono", "pair", "birth"):
        T = local(gate != "mono")
        cols = T.cols[:48]
        for x, y, ok in (([0]*6, [0]*6, True), ([2]*6, [2]*6, True),
                         ([1]*6, [2]*6, False), ([0]*5+[1], [0]*6, False),
                         ([0]*6, [0]*5+[1], False)):
            # Use only the logical input 0, even for the full square pair.
            v = [{j: mul(c, f.ap(x[i % 6]-y[j % 6])) for j, c in col.items()}
                 for i, col in enumerate(cols)]
            old = [t for t in packet for _ in range(6)]
            out = [total(mul(col.get(j, zero), t) for t, col in zip(old, v))
                   for j in range(len(T.dst))]
            back = [total(mul(c, out[j]) for j, c in col.items()) for col in v]
            need((back == old) == ok, "one-column response "+gate)
    # The unframed moment uses neither a residue measurement nor a
    # selected output residue. Preserve its denominator to test integrality.
    from check_cylinder_transfer import column
    for L in range(3, 7):
        values = []
        for r in range(6):
            s, V = column(r, L, False)[0]
            values.append(mul(V, f.ap(s-r)))
        numerator = total(values)
        need(numerator == add(scalar(6-L), scalar(L, f.ap(6))), "coarse moment")
        need(all(c % 6 == 0 for c in numerator) == (L in (3, 6)),
             "denominator test")
        if L == 4:
            need(numerator == scalar(2, add(scalar(4, p), neg(one))), "VR moment")
    # Field norm of (-1+4p)/3 is -11/9. Test sharp obstruction even
    # for any power-of-two normalization.
    need((-1)**2 + 4 - 16 == -11, "field norm numerator")
    for d in range(9):
        need((-11*4**d) % 9 != 0, "dyadic denominator does not help")


def clocks():
    from fractions import Fraction as Q
    from math import comb
    for i in range(-2, 9):
        num = total(f.ap(-2*(i+r)) for r in range(6))
        need(num == mul(f.ap(-2*i), add(scalar(20), scalar(12, p))), "degree sum")
        need(any(z % 3 for z in num), "nonintegral degree moment")
    # 6 residues and the noncommutative group of order 8 used above.
    M = 48
    for n in (8, 11, 16, 24):
        rem = [comb(n, j) % M for j in range(n+1)]
        eps = total(scalar(c, f.ap(2*(n+j))) for j, c in enumerate(rem))
        alpha = total(scalar(comb(n, j)-c, f.ap(2*(n+j))) for j, c in enumerate(rem))
        need(add(eps, alpha) == one and alpha != zero and eps != zero, "absolute mass")
        need(ge(scalar(M-1, f.ap(2*n-4)), eps), "geometric bound")
        # Orthogonal end coordinates in each orbit and in each pending word.
        # Active transfer (a,p), passive (1,0), pending transfer/passive 1.
        if n <= 11:
            active, waiting = [], []
            for j in range(n+1):
                u = f.ap(n+j)
                active.extend([u]*(comb(n, j)-rem[j]))
                waiting.extend([u]*rem[j])
            retained = add(dot([mul(a, x) for x in active],
                               [mul(a, x) for x in active]), dot(waiting, waiting))
            need(add(one, neg(retained)) == mul(alpha, mul(p, p)), "actual leakage")
            need(add(one, neg(mul(alpha, p))) != mul(alpha, mul(p, p)), "omitted flag")
    for z, al, s, x in product((Q(2, 3), Q(9, 10)), (Q(5, 6), Q(1)),
                               (Q(1, 2), Q(4, 5)), (Q(0), Q(1, 3), Q(1))):
        c = al*(1-z*s)/(1-z*al*s)
        diff = z*al/(1-z*al*x)-c*z/(1-z*x)
        need(diff == al*z*z*(1-al)*(s-x)/((1-z*al*x)*(1-z*al*s)*(1-z*x)),
             "resolvent calibration")
        need(abs(diff) <= al*z*z*(1-al)*abs(s-x)/((1-z)**2*(1-z*al*s)),
             "full contrast coefficient")


def sigma(t):
    return tuple((-x if i % 2 else x) for i, x in enumerate(t))


def parity_probe():
    # For every possible input parity mask on eight original words.
    b = [f.ap(3+sum(w)) for w in bits(3)]
    for mask in bits(8):
        h = dot(b, [scalar((-1)**s, sigma(t)) for s, t in zip(mask, b)])
        need(h != zero and all((x-y) % 2 == 0 for x, y in zip(h, one)), "twisted overlap")
    # Two births, CX(1,2), G(1). Both alternatives to 00 must be included.
    v = [a, p]
    born = {(x, y): mul(v[x], v[y]) for x, y in bits(2)}
    cx = {(x, y ^ x): t for (x, y), t in born.items()}
    for inp in (born, cx):
        res = {}
        for (x, y), t in inp.items():
            f.scatter(res, (x, y), mul(t, a))
            f.scatter(res, (x ^ 1, y), mul(t, neg(p) if x else p))
        need(total(mul(t, t) for t in res.values()) == one, "normalized word")
        q = mul(res[0, 0], res[0, 0])
        noisy = add(f.ap(4), mul(f.ap(6), q))
        need((sigma(noisy) == noisy) == (inp is born), "test with and without CX")
        if inp is cx:
            need(res[0, 0] == add(f.ap(3), neg(f.ap(6))), "two path amplitudes")
            need(ge(one, scalar(2, f.ap(6))), "q below a^6 = p^3 < 1/2")
    # Same word and marker with both births in the R2 input.
    u = [born[x] for x in bits(2)]
    row = [a, zero, zero, neg(p)]
    need(dot(row, row) == one, "sharp projector row")
    first = dot(row, u)
    sharp = mul(first, first)
    need(sharp != sigma(sharp) and sharp not in (zero, one), "same first moment")
    for base, gain in ((zero, one), (f.ap(4), f.ap(6))):
        Ru = [add(mul(base, x), mul(gain, mul(y, first))) for x, y in zip(u, row)]
        mean = dot(u, Ru)
        leak = [add(y, neg(mul(mean, x))) for x, y in zip(u, Ru)]
        var = mul(mul(gain, gain), mul(sharp, add(one, neg(sharp))))
        need(var != zero and dot(leak, leak) == var == add(dot(Ru, Ru), neg(mul(mean, mean))),
             "strict second moment gap including noisy effect")
    # Equal scalar readout is weaker than strong naturality.
    r = mul(f.ap(4), add(a, p))
    weak = dot(v, [r, r])
    need(weak != sigma(weak) and [r, r] != [mul(weak, x) for x in v],
         "weak compression is not an invariant line")
    # The parity criterion in a reachable graph does not require invertibility.
    need(all(sigma(t) == scalar((-1)**(x+y), t) for (x, y), t in born.items()),
         "birth labels")
    need(cx[0, 0] == p and cx[1, 0] == mul(p, p), "same parity before final G")



def original_words():
    from check_coherent_copy import program, test_record, transport
    old, by_event = program(4)
    _, by_head = program(16)
    words = (old, by_event, by_head)
    test_record(words)
    need([(len(w), transport(w, 0)[0]) for w in words] ==
         [(20, 12), (22, None), (22, 13)], "KA conflicts (zero based)")
    need(all(transport(w, 1)[0] is None for w in words), "half-charge control")


if __name__ == "__main__":
    counter()
    order()
    rigidity()
    clocks()
    parity_probe()
    original_words()
    all_inputs()
    execution()
    print("VR: 24 atoms, six projections, dihedral transport, full characters,")
    print("one-column rigidity, degree, probe, flag, calibration and KQ verified.")
