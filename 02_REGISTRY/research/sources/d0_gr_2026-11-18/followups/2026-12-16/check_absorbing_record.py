"""KT. Immediate absorption, sharp input support and complete stopped trees."""
from fractions import Fraction
from math import comb

from check_complete_path_codes import a, add, f, ge, mul, need, neg, one, p, total, zero
from check_first_hit_action import body, gram, minus, restrict, scalar
from check_deadline_source import scale


def column(i):
    return {i: one}


def embed(d, *rows):
    return f.plain([column(i) for i in rows], d)


def shift(c, offset):
    return {k+offset: v for k, v in c.items()}


def clock():
    # Two registered letters. Use the actual port handoff and writer
    # within each step, compose only between already distinct addresses.
    X = f.serial([f.birth(m)[0] for m in (4, 8, 16)] + body(32, 8, 16))
    transfer = [f.birth(32)[0]] + [f.cx(64, x, y)[0]
                                  for x, y in ((4, 32), (32, 4), (4, 32))]
    Y = f.serial(transfer + [f.birth(m)[0] for m in (64, 128)] + body(256, 64, 128))
    need(gram(Y) == f.eye(32), "port isometry on the full first report")
    q = add(f.ap(4), f.ap(10))
    s = add(one, neg(q))
    d = 4+32+256
    U = f.plain([shift(c, 4) for c in X.cols] +
                [column(4+k) if k & 8 else shift(c, 36) for k,c in enumerate(Y.cols)] +
                [column(k) for k in range(36, d)], d)
    E = embed(d, *range(4))
    B, L = [f.plain([shift(c, 4) for c in restrict(X, 8, bit).cols], d)
            for bit in (True, False)]
    need(gram(B).cols == scalar(q) and gram(L).cols == scalar(s), "first two effects")
    need(minus(f.join(U, E), L) == B and f.join(U, B) == B, "first archive")
    need(minus(f.join(gram(U), E), E) == B, "KT2 at the initial input")
    T = f.join(U, L)
    need(minus(f.join(gram(U), L), L) == T, "KT2 on the survivor")
    need(gram(T) == gram(L) and f.join(U, T) == T, "unit leakage at timeout")
    need(all(not c for c in f.join(B.adj(), T).cols), "orthogonal terminal ages")
    U2 = f.join(U, U)
    need(f.join(U, U2) == U2 and U != U2, "KT7 on the entire space")
    end = f.join(U2, E)
    need(gram(end) == f.eye(4) and minus(end, T) == B, "both endings and no reset")
    for bit, val in ((False, s), (True, q)):
        unshifted = f.plain([shift(c, -36) for c in T.cols], 256)
        need(gram(restrict(unshifted, 64, bit)).cols == scalar(mul(s, val)),
             "last symbol retained even on timeout")
    return q


def leakage(U, P):
    UP = f.join(U, P)
    need(gram(P) == gram(UP) == f.eye(len(P.src)), "KS6")
    return gram(minus(UP, f.join(P, f.join(P.adj(), UP))))


def obstruction():
    # u,v,l,b,t.  x = a u + p v.  The coherent input x has rank one.
    U = embed(5, 2, 3, 4, 3, 4)
    E = f.plain([{0: a, 1: p}, column(2)], 5)
    P = embed(5, 0, 1, 2)
    q = mul(p, p)
    need(leakage(U, E).cols == [{0:q}, column(1)], "generated cut")
    need(leakage(U, P).cols == [{}, column(1), column(2)], "one extra input")
    for z in (Fraction(1, 7), Fraction(9, 10)):
        # Ratio det_E / det_P = (1-zq)/(1-z).
        d = add(one, neg(scale(z, q)))
        need(ge(one, d) and ge(d, scale(1-z, one)), "KT5 rank-one bound")
    # Preserve the same name but transfer to a fresh direction of its fibre.
    delayed = embed(6, 2, 3, 4, 5, 4, 5)
    enlarged = f.plain(E.cols+[column(3)], 6)
    need(leakage(delayed, enlarged).cols == [{}, column(1), column(2)],
         "delayed storage removes the first variation")
    # An arbitrary nontrivial rotation inside the reached record changes
    # no conclusion of KT4: the overlap matrix has full column rank.
    D = f.plain([{0:a, 1:p}, {0:neg(p), 1:a}], 2)
    rotated = f.plain([column(2), column(3)]+[shift(c, 2) for c in D.cols], 4)
    workers, records = embed(4, 0, 1), embed(4, 2, 3)
    overlap = f.serial([records, rotated, f.join(rotated, workers).adj()])
    need(overlap == D and gram(overlap) == f.eye(2), "KT4 stationary support")


def closing():
    # Three actual input stages of widths 1,2,1. Birth. Sharp branch with
    # one live and one terminal output. Last command wholly terminal.
    # The two terminal ports fill root and birth complement after R.
    root = embed(4, 0)
    A = f.plain([{1:a, 2:p}, {1:neg(p), 2:a}], 4)
    W = f.plain([column(0), A.cols[0], column(3)], 4)
    roots = f.join(root, root.adj())
    L = f.plain([A.cols[0], column(3), {}, {}], 4)
    B = f.plain([{}, {}, column(0), column(1)], 2)
    need(gram(L) == minus(f.eye(4), gram(B)), "KT14 complete open ports")
    need(all(not c for c in f.join(L, B.adj()).cols), "KT14 no shared column")
    q = mul(p, p)
    J0_gram = gram(f.join(B, W))
    need(J0_gram.cols == [{}, {1:q}, column(2)], "KT11 with a true last branch")
    ranges = f.plain([column(0), A.cols[1]], 4)
    results = []
    for rot in (f.eye(2), embed(2, 1, 0), f.plain([{0:a, 1:p}, {0:neg(p), 1:a}], 2)):
        R = f.join(ranges, rot)
        RB = f.join(R, B)
        U = f.plain(L.cols[:2]+RB.cols[2:], 4)
        need(gram(U) == gram(U.adj()) == f.eye(4), "KT15 full unitarity")
        need(f.join(R.adj(), U) == B, "retained terminal effects")
        UW = f.join(U, W)
        C = f.join(root.adj(), UW)
        F = leakage(U, W)
        need(F == minus(J0_gram, gram(C)), "KT16 one row correction")
        need(f.join(minus(f.join(W, W.adj()), roots), UW) == f.join(L, W),
             "live compression unchanged")
        results.append(F)
    need(results[0].cols == [{}, {}, column(2)] and results[1].cols == [{}, {1:q}, {}],
         "orientation may erase either contribution at one rank")
    need(results[2].cols[1].get(2, zero) != zero, "mixed ages need full Gram")
    bad_live, bad_stop = f.plain([{0:a}], 1), f.plain([{0:p}], 1)
    need(f.join(bad_live, bad_stop.adj()).cols == [{0:mul(a,p)}],
         "a split rectangular birth need not satisfy KT14")


def all_addresses():
    # One independent row per bank, including the last and zero ones.
    alive = [1]
    rows = []
    for j in range(8):
        rows.extend([0 if s != 1 or j == 7 else 2*j+1 for s in alive])
        alive = [t for s in alive for t in (s+2, s-1) if t > 0]
    need(bin(len(rows)).count("1") > 1, "several groups, without null inputs")
    start = 0
    while start < len(rows):
        n = 1 << ((len(rows)-start).bit_length()-1)
        W = [[(-1)**(bin(i & j).count("1")) for j in range(n)] for i in range(n)]
        def apply(values):
            return [sum(x*y for x,y in zip(row, values)) for row in W]
        local = rows[start:start+n]
        error = [(j*j+2*j)%7-3 for j in range(n)]
        data = [x+y for x,y in zip(apply(local), error)]
        residual = [x-n*y for x,y in zip(apply(data), local)]
        need(residual == apply(error), "KT19 exact local rows")
        need(sum(abs(x) for x in residual)**2 <= 9*n**3, "KT19 dual error")
        start += n


def trees(q0):
    half = scale(Fraction(1, 2), one)
    p2 = mul(p, p)
    need(ge(half, q0) and ge(q0, p2) and q0 != p2, "LC3 interval")
    for policy in ("fair", "conditional"):
        alive = {1: (1, one)}
        stopped = zero
        potential = p
        for j in range(67):
            count = sum(k for k, _ in alive.values())
            m, r = divmod(j, 3)
            c = alive.get(1, (0, zero))[0]
            need(c == (0 if r else comb(3*m, m)//(2*m+1)), "KT10")
            if not r and m:
                need(c >= 3**(m-1), "KT12 growth")
            nxt = {}
            for s, (k, mass) in alive.items():
                q = half if policy == "fair" or (j+s) % 3 == 1 else q0
                for t, prob in ((s-1, q), (s+2, add(one, neg(q)))):
                    value = mul(mass, prob)
                    if not t:
                        stopped = add(stopped, value)
                    else:
                        u, v = nxt.get(t, (0, zero))
                        nxt[t] = (k+u, add(v, value))
            need(sum(k for k, _ in nxt.values()) == 2*count-c, "live addresses")
            survival = total(mass for _, mass in nxt.values())
            need(add(survival, stopped) == one and ge(survival, p2), "KT9")
            moment = add(stopped, total(mul(f.ap(2*s), mass)
                                        for s, (_, mass) in nxt.items()))
            need(ge(potential, moment) and ge(moment, stopped), "stopped potential")
            if policy == "fair":
                need(moment == p, "sharp fair frontier")
            alive, potential = nxt, moment


if __name__ == "__main__":
    trees(clock())
    obstruction()
    closing()
    all_addresses()
    print("KT: reached cut, hostile enlargements, writers, stops, mixed closure, all rows OK")
