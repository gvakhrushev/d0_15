"""ZD. Exact H.1 tails, PE endpoint contrasts and finite IF transport.

Uses original gates and Z[a] arithmetic. Floating-point checks of complex
coordinates are separate from exact path and clock identities.
"""
from collections import Counter
from fractions import Fraction
from math import expm1, log1p, sqrt
from random import Random

from check_local_work import (B, S, a, add, compile_word, f, flags, models,
                              mul, need, neg, one, program, swap,
                              test_record, zero)
from check_prefix_endpoints import cell, enclosure, passive, transfer


def cx(i, j):
    return ("C", 4 << i, 4 << j)


D = cx(0, 1)
R = cx(0, 2)
E, F, J, K = [cx(i, j) for i, j in ((1, 0), (2, 0), (3, 0), (3, 1))]
dark = [R, R, S, D, E, S, F, S, D, D, E, S, J, S, S, K]
light = [R, F, S, K, R, S, E, S, D, D, D, S, E, S, S, J]
middle = [R, R, S, D, E, S, F, S, S, S, E, S, J, D, D, K]
words = (dark, light, middle)


def spin_sum(op):
    born = f.serial(compile_word([B]*4))
    return f.join(born.adj(), f.join(op, born))


def scale(n, s):
    return f.plain([{j: s} if s != zero else {} for j in range(n)], n)


def bitcount(x):
    return bin(x).count("1")


def signs(w):
    # Literal point paths. Return WORK, Spin power, activity and weight polynomial.
    data, coeff = [], [0]*9
    for initial in range(16):
        x, power, active = initial, 0, []
        for g in w:
            if g == S:
                active.append(x & 1)
                power += x & 1
            else:
                bit = int(bool(x & (g[1] >> 2)))
                active.append(bit)
                x ^= bit*(g[2] >> 2)
        need(power % 2 == 0, "central only on complete words")
        sign = (-1)**(power//2)
        coeff[bitcount(x)+bitcount(initial)] += sign
        data.append((x, sign, active))
    return data, coeff


def verify_tails():
    T, X, L = cell()
    xi = mul(f.ap(8), add(mul(f.ap(2), (4, 0, 0, 0)), neg(add(a, a))))
    need(xi != zero, "activity control must be visible")
    for w, c in zip(words, (zero, one, xi)):
        need(Counter(w) == Counter(dark) and len(w) == 16, "same complete inventory")
        need(w[-1][0] == "C", "last gate is a real CX")
        need(all(not any(flags([B]*4+w, d)) for d in models()), "no LW flip")
        ops = compile_word(w, 64)
        total = f.serial(ops)
        need(spin_sum(total) == scale(4, c), "all root columns")
        need(all(transfer(g, T, X, L) == g for g in ops), "PE13 both directions")
        data, poly = signs(w)
        need(all(total.cols[4*i+k] == {4*x+k: one if s == 1 else neg(one)}
                 for i, (x, s, _) in enumerate(data) for k in range(4)), "point formula")
        print("ZD: polynomial", poly)
    need([g[0] for g in dark] == [g[0] for g in light], "same types at each tick")
    d, poly = signs(dark)
    l, _ = signs(light)
    m, _ = signs(middle)
    need(poly == [1, 0, -1, 0, -2, 0, 1, 0, 1], "exact root relation")
    for i, (x, s, activity) in enumerate(d):
        need(x == m[i][0] and activity == m[i][2], "same activity and final address")
        need(l[i][:2] == (((i >> 1) & 3) | ((i & 1) << 2) | (i & 8), 1),
             "light permutation")
        need(x == sum((bitcount(i & mask) % 2) << j
                      for j, mask in enumerate((13, 11, 4, 8))), "dark permutation")
    return xi


def times_a(x):
    # F2[a]/(a^4+a^2+1), not its reduced field.
    return ((x << 1) & 15) ^ (5 if x & 8 else 0)


def minimum_width():
    for m in (1, 2, 3):
        n = 2**m
        for support in range(1 << (n-1)):
            t = [1]+[0]*(n-1)
            for d in range(1, n):
                if (support >> (d-1)) & 1:
                    t = [t[j] ^ times_a(t[j ^ d]) for j in range(n)]
            need(t[0] != 0, "possible smaller width in the full residue ring")
    need(times_a(10) == 1, "a is a unit")
    need(times_a(times_a(5)) ^ 5 == 4, "(1+a^2)^2=a^2")
    need(times_a(times_a(7)) ^ times_a(7) ^ 7 == 0 and 7 != 0,
         "keep nonzero nilpotents")


def in_place():
    # AD2 moves the whole old port, including unused and entangled inputs.
    A, E0 = program(4)
    _, R0 = program(16)
    n = 64
    hand = [B]+swap(4, n)+[B]*3
    g = f.serial(compile_word(hand, n))
    for j in range(n):
        old = (j & ~4) | ((j & 4) << 4)
        need(g.cols[j] == {old+4*(b & 1)+64*(b & 14): f.ap(4+bitcount(b))
                           for b in range(16)}, "AD2 on all 64 inputs")
    programs = [A, E0, R0]
    for w in words:
        # Bit 4 in WORK now contains the old port and is sealed.
        local = (4, 128, 256, 512)
        mapped = [S if v == S else ("C", local[v[1].bit_length()-3],
                                     local[v[2].bit_length()-3]) for v in w]
        seq = compile_word(hand+mapped, n)
        actual = f.serial(seq)
        for i, col in enumerate(actual.cols):
            need(all((i & 59) == (j & 59) and (i & 4)*16 == (j & 64)
                     for j in col), "spin, report, old references and sealed q")
        grown = [pr+seq for pr in programs]
        test_record(grown)
        birth = f.serial(compile_word([B]*8))
        for pr, new in zip(programs, grown):
            C = f.join(birth.adj(), f.serial(new))
            gram = f.join(C.adj(), C)
            k2 = passive(pr)
            if w == dark:
                k2 = zero
            if w == middle:
                xi = spin_sum(f.serial(compile_word(w, 64))).cols[0][0]
                k2 = mul(k2, mul(xi, xi))
            need(gram == scale(4, k2), "arbitrary prefix composition")
    lo, hi = enclosure(passive(A))
    z = Fraction(1, 2**20)
    need(4*z*lo > Fraction(806, 10**9) and
         4*z*hi/(1-z) < Fraction(807, 10**9), "absolute log gap on KA4")


def order_test():
    # Finite check of the letter-rename automorphism for the two-generator
    # truncation, independent of the exact all-length argument in ZD.
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"2026-12-16"))
    from check_memory_descent import generated, mul as group_mul, quat
    group = generated(2)

    def rename(g):
        return sum(((g >> i) & 1) << j for i, j in enumerate((1, 0, 5, 4, 3, 2)))

    need({rename(g) for g in group} == set(group), "whole regular orbit")
    need(all(rename(group_mul(i, j)) == group_mul(rename(i), rename(j))
             for i in group for j in group), "KJ6 order automorphism")
    need(group_mul(1, 2) != group_mul(2, 1), "noncommuting order control")
    # Include Q8, not just Spin. The central leaf sign is independent
    # of the paired WORK addresses and commutes with the prefix frames.
    states = {(x, q) for x in range(16) for q in range(-4, 5) if q}

    def move(g, st, sign=1):
        x, q = st
        if g == S:
            return x, quat(sign*(2 if x & 1 else 1), q)
        return x ^ ((g[2] >> 2) if x & (g[1] >> 2) else 0), sign*q

    for other in (light, middle):
        m = {st: st for st in states}
        for g, h in zip(dark, other):
            n = {move(g, u): move(h, m[u]) for u in states}
            need(set(n) == set(n.values()) == states, "stage permutation")
            need(all(n[move(g, u, -1)] == move(h, m[u], -1)
                     for u in states), "central leaves through whole frame")
            m = n
        need(any(m[x] != x for x in states), "terminal frame not fixed")
        need(all(m[x, -q] == (m[x, q][0], -m[x, q][1]) for x, q in states),
             "TECH and absorbing loop")
    # LW16, separately from the exact heat equality on the PE carrier.
    from math import factorial
    x = Fraction(2, 55)
    b = 2*Fraction(176*16, 359)*x**16/factorial(16)/(1-x*x)/(1-x/16)
    need(b < Fraction(71, 10**37), "both degrees in the cyclic model")


def double_block():
    # Chronological AD2 and three fresh births, twice. No second copy
    # of the old state is prepared. Passive contraction only at the end.
    q = Fraction
    x = q(2, 55)
    from math import prod
    for A in words:
        for B0 in words:
            totals = [zero]*4
            # 4 Spin columns with one live port assumed to start in v.
            for j in range(4):
                amps = {b: f.ap(1+b) for b in (0, 1)}
                bits = 1
                for block in (A, B0):
                    moved = {}
                    ops = compile_word(block, 64)
                    serial = f.serial(ops)
                    for old, val in amps.items():
                        # bit 0 becomes the fresh port, former bit 0 moves
                        # to the next retained coordinate.
                        saved = (old & ~1) | ((old & 1) << bits)
                        for fresh in range(16):
                            col = serial.cols[4*fresh+j]
                            (row, sign), = col.items()
                            need(row % 4 == j, "powered Spin")
                            y = row//4
                            dst = saved | (y & 1) | ((y >> 1) << (bits+1))
                            need(dst not in moved, "all records kept")
                            moved[dst] = mul(mul(val, f.ap(4+bitcount(fresh))), sign)
                    amps = moved
                    bits += 4
                for idx, amp in amps.items():
                    totals[j] = add(totals[j], mul(amp, f.ap(bits+bitcount(idx))))
            factors = [spin_sum(f.serial(compile_word(w, 64))).cols[0].get(0, zero)
                       for w in (A, B0)]
            need(totals == [mul(*factors)]*4, "literal double handoff")
    # Exact interaction and a hostile cross-charge. Use rational tariffs.
    signal, common = q(5, 23), q(7, 3)
    def gaps(delta):
        def price(i, j):
            return common + i*q(19, 3) + (2-j)*q(31, 5) - i*j*(signal-delta)
        return price(1, 0)+price(0, 1)-price(1, 1)-price(0, 0)
    need(gaps(0) == signal and gaps(signal) == 0, "an interaction can mask the signal")
    # Recover the determinant and derivative from four nonzero nodes.
    eig = [q(1, 3), q(0), q(4, 17), q(2, 9)]
    nodes = [q(1), x, x*x, x*x*x, q(0)]
    poly = [prod(1+t*v for v in eig) for t in nodes]
    value = poly[0]*sum(1/(1-t) for t in nodes[1:])
    for i, s in enumerate(nodes[1:], 1):
        value += poly[i]/(s-1)*prod((1-t)/(s-t) for j, t in enumerate(nodes)
                                    if j not in (0, i))
    need(value/poly[0] == sum(v/(1+v) for v in eig), "spectral calibration")



def crossed_switches():
    # HY2 twice on the SAME helpers. No second preparation.
    u = ([S, S, E, R, R, E, S, S], [S, S, E, S, S, E, R, R])
    A, by_event = program(4)
    _, by_head = program(16)
    n = 64
    hand = [B]+swap(4, n)+[B]*2
    passive7 = f.serial(compile_word([B]*7))
    paths, inventory, results = [], [], {}
    for i in range(2):
        for j in range(2):
            w = u[i]+u[j]+[E, E]
            data, _ = signs(w)
            paths.append([act for _, _, act in data])
            inventory.append(Counter(w))
            need(all(dst == x and sig == (-1)**((i ^ j)*((x >> 1) & 1))
                     for x, (dst, sig, _) in enumerate(data)), "phase-only difference")
            mapped = [S if v == S else ("C", 128, 4) if v == E
                      else ("C", 4, 256) for v in w]
            suffix = compile_word(hand+mapped, n)
            need(len(suffix) == 24, "no free suffix")
            all_pr = [A, by_event, by_head]
            test_record([pr+suffix for pr in all_pr])
            for pr in all_pr:
                C = f.join(passive7.adj(), f.serial(pr+suffix))
                value = mul(passive(pr), f.ap(12*(i ^ j)))
                need(f.join(C.adj(), C) == scale(4, value), "actual full Gram")
                if pr is A:
                    results[i, j] = value
    need(all(c == paths[0] for c in paths) and all(c == inventory[0] for c in inventory),
         "identical activity and inventory")
    lo, hi = enclosure(results[0, 0])
    low, high = enclosure(results[0, 1])
    need(4*(lo-high)/(2**20-1+hi) > Fraction(761, 10**9)
         and 4*(hi-low)/(2**20-1+low) < Fraction(763, 10**9),
         "strict preference reversal")



def actual_archive():
    # AP1: one actual AD2 followed immediately by two births. Test all
    # flags including the distinction between port at stop and at handoff.
    from math import factorial
    u = ([S, S, E, R, R, E, S, S], [S, S, E, S, S, E, R, R])
    for i in range(2):
        for j in range(2):
            end = u[i]+u[j]+[E, E]
            # In physical addresses, bit 1 is sealed, 2 and 3 are fresh.
            tail = [S if v == S else cx(2, 0) if v == E else cx(0, 3) for v in end]
            for first in ([], [("G", 4)], [S], [("G", 4), S]):
                hist = [B]+first
                word = hist+[B]+swap(4, 8)+[B, B]+tail
                Y = f.serial(compile_word(word))
                old = f.serial(compile_word(hist))
                for law in models():
                    eps = flags(hist, law)[0]
                    orient = flags(word, law)
                    need(orient == [eps, law["C"], 0, 0], "literal AP2")
                    def bra(bits):
                        v = f.serial(compile_word([B]*len(bits)))
                        mask = sum(t << (2+k) for k, t in enumerate(bits))
                        return f.plain([{k ^ mask: val for k, val in c.items()}
                                        for c in v.cols], len(v.dst)).adj()
                    prev = f.join(bra([law["C"]]), old)
                    d = add(f.ap(3), f.ap(3)) if eps else one
                    factor = mul(d, f.ap(6*(i ^ j)))
                    need(f.join(bra(orient), Y) == f.join(scale(4, factor), prev),
                         "ZD23 transported on every Spin column")
    x = Fraction(2, 55)
    limit = 2*Fraction(176*18, 359)*x**18/factorial(18)/(1-x*x)/(1-x/18)
    need(limit < Fraction(35, 10**42), "two LW heat traces after the last birth")



def numerical():
    # Complex live sectors, including zero and an antipode. Coordinates
    # of the two axes are chosen as first basis vectors.
    rng = Random(31)
    p0 = (sqrt(5)-1)/2
    z = 2**-20

    def norm(x):
        return sqrt(sum(abs(a)**2 for a in x))

    def unit(x):
        return [v/norm(x) for v in x]

    def vector():
        return unit([complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(4)])

    def chart(q, n, y):
        t = p0*sqrt(q/(1-q))
        e = (n[0].conjugate()*y).real
        L = t*e+sqrt(1-t*t*(abs(y)**2-e*e))
        x = [L*w-(t*y if i == 0 else 0) for i, w in enumerate(n)]
        need(abs(norm(x)-1) < 3e-15, "unit sphere")
        v = x[:]
        v[0] += t*y
        need(norm([w-w0 for w, w0 in zip(unit(v), n)]) < 2e-15, "inverse")
        alpha = sqrt(p0*(1-q))
        d = (x[0].conjugate()*y).real

        def b(a):
            return (1/(1-q)-t*a/q)/(1+t*a)

        need(b(-1)+1e-13 >= b(d) >= b(1)-1e-13 > 0, "positive collar")
        c = alpha*(x[0]+t*y)
        need(abs(c-alpha*L*n[0]) < 4e-16, "exact separation")
        return c, alpha*L, b(d)

    for i in range(256):
        n = vector()
        y = vector()[0]
        if i < 3:
            n, y = [i-1, int(i == 1), 0, 0], 1
        q = rng.uniform(p0*p0+.001, .48)
        c, s, b = chart(q, n, y)
        t = 1e-6
        plus, minus = chart(q+t, n, y)[0], chart(q-t, n, y)[0]
        need(abs((plus-minus)/(2*t)+b*c/2) < 4e-10, "full complex derivative")
        d, w, _ = chart(q+.01, n, y)
        need(w < s and abs(d*s-c*w) < 4e-16, "finite chord with zero allowed")
        h = .73*abs(c)**2
        gap = 4*log1p(z*h/(1-z))
        gain = -4*expm1(-gap/4)
        need(abs(gain-4*z*h/(1-z+z*h)) < 2e-21, "measured scalar gain")
        actual = -4*log1p(z*.73*(abs(d)**2-abs(c)**2)/(1-z+z*h))
        need(abs(actual+4*log1p(gain/4*((w/s)**2-1))) < 5e-21, "finite cost change")
    # Non-scalar: identical determinant does not force identical trace gain.
    a0 = Fraction(1, 4)
    spectra = [[a0, a0], [2*a0+a0*a0, Fraction(0)]]
    need(all((1+x)*(1+y) == (1+a0)**2 for x, y in spectra), "same gap")
    need(len({x/(1+x)+y/(1+y) for x, y in spectra}) == 2, "different gains")


if __name__ == "__main__":
    verify_tails()
    minimum_width()
    in_place()
    order_test()
    double_block()
    crossed_switches()
    actual_archive()
    print("ZD exact: width, 16 calls, double AD2, reversal, AP2, KA4/7, Q8 frames, order and LW16")
    numerical()
    print("ZD numerical: 256 complex charts, derivatives, contrasts and calibration")
