"""Two selectors for all six planes. Exact physical pulses and charge parity.

Only G, its inverse and XOR from physical bits are used. The command ONE
is a separate occupied bit. All 64 columns of a two-selector gate are
checked, including nonblank selectors, then both five-column readings.
"""
from itertools import combinations
from check_golden_boost import (
    A, P, I, Z, ID, J, ONE, SLOTS, inner, product, mul, add, scale,
    check, adjoint, prod, turn, xor, rot, inverse, parity_check, run,
    measure, minus, sector, linear, SQRT5, PS,
)


PAIRS = list(combinations(range(4), 2))


def controlled(n, mask, target):
    return xor(mask, target)+rot(n, target)+xor(mask, target)


def register(t, r, target):
    # t and r are independently loaded multiples of four elementary angles.
    # Each integer here means repetitions of the same stored slot.
    ops = rot(8*(t+r), target)
    for i in range(4):
        ops += controlled(3*(t-r), [i], target)
        ops += controlled(r-t, [k for k in range(4) if k != i], target)
    return ops


def code(x):
    signs = [1-2*((x >> i) & 1) for i in range(4)]
    return (3-(-1)**bin(x).count("1"))*sum(signs)


def word(i, j, n, s, alpha):
    gap = list(range(i+1, j))
    first = [ONE, i, j]+gap if i == 0 else [j]+gap
    second = gap if i == 0 else [i, j]+gap
    ops = []
    for k, mask in ((4, first), (5, second)):
        pulse = rot(n, k) if s is None else register(n, s, k)
        ops += xor(mask, k)+pulse+xor(mask, k)
    ops += xor([4, 5], i)+xor([4, 5], j)
    ops += rot(-alpha, 4)+controlled(-alpha, [] if not i else [j], 5)
    return ops


def full(word):
    parity_check(word)
    cols = [run(word, {i: I}) for i in range(64)]
    for i, a in enumerate(cols):
        check(run(inverse(word), a) == {i: I}, "inverse on all 64 columns")
        for j, b in enumerate(cols):
            check(inner(a, b) == (I if i == j else Z), "complete charge space")
    return [{i: v for i, v in a.items() if i < 16} for a in cols[:16]]


def expected(i, j, n, alpha):
    # Direct exterior lift of the two-dimensional matrix. All entries have
    # the same denominator, absorbed by the actual marked amplitude.
    c, s = turn(alpha)
    u, v = turn(n)
    x, y = mul(c, u), mul(s, v)
    sign = 1 if i == 0 else -1
    diag = add(mul(x, x), scale(sign, mul(y, y)))
    base = minus(mul(x, x), scale(sign, mul(y, y)))
    cross = scale(2, mul(x, y))
    check(minus(mul(diag, diag), scale(sign, mul(cross, cross))) == mul(base, base),
          "same exterior volume with both occupied")
    result = []
    for k in range(16):
        ni, nj = (k >> i) & 1, (k >> j) & 1
        col = {k: base if ni == nj else diag}
        if ni != nj and cross != Z:
            order = (-1)**sum((k >> a) & 1 for a in range(i+1, j))
            col[k ^ (1 << i) ^ (1 << j)] = scale(order*(sign if nj else 1), cross)
        result.append(col)
    return result


def check_directions():
    # Quotient out the changes of pre/post signs giving identical branches.
    # At each word the two single-selector amplitudes are x*y*e and x*y*f.
    modes = set()
    for s in (1, -1):
        for x in (1, -1):
            for y in (1, -1):
                diag = s*x*y
                if x+y:
                    check(diag == s and abs(x+y) == 2, "odd response sign")
                else:
                    check(diag == -s, "even cancellation")
        for left in (-1, 1):
            for right in (-1, 1):
                if (5+s)**2-20*left*right == (5-s)**2:
                    check(left*right == s, "fixed two-letter sector")
                    modes.add((s, left, right))
    check(len(modes) == 4, "two modes and their inverses")
    # Equal labels would have only one independent control.
    check([code(i) for i in range(16)] ==
          [(8, 8, 0, -8, -8)[bin(i).count("1")] for i in range(16)],
          "one- and three-bit control characters")
    check(mul(SQRT5, PS) == add(P, mul(PS, P)), "fixed calibration")


def verify():
    check_directions()
    for i, j in PAIRS:
        for n, s, alpha in ((1, None, 1), (4, None, 14), (0, 4, 14), (4, -4, 14)):
            w = word(i, j, n, s, alpha)
            a = full(w) if s == 4 else measure(w)
            first = expected(i, j, n if s is None else 16*n, alpha)
            second = expected(i, j, n if s is None else 16*s, alpha)
            middle = expected(i, j, n if s is None else 8*(n+s), alpha)
            for q in range(16):
                g = bin(q).count("1")
                check(a[q] == (first if g < 2 else second if g > 2 else middle)[q],
                      "all sixteen literal marked columns")
            check(sector(a, False) == sector(first, False) and
                  sector(a, True) == sector(second, False),
                  "independently chosen physical frames")
            if s is None:
                check(product(a, J) == product(J, a), "tied frame")
            if s is not None:
                check(sector(a, False) != sector(a, True), "two actual controls")
            if n == alpha == 1 and i == 0:
                d = prod(P, P, P)
                check(a[1][1] == prod(d, SQRT5) and a[1][1 << j] == scale(2, d),
                      "golden fixed boost")
        empty = measure(word(i, j, 0, 0, 14))
        d = mul(turn(14)[0], turn(14)[0])
        check(empty == linear((d, ID)), "flat amplitude on *all* sixteen axes")
    # The other 6 basis columns are kept in the Gram test, never traced
    # away from the price and never mistaken for controls of the two frames.
    check(len(set(SLOTS) | {x ^ 15 for x in SLOTS}) == 10, "two affine channels")
    print("PASS 6 planes, 24 words, 6 full 64-column inverses, all mark and failure outputs.")


if __name__ == "__main__":
    verify()
