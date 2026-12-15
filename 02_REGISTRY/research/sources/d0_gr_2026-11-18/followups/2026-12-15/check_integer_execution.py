"""KH. Integer gross costs, clock parity, carried effects, selector and archive."""
from itertools import product

from check_coherent_copy import (
    add, effect, f, mul, need, neg, one, transport, verify_charges,
)


def norm(u):
    m, a, n, b = u
    need(a == b == 0, "coefficient in Z[p]")
    return m*m-m*n-n*n


def units():
    for d in range(-40, 41):
        denom = add(one, f.ap(2*d))
        need((abs(norm(denom)) == 1) == (abs(d) == 1), "JY14d")
    # The two equal h_3 enter with opposite signs without KH8.
    u = add(one, f.ap(6))
    need(abs(norm(u)) == 4 and abs(norm(mul(u, u))) == 16, "nonunit")
    # Represent a residue m + n*h_3 by (m mod 2, n).
    for i, j in product(range(2), repeat=2):
        for layer in range(2):
            left = (1+i, 0) if layer == 0 else (-(1+i), -1)
            right = (-(1+j), -1) if layer == 0 else (1+j, 0)
            need((left[0]+right[0]+3*(i ^ j)) % 2 == 0 and
                 left[1]+right[1]+1 == 0, "unaligned example")
        for exchanged in (0, 1):
            length = 1 + (i ^ j ^ exchanged)
            after = (1+j) ^ (1-exchanged)
            need((1+i+length+after) % 2 == 0, "priority required")


def identity(n, u, v, w):
    a, b, c = [f.cx(n, i, j)[0] for i, j in ((u, v), (v, w), (u, w))]
    pad = [a, b, a, b, c]
    need(f.serial(pad) == f.eye(n), "five paid controls, all columns")
    return pad


def align(body, pad):
    out = []
    for g in reversed(body):
        if len(g.cols[0]) == 2 and len(out) % 2:
            out.extend(reversed(pad))
        out.append(g)
    out.reverse()
    need(all((len(out)-i-1) % 2 == 0
             for i, g in enumerate(out) if len(g.cols[0]) == 2), "KH4 parity")
    need(f.serial(body) == f.serial(out), "identity on the entire input")
    return out


def H(j, n):
    return (n+bin(j//4).count("1")) % 2


def short_word():
    e, x, b, r, t, n = 4, 8, 16, 32, 64, 128
    born = [f.birth(m)[0] for m in (e, x, b, r, t)]
    C = lambda u, v: f.cx(n, u, v)[0]
    G = lambda u: f.golden(n, u)[0]
    sign = [f.source(n)[0]]*2
    forward = [C(x, e), G(e), C(x, e), G(e), G(e)]
    inverse = []
    for gate in reversed(forward):
        inverse.extend(sign+[gate]+sign if gate == G(e) else [gate])
    need(f.serial(inverse) == f.serial(forward).adj(), "paid inverse")
    enc = [C(r, t), G(t), C(r, t)]
    first = forward+[C(e, r)]
    plain = first+sign+inverse+enc
    extra = [C(e, b)]
    better = first+extra+sign+inverse+[G(b)]+enc
    U = f.serial(forward+extra+inverse+[G(b)])
    need(f.serial(plain+[U]) == f.serial(better), "transport on every column")
    need(all((i ^ j) & (r+t) == 0 for j, col in enumerate(U.cols)
             for i in col), "reader sectors")
    Q = effect(f.serial(born+forward), e)
    q = add(f.ap(4), mul(f.ap(6), Q.cols[0][0]))
    recovery = [G(b), C(r, b), G(b), C(r, b), C(b, e), C(b, e)]
    new = align(better+recovery, identity(n, b, x, e))
    for word in (plain, better, new):
        actual = f.serial(born+word)
        need(all(i & (r+t) != r+t for col in actual.cols for i in col), "no 11")
        need(effect(actual, r).cols == [{j: q} for j in range(4)], "KH11")
    need(transport(born+plain, 0)[0] is not None, "missing CX compensation")
    issue, bad = transport(born+first+extra+sign+inverse+enc, 0)
    end = [H(j, 5) for j in range(n)]
    need(issue is None and bad[-1] != end, "missing final G compensation")
    word = born+new
    issue, layers = transport(word, 0)
    need(issue is None and layers[-1] == end, "all open arrows")
    size, edges = verify_charges(word, layers, 0)
    print("KH clock:", len(word), "steps,", size, "coordinates,", edges, "arrows")
    return q


def archive():
    # The real handoff with its new wire, keeping an arbitrary old input.
    a, q, n = 4, 8, 16
    J = f.birth(q)[0]
    swap = [f.cx(n, i, j)[0] for i, j in ((a, q), (q, a), (a, q))]
    actual = f.serial([J]+swap)
    for j, col in enumerate(actual.cols):
        name = (j % 4) + (q if j & a else 0)
        need(col == {name: f.a, name+a: f.p}, "AD3 on all columns")
    issue, layers = transport([f.birth(a)[0], J]+swap, 0)
    need(issue is None and layers[-1] == [H(j, 2) for j in range(n)], "AD2")
    need(f.serial([f.birth(a)[0], J]+swap) == f.serial([f.birth(a)[0], J]),
         "preserve canonical bra")

def comparator():
    # Original seven calls, eight words, each uses nine actual controls.
    labels = (3, 5, 6, 9, 10, 12, 17, 18)
    pairs = ((0, 2), (1, 3), (0, 3), (1, 2), (4, 6), (5, 3), (4, 3), (5, 6))
    for w in product(range(2), repeat=7):
        expected = 4+(w[0]-w[1])*(w[2]-w[3])+(w[4]-w[5])*(w[6]-w[3])
        need(sum((w[i] & w[j]) ^ (l % 4 >= 2) for l, (i, j) in enumerate(pairs))
             == expected, "one common site, seven calls")
    digits = [bin(k).count("1") for k in range(512)]
    gray = [i ^ (i >> 1) for i in range(512)]
    count = 0
    for index, label in enumerate(labels):
        need(digits[label] == 2, "p^7")
        accept = {label*16+b for b in range(16) if (b == 15) ^ (index % 4 >= 2)}
        row = [sum((-1)**digits[s & x] for x in accept) for s in gray]
        # Low nine bits are the active coefficients of the controlling wires.
        # Bit 9 is the target coefficient. Bit 10 is the affine constant.
        mask = 1023
        for i, steps in enumerate(row):
            need(mask & 512 and mask & 511 == (511 ^ gray[i]), "G admissible")
            if steps < 0:
                # A routed Z routes back before G. Each transposition preserves
                # the two coefficients after its return, even if unequal.
                for z in (0, 1):
                    def swap(m):
                        for u, v in ((z, 9), (9, z), (z, 9)):
                            m ^= ((m >> v) & 1) << u
                        return m
                    need(swap(swap(mask)) == mask, "routed sign")
            mask ^= (steps % 2) << 10
            diff = gray[i] ^ gray[(i+1) % 512]
            need(digits[diff] == 1, "one actual CX")
            mask ^= diff
            count += abs(steps)
        need(mask == 1023, "KH9 cycle")
        for x in range(512):
            exponent = sum((-1)**digits[s & x]*k for s, k in zip(gray, row))
            need(exponent == 512*int(x in accept), "all selector columns")
    need(count == 5888, "actual G count")
    print("KH selector: 4096 controls and", count, "rotations")


if __name__ == "__main__":
    units()
    archive()
    comparator()
    short_word()
