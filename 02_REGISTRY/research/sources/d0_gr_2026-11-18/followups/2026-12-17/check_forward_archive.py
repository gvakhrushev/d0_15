"""A fixed forward archive. Exact images of Z[a], a^4+a^2=1.

A nonzero modular determinant certifies a nonzero algebraic determinant.
Do not materialize the extremely long list of individual golden pulses.
The conditional star rotation is also checked by the actual CX mask circuit.
"""
from itertools import permutations, product
from math import isqrt

import numpy as np

P, A = 1000039, 629764
G = np.array([[A, -A*A], [A*A, A]], dtype=np.int64) % P


def need(test, msg):
    if not test:
        raise ArithmeticError(msg)


def eye(n):
    return np.eye(n, dtype=np.int64)


def times(*args):
    a = args[0]
    for b in args[1:]:
        a = a @ b % P
    return a


def power(a, k):
    out = eye(len(a))
    while k:
        if k & 1:
            out = times(out, a)
        k >>= 1
        a = times(a, a)
    return out


def stage(n, r, j, spin):
    out = eye(n)
    out[np.ix_([r, j], [r, j])] = spin
    return out


def cx(n, mask, bit):
    rows = np.array([i ^ (bit if bin(i & mask).count("1") % 2 else 0)
                     for i in range(n)])
    return eye(n)[rows]


def pulse(d, x, bit, k):
    # b is the high bit. Conjugate by actual flips at the selected controls.
    change = eye(2*d)[np.arange(2*d) ^ x]
    one = eye(2*d)
    spin = power(G, k)
    for v in range(2*d):
        if not (v & bit):
            one[np.ix_([v, v+bit], [v, v+bit])] = spin
    out = change.T
    for mask in range(2*d):
        if not (mask & bit):
            switch = cx(2*d, mask, bit)
            out = times(switch, one, switch, out)
    return times(change, out)


def parity_test(d, x, bit, k):
    names = np.arange(2*d)
    start = np.array([bin(i % d).count("1") % 2 for i in names])
    colors = start[names ^ x]
    for mask in range(2*d):
        if mask & bit:
            continue
        ids = np.argmax(cx(2*d, mask, bit), axis=0)
        before = colors[ids]
        need((before[names ^ bit] == 1-before).all(), "all golden arrows have both colors")
        # For each G the same-bit cost exponent is 1, a flip costs 2.
        # An even count returns the colors; an odd count exchanges them.
        colors = (before ^ (k & 1))[ids]
    need((colors[names ^ x] == start).all(), "initial and final information frames")
    need((start[names ^ d] == start).all(), "final archive toggle")


def schedule(d, bound):
    D = d*(d-1)//2
    gray = [j ^ (j >> 1) for j in range(d)]
    pairs = []
    for i in range(d-1):
        for j in range(d-1, i, -1):
            x, y = sorted(gray[j-1:j+1])
            bit = y ^ x
            need(bit & (bit-1) == 0 and x & bit == 0, "one Gray coordinate")
            pairs.append((x, bit))
    need(len(pairs) == D, "QR count")
    B = (2*D+4*bound)*D
    return [(x, bit, (8*B+1)*(2*D+1)**s) for s, (x, bit) in enumerate(pairs)]


def archive(d, bound, inspect, short=False):
    out = eye(2*d)
    length = 1
    for index, (x, bit, k) in enumerate(schedule(d, bound)):
        if short:
            k = index+1
        layer = stage(2*d, x, x+bit, power(G, d*k))
        if inspect:
            need(np.array_equal(layer, pulse(d, x, bit, k)), "mask circuit, including b=1")
        parity_test(d, x, bit, k)
        out = times(layer, out)
        length += d*k + d*(d.bit_length()-1) + 2*bin(x).count("1")
    r = out[:d, :d]
    flip = np.roll(eye(2*d), d, axis=0)
    need(np.array_equal(times(out.T, out), eye(2*d)), "orthogonality")
    return r, times(flip, out), length


def orbit(m):
    x = eye(len(m))[:, 0]
    cols = [x]
    for _ in range(len(m)-1):
        cols.append(times(m, cols[-1]))
    return np.stack(cols, axis=1)


def rank(a):
    a = a.copy()
    n = 0
    for j in range(a.shape[1]):
        hit = np.flatnonzero(a[n:, j])
        if len(hit):
            k = n+hit[0]
            a[[n, k]] = a[[k, n]]
            inv = pow(int(a[n, j]), -1, P)
            v = inv*a[n] % P
            a[n+1:] = (a[n+1:]-a[n+1:, j, None]*v) % P
            n += 1
    return n


def prefixes(d, bound):
    if d <= 4:
        signs = np.array(list(product((-1, 1), repeat=d)))
        for perm in permutations(range(d)):
            for s in signs:
                yield (s*eye(d)[list(perm)]) % P
        gates = [stage(d, i, j, g) for i in range(d) for j in range(i+1, d)
                 for g in (G, G.T)]
        for seq in product(range(len(gates)), repeat=bound):
            yield times(*(gates[k] for k in seq))
    else:
        rng = np.random.default_rng(934+d)
        yield eye(d)
        for _ in range(128):
            w = eye(d)
            for _ in range(bound):
                i, j = rng.choice(d, size=2, replace=False)
                w = times(stage(d, i, j, G), w)
            yield w


def test(d, bound):
    r, word, length = archive(d, bound, d <= 8)
    failed_simple = 0
    number = 0
    for w in prefixes(d, bound):
        number += 1
        m = times(word, np.kron(eye(2), w))
        c = times(w, r, w)
        z = np.zeros_like(c)
        need(np.array_equal(m, np.block([[z, w], [times(r, w), z]])), "actual order")
        need(not m[0, :d].any(), "archive preimage misses every original record")
        k, u = orbit(c), orbit(m)
        need(np.array_equal(u[:, ::2], np.vstack((k, z))) and
             np.array_equal(u[:, 1::2], np.vstack((z, times(r, w, k)))), "both parities")
        need(rank(k) == d and rank(u) == 2*d, "every mode reached")
        failed_simple += rank(orbit(times(w, w))) < d
    need(failed_simple > 0, "adverse control")
    print("d", d, "bound", bound, "programs", number, "deficient plain residues",
          failed_simple, "length bits", length.bit_length(), "slots", len(schedule(d, bound)))
    # A program informed of the suffix and free to be longer can defeat
    # the construction: R^(-1/2) exists in SO(d). A simpler unrestricted
    # example cancels any fixed, exposed suffix on the full 2d registers.
    need(rank(orbit(times(word, word.T))) == 1, "unrestricted suffix cancellation")
    need(rank(orbit(eye(d))) == 1, "repeat without a mixer")


def combined_words():
    """All words on four letters with up to three oriented G's.
    All intervening signed permutations are pushed to one end.
    We allow all coordinate planes even outside the charged subclass.
    """
    d = 4
    group = np.stack([(s*eye(d)[list(perm)]) % P for perm in permutations(range(d))
                      for s in np.array(list(product((-1, 1), repeat=d)))])
    generators = np.array([stage(d, i, j, g) for i in range(d) for j in range(i+1, d)
                           for g in (G, G.T)])
    m = eye(d)[None]
    layers = [m]
    for _ in range(3):
        m = (generators[:, None] @ m % P).reshape(-1, d, d)
        layers.append(m)
    plain = np.concatenate(layers)
    for i in range(0, len(plain), 48):
        yield (group[:, None] @ plain[i:i+48] % P).reshape(-1, d, d)


def missing(w, r):
    c = w @ r % P @ w % P
    one = c[:, :, 0:1]
    two = c @ one % P
    three = c @ two % P
    x, y, z = (u[:, 1:, 0] for u in (one, two, three))
    # Expand along the first column e0.
    minors = np.cross(y, z) % P
    return ((x*minors).sum(axis=1) % P == 0)


def short_certificate():
    r, _, length = archive(4, 3, True, short=True)
    need(length == 143, "every G, flip and CX paid")
    tested = 0
    for w in combined_words():
        need(not missing(w, r).any(), "short archive certifies all mixed words")
        tested += len(w)
    need(tested == 384*(1+12+12**2+12**3), "complete control count")
    print("short archive", length, "steps for", tested, "mixed programs")


def main():
    need(all(P % k for k in range(2, isqrt(P)+1)) and (A**4+A**2-1) % P == 0,
         "reduction field")
    need(np.array_equal(times(G.T, G), eye(2)), "golden matrix")
    for d, bound in [(2, 5), (4, 3), (8, 9), (16, 17)]:
        test(d, bound)
    short_certificate()
    print("PASS fixed forward clocks, all branches and protected archive preimage. GR_closed=false")


if __name__ == "__main__":
    main()
