"""Exact nonunitary affine blocks of fully reversible golden/XOR commands.

All scalars in Z[a]. A fifth data bit holds the parity of the four
letters in the two five-column codes. Positive and rejected sectors
are retained. The dense angle used below is just 64 times the golden
angle, with either sign. There is no fitted displacement matrix.
"""
from functools import lru_cache
from check_golden_boost import (
    I, Z, J, D, ID, SLOTS, OTHER, add, mul, minus, scale, prod, power, rot, xor,
    adjoint, linear, product, chain, check, run, inverse, turn, parity_check, inner,
)
from check_boost_planes import controlled, PAIRS, word, expected, measure


def bits(i):
    return [k for k in range(4) if (i >> k) & 1]


def parity(i):
    return len(bits(i)) % 2


def wire(n):
    return n ^ (16*parity(n))


def pulses(t, target):
    # t[n] is the list of requested turn counts, in units of 16 golden
    # turns. Each coefficient is an integer sum of signed slot reuses.
    coeff = [sum((-1)**parity(n & mask)*t[n] for n in range(16)) for mask in range(16)]
    for n in range(16):
        check(sum((-1)**parity(n & m)*v for m, v in enumerate(coeff)) == 16*t[n],
              "Walsh encoder")
    return [g for m, v in enumerate(coeff) if v for g in controlled(v, bits(m), target)]


def read(word, wires):
    parity_check(word)
    inputs = [{i: I} for i in wires]
    cols = [run(word, x) for x in inputs]
    for i, col in enumerate(cols):
        check(run(inverse(word), col) == inputs[i], "all flags return")
        for j, other in enumerate(cols):
            check(inner(col, other) == (I if i == j else Z), "all failure labels paid")
    for col in cols:
        check(all(k >= 32 or k in wires for k in col), "no departure from parity code")
    return [{j: x[v] for j, v in enumerate(wires) if v in x} for x in cols]


def amp(n):
    c, s = turn(14)
    u, v = turn(n)
    x, y = mul(c, u), mul(s, v)
    return (minus(mul(x, x), mul(y, y)), add(mul(x, x), mul(y, y)),
            scale(2, mul(x, y)))


@lru_cache(None)
def translate(i, n):
    k = 15 ^ (1 << i)
    js = J[1 << i][k][0]
    signs = [1 if x == 0 else js if x == 15 else 1 for x in range(16)]
    same = [1 if x in (0, 15) else -1 for x in range(16)]
    # First two selectors only compensate the diagonal. The two
    # equal XOR copies mark the cross terms without altering ZC8.
    f = rot(n, 5)+pulses([-r*(n//16) for r in same], 6)
    f += xor([5, 6], 7)+xor([5, 6], 8)+rot(-14, 5)+rot(-14, 6)
    # Use fresh flags for the directed motion. The previous flags
    # never change again, even when their mark is not zero.
    m = pulses([r*(n//16) for r in signs], 5)
    m += pulses([s*r*(n//16) for s, r in zip(signs, same)], 6)
    m += xor([5, 6], i)+xor([5, 6], 4)+rot(-14, 5)+rot(-14, 6)
    wires = [wire(x) for x in range(16)]
    # Matrix multiplication of success blocks is valid only with disjoint
    # fresh flags. The separate full columns above include the failures.
    a, b = read(f, wires), read(m, wires)
    actual = product(b, a)
    dm, dp, v = amp(n)
    ref = linear((mul(dm, dp), ID))
    ref[0][1 << i] = mul(dm, v)
    ref[15][k] = scale(js, mul(dm, v))
    check(actual == ref, "one-sided response on both five-column inputs")
    check(all(not (set(actual[x])-{x}) for x in range(1, 15)), "no reverse signal")
    if i == 2 and n == 64:
        # For one direction independently check the complete combined
        # circuit, with all six ancillary bits still present at the end.
        def move(j):
            return j+4 if j >= 5 else j
        whole = f+[(op, move(s) if op == "X" else s, move(d)) for op, s, d in m]
        check(read(whole, wires) == actual, "separate and simultaneous flag formulas")
    return actual


@lru_cache(None)
def units(r, s):
    t = [r if x == 0 else s if x == 15 else -r if x in SLOTS else
         -s if x in OTHER else 0 for x in range(16)]
    ops = []
    for b in (5, 6):
        ops += rot(14, b)+pulses([i//16 for i in t], b)
    mat = read(ops, [wire(x) for x in range(16)])
    for i, n in enumerate(t):
        check(mat[i] == {i: power(turn(14+n)[0], 2)}, "unconditional ratio port")
    return mat


def all_axes():
    f = [translate(i, 64) for i in range(4)]
    b = [translate(i, -64) for i in range(4)]
    dm, dp, _ = amp(64)
    for i in range(4):
        check(product(f[i], b[i]) == linear((prod(dm, dp, dm, dp), ID)), "opposite displacement")
        check(adjoint(f[i]) != b[i], "marked transpose is not opposite displacement")
        for j in range(i):
            check(product(f[i], f[j]) == product(f[j], f[i]), "translating the same origin")
    # Two angles are different. Reverse the ruler by swapping the two
    # operands, retaining every attenuation.
    u, v = units(64, -128), units(-64, 128)
    g = product(u, v)
    for keys, n in ((SLOTS, 64), (OTHER, -128)):
        for x in keys:
            check(g[x] == {x: power(amp(n)[0], 2)}, "reciprocal unit factors")
    # Six real planes measured on the same work words. Nonzero powers
    # vary with the label. Reverse commands use the reverse ORDER too.
    a, d = [], []
    for i, j in PAIRS:
        a.append(measure(word(i, j, 4, -8, 14)))
        d.append(measure(word(i, j, -4, 8, 14)))
        check(a[-1][0] == expected(i, j, 64, 14)[0], "old scalar")
        check(a[-1][15] == expected(i, j, -128, 14)[15], "second scalar")
    left = chain(*f, u, *a, *f)
    right = chain(*b, *d[::-1], v, *b)
    for keys, n in ((SLOTS, 64), (OTHER, -128)):
        weight = prod(power(mul(dm, dp), 16), power(amp(n)[0], 8), power(amp(n)[1], 6))
        for x in keys:
            check(set(left[x]) <= set(keys) and set(right[x]) <= set(keys),
                  "affine support")
            check(product(right, left)[x] == product(left, right)[x] == {x: weight},
                  "full affine reversal at the actual weight")
    check(adjoint(left) != right, "preparation reversal is not physical reverse transport")
    print("PASS exact two-sided affine edge, both homogeneous blocks, payment of six shift flags.")


if __name__ == "__main__":
    all_axes()
