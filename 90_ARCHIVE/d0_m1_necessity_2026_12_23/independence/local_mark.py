"""Check the old single-holder word and a second, paired, delivery.

The latter is an explicitly enlarged space. There are four further
golden letters, all occupied. No replacement of an old address, no
conditional normalization of a failed format. Each fibre uses the
original g and the original receiver. The expectation uses every fibre.
"""
from itertools import product

import numpy as np

from late import close, need, ones
from phase_word import block, charge, mv, U, neg, Z


def instructions():
    # r=1 is the reference BA. Mismatch then means AB. For r=0
    # exchange the two equal-length coordinates of the program.
    for r in range(2):
        key = {1: 2-r, 2: 1+r, 3: 3}
        receipts = []
        for used in range(2):
            ops = [(a, key[i], key[j]) for a, i, j in block(used)[:7]]
            for i in range(4):
                x = [Z]*4
                x[i] = U
                for step in ops:
                    x = mv(x, step)
                want = [Z]*4
                want[i] = neg(U) if used and i in (2-r, 3) else U
                need(x == want, "sign on the occupied name, including invalid BB")
            receipts.append(charge(ops, 16))
        need(receipts[0] == receipts[1], "same absolute coefficients, durations and prices")
    return len(receipts[0])


def hidden():
    for n, k in product(range(2, 6), repeat=2):
        for x, y, u, v in product(range(n), range(n), range(k), range(k)):
            results = {((x != a) ^ (y != a)) ^ ((u != b) ^ (v != b))
                       for a, b in product(range(n), range(k))}
            silent = (x == y and u == v) or (x != y and u != v and n == k == 2)
            need((results == {False}) == silent, "when can two local answers cancel always?")


def check(probe, tables, arithmetic):
    add, scale, power, mul = arithmetic
    hidden()
    arrows = instructions()
    p = probe.p
    x = np.arange(probe.width*probe.old, dtype=np.int32)
    wt = probe.weights
    ex = np.fromiter((16+ones(int(k)) for k in x), dtype=np.int32)
    g = np.array([[np.sqrt(p), -p], [p, np.sqrt(p)]])
    old = np.vstack([g[0], np.sqrt(wt[:, None])*g[1]])
    close(old[:, 0], probe.before, "old preparation")
    a, c = x >> 8 & 1, x & 1
    fmt = (1, 2)
    good = np.logical_and.reduce([np.isin((x >> k) & 3, fmt) for k in (2, 4, 6)])
    z = (x >> 2) & 3

    def mass(mask):
        costs = np.bincount(ex[mask])
        return add((0, 0), *(scale(int(w), power(i)) for i, w in enumerate(costs) if w))

    def receiver(flip):
        actual = old.copy()
        actual[1:][flip] *= -1
        return g.T @ (probe.origins @ (probe.handoff @ actual))

    def expect(matrix, r):
        close(matrix, np.eye(2)-2*r*np.outer(g[1], g[1]), "origin block after g")
        close(matrix[0, 1]**2, 4*p**3*r*r, "one wrong answer")
        close(1-matrix[0, 0]**2, 4*p*p*r*(1-p*p*r), "all refusals are included")

    base = receiver(np.zeros(len(x), dtype=bool))
    expect(base, 0.)
    rows = []
    for m, interior, wrong, claim, out, _ in tables:
        shift = 6-2*m
        I = good & interior & (z == 1)
        b = m ^ ((x >> 1 & 1)*wrong)
        h = (x >> shift) & 3
        u = I & (h == 2)
        mid = x ^ ((u & (a != c))*257)
        j = good & ((z ^ (3*((mid >> 8 == 11) != claim))) == 1)
        mark = (out >> shift) & 3
        mismatch = (h != mark) & I
        need(np.array_equal(mismatch, I & j & (m != b)), "same single-holder word")
        need(np.array_equal(out[out], x), "two forward returns, no decoding")
        for ref in (1, 2):
            before = (h == ref) | (h == 3)
            need(np.array_equal(before ^ before[out], j & (m != b)), "bare marker comparison")
            need(np.array_equal(mismatch, (I & before) ^ (I & before)[out]), "format extension")
        price = mass(mismatch)
        r = float(wt[mismatch].sum())
        expect(receiver(mismatch), r)
        close(r, price[0]+p*price[1], "single-holder mass", 1e-9)

        # For the paired control, t occupies the full alphabet AA,AB,BA,BB
        # in each of two more pairs. All 12 invalid combinations are idle.
        matrix = np.zeros((2, 2))
        total, exact = 0., (0, 0)
        count = 0
        for s in range(16):
            mu = p**(4+ones(s))
            t = s >> (2-2*m) & 3
            if (s & 3) not in fmt or (s >> 2) not in fmt:
                matrix += mu*base
                continue
            u = I & (h != t)
            y = x ^ ((u & (a != c))*257)
            # The actual first invocation reads the table at y.
            j = good & ((z ^ (3*((y >> 8 == 11) != claim))) == 1)
            marked = y ^ (j*(3 << (4+2*b)))
            s1 = s ^ (j*(3 << (2*b)))
            h1, t1 = marked >> shift & 3, s1 >> (2-2*m) & 3
            v = I & (h1 != t1)
            need(np.array_equal(v, u), "common changes cannot alter the XOR control")
            end = marked ^ ((v & (a != c))*257)
            need(np.array_equal(end >> 8, x >> 8), "old letter always restored")
            need(np.array_equal(ex[end], ex), "same prefix length")
            need(np.all((s1 == s) | ((s1 & 1)+(s1 >> 1 & 1)+(s1 >> 2 & 1)+(s1 >> 3)
                                     == ones(s))), "charged spectator length")
            # Do a second forward invocation on the output of the first.
            y1 = end ^ ((v & ((end >> 8 ^ end) & 1 != 0))*257)
            j1 = good & ((z ^ (3*((y1 >> 8 == 11) != claim))) == 1)
            need(np.array_equal(j1, j), "same returned issuing decision")
            back = y1 ^ (j1*(3 << (4+2*b)))
            need(np.array_equal(back ^ ((u & (a != c))*257), x)
                 and np.all(s1 ^ (j1*(3 << (2*b))) == s), "all twenty letters back")
            event = I & j & (b != m)
            need(np.array_equal(h != h1, t != t1), "two bare signs would cancel")
            # All 16 choices, as equality of two-bit statements made
            # by each holder on its own record. No selector on B.
            for i, k, l, n in product((0, 1), (1, 2), (0, 1), (1, 2)):
                early = ((m != i) | (h != k)) ^ ((m != l) | (t != n))
                late = ((m != i) | (h1 != k)) ^ ((m != l) | (t1 != n))
                actual = I & (early ^ late)
                need(np.array_equal(actual, (i != l) & event), "addressed questions")
                if (i, k, l, n) == (0, 2, 1, 2):
                    matrix += mu*receiver(actual)
            count += int(event.sum())
            total += mu*float(wt[event].sum())
            exact = add(exact, mul(power(4+ones(s)), mass(event)))
        need((count > 0) == (interior and wrong), "survives the shared update")
        close(total, exact[0]+p*exact[1], "paired mass", 1e-9)
        need(exact == mul(scale(4, power(6)), price), "only the four valid spectator words")
        expect(matrix, total)
        rows.append({"m": m, "claim": claim, "inside": interior, "wrong": wrong,
                     "paired_count": count, "mass": exact, "single_mass": price,
                     "loss": 4*p*p*total*(1-p*p*total), "alarm": 4*p**3*total**2})
    return {"local_mark": {"extra_letters": 4, "arrows": arrows, "rows": rows}}
