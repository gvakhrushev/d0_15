"""AP. Exact transfer at a live port, four real AD2 stages, LW clocks."""
from fractions import Fraction as Q
from math import factorial
from check_local_work import (B, G, C, S, TYPES, a, p, f, compile_word, flags,
                              inverse, models, need, return_map, program, swap,
                              test_record, effect, one, zero, mul, add, neg, power)
from check_return_selection import ge


def sq(x):
    return mul(x, x)


def scalar(n, x):
    return f.plain([{i: x} if x != zero else {} for i in range(n)], n)


def telescope(bits):
    # Actual factors in address order, Spin is the low pair of bits.
    cols = [{} for _ in range(4)]
    for j in range(4 << len(bits)):
        k = sum(1+((j >> (2+i) & 1) ^ b) for i, b in enumerate(bits))
        cols[j % 4][j] = f.ap(k)
    return f.plain(cols, 4 << len(bits))


def writer(ctrl):
    w = [B]*4+[G]*3+[("C", 4, 16), ("C", ctrl, 8)]+[S]*4+[G]*3+[
        S, S, ("G", 8), ("C", 16, 32), ("G", 32), ("C", 16, 32)]
    need(compile_word(w) == program(ctrl)[1], "the original KA7")
    return w


def handoff():
    # Old input arbitrary, including unknown dirty columns and Spin.
    q = 16
    transfer = [B]+swap(4, q)
    U = f.serial(compile_word(transfer, q))
    for j, col in enumerate(U.cols):
        k = (j & ~4) + (q if j & 4 else 0)
        need(col == {k: a, k+4: p}, "all-column archive swap")
    for d in models():
        for b in (0, 1):
            for other in (0, 1):
                bits = [b, other, d["C"]]
                restricted = f.join(telescope(bits).adj(), U)
                c = one if b == 0 else add(mul(a, p), mul(a, p))
                need(restricted == f.join(scalar(4, c),
                     telescope([d["C"], other]).adj()), "moving port row")

    # Two actual KA7 with chronological addresses, no touching sealed q.
    w, u = writer(4), writer(16)
    test_record([program(4)[0], compile_word(w), compile_word(u)])
    mapping = {4: 4, 8: 128, 16: 256, 32: 512}
    body = [(g[0],)+tuple(mapping[t] for t in g[1:]) for g in u[4:]]
    full = w+[B]+swap(4, 64)+[B]*3+body
    Y = f.serial(compile_word(full))
    X1, X2 = (f.serial(compile_word(t)) for t in (w, u))
    for d in models():
        e = flags(full, d)
        need(e == [0]*4+[d["C"]]+[0]*3, "gap count across the seam")
        first = f.join(telescope([d["C"], 0, 0, 0]).adj(), X1)
        last = f.join(telescope([0]*4).adj(), X2)
        need(f.join(telescope(e).adj(), Y) == f.join(last, first),
             "whole terminal contraction from the original Spin")
        need(first != f.join(telescope([0]*4).adj(), X1) or not d["C"],
             "old terminal row really changes")


def port():
    # Both alternatives cost two slots (no invented identity).
    c0 = f.serial(compile_word([C, C], 16))
    c1 = f.serial(compile_word([G, G], 16))
    need(c0 == f.eye(16) and c1 == f.join(f.golden(16, 4)[0],
                                           f.golden(16, 4)[0]), "equal slots")
    lost = [B, B]+inverse(G)*2+[C, C]
    A = f.serial(compile_word(lost))
    for d in models():
        need(flags(lost, d) == [0, 0], "no old shift")
        for bit, val in [(0, f.ap(6)), (1, zero)]:
            k = f.join(telescope([bit, 0]).adj(), A)
            need(k == scalar(4, val), "positive at stop and zero at archive")
    # Put the exact obstruction on the informative centre, preserving all marks.
    w = writer(4)
    h, k, l = ("C", 4, 64), ("C", 64, 128), ("C", 4, 128)
    old = f.serial(compile_word(w))
    ext = [B, B, h, k, h, k, l]+swap(4, 64)+inverse(G)*2+[h, h]
    Y = f.serial(compile_word(w+ext))
    need(effect(Y, 16) == effect(old, 16), "unchanged report")
    need(not any(i & 48 == 48 for col in Y.cols for i in col), "invalid excluded")
    for d in models():
        need(flags(w+ext, d) == [0]*6, "balanced extension")
    stop = f.join(telescope([0]*6).adj(), Y)
    arch = f.join(telescope([1]+[0]*5).adj(), Y)
    need(stop == f.join(scalar(4, f.ap(6)), f.join(telescope([0]*4).adj(), old))
         and stop != scalar(4, zero) and arch == scalar(4, zero), "informative loss")
    restored = f.serial([Y]+compile_word([G, G, h, h], 256))
    for b in (0, 1):
        need(f.join(telescope([b]+[0]*5).adj(), restored) != scalar(4, zero),
             "repair before sealing")
    # Identically long words, all with even type counts.
    words = [[G]*(2*j)+[C]*(34-2*j) for j in range(17)]
    pulses = [f.serial(compile_word(w, 16)) for w in words]
    for w in words:
        need(len(w) == 34 and w[-1] == C, "same clock")
        for d in models():
            need(flags([B, B]+w, d) == [0, 0], "unchanged response frame")
    for b in (0, 1):
        bra = telescope([b, 0]).adj()
        rows = [f.join(bra, T) for T in pulses]
        for j in range(17):
            for i in range(j):
                g = f.join(rows[i], rows[j].adj())
                c = pulses[j-i].cols[0].get(0, zero)
                need(g == scalar(4, c), "row overlap for either frame")
                need(ge(tuple(249*t for t in one), tuple(250*t for t in c))
                     and ge(tuple(249*t for t in one), tuple(-250*t for t in c)),
                     "|overlap| <= 249/250")
    d = add(mul(a, p), mul(a, p))
    need(add(sq(d), sq(f.ap(6))) == one, "two different polar targets")

def suffix(seq, gaps):
    n, m, l = gaps
    need(n+m+l == len(seq), "all real commands")
    return [B]+seq[:n]+[B]+seq[n:n+m]+[B]+seq[n+m:]+[C]*10


def geometry():
    # The four new births are never addressed. Use also an old zero root.
    ext = [B, G, B, C, B, S, B]+[S]*3+[C]+inverse(G)+[C, C]
    base_word = [B, B]+inverse(G)*2+[C, C]
    # A previous spectator pair can be used to null the root at one law.
    old = [B, B, B, C, B, C]+inverse(("G", 16))*2+[C, C]
    # For this test evaluate an actual whole word on its reached columns.
    d = add(mul(a, p), mul(a, p))
    for prefix in (base_word, old):
        ops = compile_word(prefix+ext)
        before = compile_word(prefix)
        Y = f.serial(ops)
        V = f.serial(before)
        same = f.serial([V]+[op for op in ops[len(before):]
                             if len(op.src) != len(op.dst)])
        need(Y == same, "identity on old input with four new passive factors")
        offset = sum(len(A.src) for A in before)+len(V.dst)
        for law in models():
            e = flags(prefix+ext, law)
            g, c, u = (law[key] for key in "GCS")
            need(e[-4:] == [g, c, u, g ^ c ^ u], "single joint challenge")
            h = sum(e[-4:])
            need((h == 0) == (not any(law.values())), "detect each nonzero law")
            RY = f.join(return_map(ops, e), Y)
            residual = f.plain([{i: z for i, z in col.items() if i >= offset}
                                for col in RY.cols], len(RY.dst))
            for col in residual.cols:
                for i in col:
                    # All newborn detail rows are outside the old resolution.
                    base = offset
                    n = len(V.dst)
                    for gate, A in zip(ext, ops[len(before):]):
                        if gate == B:
                            if base <= i < base+2*n:
                                j = base+(i-base) % n
                                need(add(mul(a, col.get(j, zero)),
                                         mul(p, col.get(j+n, zero))) == zero,
                                     "orthogonal to canonical newborn")
                                break
                            n *= 2
                        base += len(A.dst)
                    else:
                        need(False, "detail at a real birth")
            need(f.join(residual.adj(), residual) ==
                 scalar(4, add(one, neg(power(d, 2*h)))), "AP9")
            if prefix == old and c:
                need(all(not any(i < 4 for i in col) for col in RY.cols),
                     "leak even at exactly zero root")


def signs():
    # u_r and u_t are three-bit masks. The entire open q interval is
    # tested by comparing kappa^2 with its two limiting squared odds p,1.
    for r in range(8):
        for t in range(8):
            good = True
            for delta in range(8):
                er = bin(r & delta).count("1") % 2
                et = bin(t & delta).count("1") % 2
                ratio = power(p, 2-2*er+et)
                need(ge(p, ratio) == ((er, et) != (1, 0)), "strict inside")
                need((ratio == one) == ((er, et) == (1, 0)), "negative or zero")
                good &= ge(p, ratio)
                # A nonzero departure: a0^2 = 1-p^6 and q = 7/16.
                # Check that the sufficient condition is equivalent to
                # positive worst-case slope at a1=1 by cross-multiplication.
                a0sq = add(one, neg(power(p, 6)))
                def times(n, x):
                    return tuple(n*v for v in x)
                test = not ge(times(9, ratio), times(7, a0sq))
                slope = not ge(times(7*9*9, ratio), times(9*7*7, a0sq))
                need(test == slope, "AP17 threshold")
            need(good == (r == 0 or r == t), "AP15 all 64 gap pairs")



def calibrate():
    w = writer(4)
    prefix = compile_word(w)
    Y = f.serial(prefix)
    root = f.join(telescope([0]*4).adj(), Y)
    k = root.cols[0][0]
    need(root == scalar(4, k), "nonzero common rank-four contraction")
    print("KA7 square, coefficients in 1,a,p,ap:", sq(k))
    need(ge(tuple(10000*t for t in sq(k)), one), "k^2 >= 1/10000")
    sequences = [inverse(G)+[G], [C]*6, [C, C]+[S]*4]
    D0 = sum(len(A.src) for A in prefix)
    seen = set()
    for letter, T in zip(TYPES, sequences):
        for gaps in [(0, 6, 0), (2, 3, 1)]:
            extra = suffix(T, gaps)
            ops = compile_word(extra, 64)
            # Check all columns by commuting each old instruction past J.
            for gate, A in zip(extra, ops):
                if gate != B:
                    A0 = compile_word([gate], 64)[0]
                    for i, col in enumerate(A.cols):
                        need(col == {t+(i//64)*64: v
                                     for t, v in A0.cols[i % 64].items()},
                             "old operation times identity")
            need(f.serial(compile_word(T+[C]*10, 64)) == f.eye(64),
                 "identical endpoint on every old column")
            need(len(extra) == 19 and sum(len(A.src) for A in ops) == 111*64,
                 "same duration and growing dimension")
            variants = set()
            for model in models():
                bits = flags(w+extra, model)
                h = model[letter] if gaps[0] else 0
                need(bits == [0]*5+[h, h], "two switched idle bits")
                variants.add(tuple(bits))
            full = prefix+ops
            yy = f.serial([Y]+[op for g, op in zip(extra, ops) if g == B])
            for eps in variants:
                # The actual incidence columns, including every birth detail.
                values = f.join(return_map(full, eps), yy)
                shift = eps[-1]
                d = add(mul(a, p), mul(a, p))
                factor = sq(d) if shift else one
                r = f.plain([{i: z for i, z in col.items() if i < 4}
                             for col in values.cols], 4)
                need(r == scalar(4, mul(k, factor)), "actual root")
                tail = f.plain([{i: z for i, z in col.items() if i >= D0+64}
                                for col in values.cols], len(values.dst))
                need(f.join(tail.adj(), tail) == scalar(4, add(one, neg(sq(factor)))),
                     "orthogonal new detail, before scalar readout")
                if shift:
                    seen.add(letter)
    need(seen == set(TYPES), "all local residues probed")
    # Strict inequalities for the full paid price (not feedback only).
    x, L, z = Q(2, 55), 10, Q(1, 2**20)
    twice_heat = Q(352*L, 359)*x**L/factorial(L)/(1-x*x)/(1-x/L)
    d = add(mul(a, p), mul(a, p))
    loss = add(one, neg(power(d, 4)))
    need(ge(tuple(10*t for t in loss), one), "loss >= 1/10")
    need(twice_heat < Q(1, 10**18) and
         4*z*Q(1, 10000)*Q(1, 10)-twice_heat > Q(1, 10**11),
         "disjoint paid intervals at beta=2p^2")
    print("N, D:", len(w)+19, D0+111*64)


if __name__ == "__main__":
    handoff()
    port()
    geometry()
    signs()
    calibrate()
    print("AP: exact port transfer, loss, repair, complete price discrimination OK")
