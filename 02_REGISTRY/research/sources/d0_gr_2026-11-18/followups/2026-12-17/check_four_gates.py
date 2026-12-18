"""All 65536 basis inputs of a four-name amplitude, exact over Z[sqrt(p)].

Marking selects a matrix block without renormalizing it. All other
columns and the reverse use the same reversible circuit.
"""
from itertools import product
from collections import Counter
from math import sqrt

# Ring a^4 = 1-a^2, a=sqrt(p). All tuple products reduce in this basis.
zero = (0, 0, 0, 0)
one = (1, 0, 0, 0)
a = (0, 1, 0, 0)
p = (0, 0, 1, 0)


def add(x, y):
    return tuple(s+t for s, t in zip(x, y))


def neg(x):
    return tuple(-s for s in x)


def mul(x, y):
    q = [0]*7
    for i, s in enumerate(x):
        for j, t in enumerate(y):
            q[i+j] += s*t
    for i in (6, 5, 4):
        q[i-4] += q[i]
        q[i-2] -= q[i]
    return tuple(q[:4])


def power(x, n):
    r = one
    for _ in range(n):
        r = mul(r, x)
    return r


def need(ok, why):
    if not ok:
        raise ValueError(why)


G = ((a, neg(p)), (p, a))


def rotate(k):
    c, s = one, zero
    for _ in range(abs(k)):
        c, s = add(mul(a, c), neg(mul(p, s))), add(mul(p, c), mul(a, s))
    if k < 0:
        s = neg(s)
    need(add(mul(c, c), mul(s, s)) == one, "rotation")
    return c, s


def filter_row(n):
    if n.bit_count() % 2 == 0:
        return zero
    # Three times [G^2 followed by one X^b G X^b for each bit b].
    angle = 3*(2+sum(1-2*((n >> i) & 1) for i in range(4)))
    return rotate(angle)[1]


def phase(u, v):
    # Input u, final u xor v on the first ancillary line.
    # Input zero, final 1-v on the other. Zero flags after XOR.
    return mul(G[u ^ v][u], G[1-v][0])


def name(n):
    return ((n >> 1) ^ (n >> 3)) & 1 | (((n >> 2) ^ (n >> 3)) & 1) << 1


def main():
    for u, v in product(range(2), repeat=2):
        need(phase(u, v) == mul(a, p if u*v == 0 else neg(p)), "phase sign")
    guard = [filter_row(n) for n in range(16)]
    amp = rotate(12)[1]
    need(amp != zero and all((guard[n] == amp if n.bit_count() == 1
                              else guard[n] == zero) for n in range(16)), "weight filter")
    base = mul(mul(power(amp, 4), mul(a, p)), mul(power(a, 12), power(p, 4)))
    need(base != zero, "positive gain")
    count = Counter()
    for rows in product(range(16), repeat=4):
        xor = rows[0] ^ rows[1] ^ rows[2] ^ rows[3]
        old = all(n.bit_count() == 1 for n in rows)
        if xor == 15 and not old and all(n.bit_count() % 2 for n in rows):
            count["parity_leak"] += 1
        if xor != 15 or any(guard[n] == zero for n in rows):
            need(not old or len(set(rows)) < 4, "lost permutation")
            continue
        labels = list(map(name, rows))
        need(sorted(labels) == list(range(4)), "false confirmation")
        x, y = labels[0] ^ labels[1], labels[0] ^ labels[2]
        # Masks 23 and 25 in the order 1,x0,x1,y0,y1 with 1 in bit 4.
        u = 1 ^ (x & 1) ^ (x >> 1) ^ (y & 1)
        v = 1 ^ (x & 1) ^ (y >> 1)
        out = phase(u, v)
        for n in rows:
            out = mul(out, guard[n])
            for i in range(4):
                out = mul(out, G[(n >> i) & 1][0])
        inv = sum(m > n for i, m in enumerate(labels) for n in labels[i+1:])
        need(out == (neg(base) if inv % 2 else base), "wrong orientation")
        count[inv % 2] += 1
    need(count[0] == count[1] == 12 and count["parity_leak"] > 0, "lost sign")
    # Evaluate via the small original factors to avoid cancellation in Z[a].
    t = sqrt((sqrt(5)-1)/2)
    value = sum(c*t**i for i, c in enumerate(amp))**4 * t**23
    need(0 < 24*value**2 < 1, "row norm")
    print("65536 inputs, 24 signed permutations, leaks with parity alone", count["parity_leak"])
    print("exact coefficient", base, "amplitude", value, "gain", value**2)


if __name__ == "__main__":
    main()
