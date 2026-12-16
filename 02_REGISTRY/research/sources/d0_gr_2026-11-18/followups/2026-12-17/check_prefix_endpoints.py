"""PE. Finite, positive history trees with normalized prefix endpoints.

Arithmetic in Z[a], a^4+a^2=1. The KA data and operator algebra come
unchanged from the same revision. No numerical gate approximation.
"""
from functools import lru_cache
from itertools import product
from math import comb
from pathlib import Path
from fractions import Fraction
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "2026-12-15"))
import check_cylinder_clock as f
from check_coherent_copy import program, test_record, transport
from check_return_selection import ge
from check_single_sign_clock_gauge import (a, add, mul, need, neg, one, p,
                                          scatter, total, zero)


def sq(x):
    return mul(x, x)


def vec(k):
    return [f.ap(k+sum(w)) for w in product((0, 1), repeat=k)]


def inner(v, w):
    return total(mul(x, y) for x, y in zip(v, w))


def prefix(c):
    # A cylinder of length 0, 1, or 2 in a two-letter resolution.
    return [f.ap(2-len(c)+sum(w[len(c):])) if w[:len(c)] == c else zero
            for w in product((0, 1), repeat=2)]


def col(A):
    return {i: x for i, x in enumerate(A) if x != zero}


def lift(n, vector):
    return f.plain([{i*len(vector)+j: x for j, x in enumerate(vector)
                     if x != zero} for i in range(n)], n*len(vector))


def qsum(v, w):
    return [add(x, y) for x, y in zip(v, w)]


def scale(x, v):
    return [mul(x, y) for y in v]


def core(x, code):
    # Roles D = direct prefix, C = correction, X = other logical output.
    # This is the entire addressing rule. No desired angle is supplied.
    if code == (0, 0):
        return "C", -1, (0, x)
    if code == (0, 1):
        return "C", 1, (0, x)
    if code == (1, 0):
        return "D", 1, () if not x else (0,)
    return "X", 1, (x,)


@lru_cache(None)
def branch(x, binary, n, depth):
    """Expand actual 0/10 choices, sign shifts, neutral refinements and charges."""
    switches = n//3-1
    used = switches+(2 if binary else 1)
    need(n % 3 == 0 and n >= 3 and depth >= used, "packet capacity")
    direct, cross = [zero]*4, [zero]*4
    mass = zero
    for word in product((0, 1), repeat=used):
        if binary:
            role, sign, dst = core(x, word[switches:])
        else:
            role, sign, dst = "D", (-1)**word[switches], (x,)
        sign *= (-1)**sum(word[:switches])
        endpoint = prefix(dst)
        need(inner(endpoint, endpoint) == one, "normalized cylinder")
        # Remaining choices keep their own history, but cancel in this sector
        # by p+p^2=1. Evaluate their full raw positive mass by recursion.
        gross = sum(2+bit for bit in word)
        u = f.ap(2*(gross-used))
        for _ in range(depth-used):
            u = add(mul(p, u), mul(sq(p), u))
        mass = add(mass, u)
        term = scale(u if sign == 1 else neg(u), endpoint)
        if role == "X":
            cross = qsum(cross, term)
        else:
            direct = qsum(direct, term)
    need(mass == one, "every decision counted once")
    return direct, cross


def cell():
    d, x = [], []
    for j in (0, 1):
        D, X = branch(j, True, 3, 2)
        d.append(col(scale(f.ap(-6), D)))
        x.append(col(scale(f.ap(-6), X)))
    T, X = f.plain(d, 4), f.plain(x, 4)
    L = lift(2, vec(1))
    need(f.join(T.adj(), T) == f.plain([{0: p}, {1: p}], 2), "T*T")
    need(f.join(T.adj(), L) == f.join(L.adj(), T), "reversed mixed term")
    need(f.join(X.adj(), X) == f.plain([{0: sq(p)}, {1: sq(p)}], 2), "X*X")
    need(f.join(T, lift(1, vec(1))).cols == [col(scale(a, vec(2)))], "direct")
    need(f.join(T.adj(), lift(1, vec(2))).cols == [col(scale(a, vec(1)))], "back")
    # An orthogonal record of the preferred prefix would remove interference.
    need(add(one, sq(p)) != p, "do not record the path as an orthogonal flag")
    return T, X, L


def transfer(U, T, X, L):
    # Logical permutation/sign and support are the only input from the old word.
    # Even for births the complete output of the adjoint is checked.
    cols = []
    for j, prior in enumerate(U.cols):
        for x in (0, 1):
            c = {}
            for i, coeff in prior.items():
                B = L if len(prior) == 1 else T if i == j else X
                sign = -1 if coeff in (neg(one), neg(a), neg(p)) else 1
                for y, t in B.cols[x].items():
                    scatter(c, 4*i+y, t if sign == 1 else neg(t))
            cols.append(c)
    V = f.plain(cols, 4*len(U.dst))
    Ei, Eo = lift(len(U.src), vec(1)), lift(len(U.dst), vec(2))
    need(f.join(V.adj(), V) == f.eye(len(V.src)), "all auxiliary inputs")
    forward = f.join(V, Ei)
    induced = f.join(Eo.adj(), forward)
    need(forward == f.join(Eo, U), "all inputs including unused logical columns")
    need(f.join(V.adj(), Eo) == f.join(Ei, U.adj()), "all future effects")
    return induced


def check_words():
    T, X, L = cell()
    old, by_event = program(4)
    _, by_head = program(16)
    words = (old, by_event, by_head)
    need([transport(w, 0)[0] for w in words] == [12, None, 13], "VR29 controls")
    new = []
    for word in words:
        new.append([transfer(U, T, X, L) for U in word])
        Y, W = f.serial(word[:4]), f.serial(word)
        C = f.join(Y.adj(), W)
        Cp = f.join(f.serial(new[-1][:4]).adj(), f.serial(new[-1]))
        need(C == Cp and f.join(C.adj(), C) != f.eye(4), "nontrivial passive mark")
    test_record(new)
    # The different raw KA words are not declared to have a common return.
    return [len(w) for w in new]


def check_packet():
    T, X, L = cell()
    for m in (6, 7, 12, 24):
        base = 1+(2*m+5)//6
        for ell, s in product(range(m, 2*m+1), range(6)):
            r = (ell+s) % 6
            n = (ell+s-r)//2
            for j, binary in product(range(2), (False, True)):
                D, F = branch(j, binary, n, base+r)
                for out, B in ((D, T if binary else L), (F, X if binary else None)):
                    need(col(scale(f.ap(r-s), out)) ==
                         ({} if B is None else {i: mul(t, f.ap(ell))
                                                for i, t in B.cols[j].items()}),
                         "true charge at source and destination")
        need(total(mul(tuple(comb(m, j)*z for z in one), f.ap(2*(m+j)))
                   for j in range(m+1)) == one, "all cylinders")
    # A wrong terminal advance leaves stage-dependent relative errors.
    D, _ = branch(0, True, 3, 3)
    need(col(scale(a, D)) != col(D), "a missed credit changes the transfer")


def optimum():
    # The structural lower bound in the note leaves exactly the following
    # multiset. The search checks only its equality case, not a depth cutoff.
    leaves = [sq(p), f.ap(6), f.ap(6), f.ap(8)]
    admitted = set()
    for assignment in product(range(6), repeat=4):
        out = [zero]*3
        for label, t in zip(assignment, leaves):
            j = label//2
            out[j] = add(out[j], neg(t) if label % 2 else t)
        u, v, t = [mul(x, f.ap(-6)) for x in out]
        if (ge(u, zero) and ge(t, zero) and zero not in (u, t) and
                v == mul(p, u) and add(mul(p, sq(u)), sq(t)) == one):
            admitted.add((u, v, t))
    need(admitted == {(one, p, p)}, "all endpoint assignments at the minimum")
    # Strict estimates in the argument excluding two unsplit p^2 leaves.
    bound = add(add(sq(p), sq(p)), neg(f.ap(6)))
    need(ge(sq(bound), f.ap(6)) and sq(bound) != f.ap(6), "top two coefficients")
    # Wrong odds cannot leave a coherent constant at all three destinations.
    for l, r, ok in ((p, sq(p), True), (sq(p), p, False), (one, one, False)):
        need((mul(l, add(l, neg(r))) == mul(p, mul(l, r))) == ok, "unknown odds")
    # A mismatched price for the coarse endpoint changes the future.
    wrong = qsum(scale(p, vec(2)), scale(neg(p), prefix((0, 0))))
    need(inner(wrong, vec(2)) != p, "price mismatch")


def dimensions(repaired):
    # KA4/7 and an unequal birth schedule. All words consume B genuine R2
    # input letters counting one local input per step and the remaining packet.
    words = (program(4)[0], program(4)[1], program(16)[1], *repaired)
    maximum = max(map(len, words))
    for m in (6, 12, 24, 48):
        common = maximum*(m+1)
        rho = Fraction(4, 2**m)
        init = 4*2**common
        totals = []
        for word in words:
            d = init
            D = d
            for i, U in enumerate(word):
                packet = m if i else m+(maximum-len(word))*(m+1)
                new = Fraction(d * len(U.dst)*2, len(U.src)*2**packet)
                need(new.denominator == 1 and new <= rho*d, "actual stage ratio")
                d = new.numerator
                D += d
            need(d == len(word[-1].dst)*4**len(word), "no idle input packet")
            D += 2*d
            need(Fraction(D-init, init) <= 4*rho, "terminal and archive included")
            totals.append(D)
        need(totals[-1] == totals[-2], "recovery sizes")
        need(totals[1] == totals[2] and totals[0] != totals[1], "unequal heat sizes")
        need(Fraction(66*(max(totals)-init)+425*(max(totals)-min(totals)),
                      359*min(totals)) <= Fraction(1964, 359)*rho, "heat comparison")
    heat = Fraction(1964*4, 359*(2**24)) / Fraction(763, 1000)
    need(ge(sq(p), (0, 0, 0, 0)) and ge(tuple(2000*s for s in sq(p)),
         (763, 0, 0, 0)), "beta bound")
    need(heat < Fraction(172, 10**8), "all-mode heat bound")
    need(4*Fraction(150982-112353, 1150983) > Fraction(134, 1000),
         "strict contrast before the paid correction")
    # Without a common number of actual input letters, the dimension term
    # need not tend to zero as m grows.
    need(2**(22*7)//2**(20*7) == 16384, "unbalanced control")


def all_prefix_endpoints():
    """Exhaust the two-decision carrier without assuming any preferred endpoint.
    At most two decisions: carry a shallower leaf identically to both children.
    The two middle weights coincide; do not identify their order in the word.
    """
    from itertools import combinations_with_replacement
    choices = []
    for side in range(2):
        for size in range(3):
            for word in product((0, 1), repeat=size):
                for sign in (1, -1):
                    v = prefix(word)
                    if sign < 0:
                        v = [neg(t) for t in v]
                    choices.append([zero]*(4*side)+v+[zero]*(4*(1-side)))
    aa, ab, bb = [[scale(f.ap(2*i), x) for x in choices] for i in [2, 3, 4]]
    R = range(len(choices))
    outer = [tuple(qsum(x, y)) for x in aa for y in bb]
    middle = [tuple(qsum(ab[j], ab[k])) for j, k in combinations_with_replacement(R, 2)]
    candidates = [{}, {}]
    norms = {f.ap(2*k): k for k in range(1, 18)}
    om = vec(2)
    need(len(outer)*len(middle) == 318304, "endpoint count")
    for x, y in product(outer, middle):
        v = tuple((a0+b0, a1+b1, a2+b2, a3+b3)
                  for (a0, a1, a2, a3), (b0, b1, b2, b3) in zip(x, y))
        d, t = inner(v[:4], om), inner(v[4:], om)
        if d == zero or t == zero:
            continue
        exponent = norms.get(add(sq(d), sq(t)))
        if exponent is None:
            continue
        for i in (0, 1):
            # Dividing the adjoint output by the true A or B component.
            if exponent >= 1+i:
                candidates[i][v] = (mul(d, f.ap(-1-i)), mul(t, f.ap(-1-i)),
                                     exponent-1-i)
    result = {}
    for v, (u, t, k) in candidates[0].items():
        target = scale(u, om)+scale(t, om)
        w = tuple(scale(f.ap(-2), qsum(target, scale(neg(a), v))))
        if candidates[1].get(w) != (u, t, k):
            continue
        pair = mul(u, f.ap(-k)), mul(t, f.ap(-k))
        result.setdefault(k, {}).setdefault(pair, []).append((v, w))
    orientations = {(i, j) for b, c in ((a, p), (p, a))
                    for i in (b, neg(b)) for j in (c, neg(c))}
    need(set(result) == {3, 6}, "admissible integer scales")
    for k in result:
        need(set(result[k]) == orientations, "all normalized angles")
        need(all(len(v) == (2 if k == 3 else 1) for v in result[k].values()),
             "number of distinct column pairs")
    D0, X0 = branch(0, True, 3, 2)
    D1, X1 = branch(1, True, 3, 2)
    need(result[6][a, p] == [(tuple(D0+X0), tuple(D1+X1))],
         "the exhibited transfer is forced at scale 6")
    # At exponent 3 one alternative fails on the orthogonal auxiliary input.
    def isometric(pair):
        x, y = pair
        return inner(x, x) == inner(y, y) == f.ap(6) and inner(x, y) == zero
    need(sorted(isometric(x) for x in result[3][a, p]) == [False, True],
         "extra off-input freedom at exponent 3")
    return [len(result[k]) for k in (3, 6)]



def enclosure(t):
    # Rational outward bounds for Z[a], including its odd powers.
    lo, hi = Fraction(0), Fraction(1)
    for _ in range(120):
        mid = (lo+hi)/2
        if mid**4 + mid**2 <= 1:
            lo = mid
        else:
            hi = mid
    return (sum(c*(lo if c > 0 else hi)**i for i, c in enumerate(t)),
            sum(c*(hi if c > 0 else lo)**i for i, c in enumerate(t)))


def passive(word):
    C = f.join(f.serial(word[:4]).adj(), f.serial(word))
    H = f.join(C.adj(), C)
    k2 = H.cols[0][0]
    need(H.cols == [{i: k2} for i in range(4)], "scalar passive return")
    return k2


def recovery():
    # Literal calls for each D*, while the helper is live. No adjoint is
    # executed as a free command. SourceI keeps its fixed physical address.
    n, e, b, r = 64, 4, 8, 16
    old, by_event = program(e)
    _, by_head = program(r)
    T, X, L = cell()
    swap = [f.cx(n, x, y)[0] for x, y in ((e, b), (b, e), (e, b))]
    Ze = [f.source(n)[0]]*2
    Zb = swap+Ze+swap
    gb = [f.golden(n, b)[0]]
    gb_inv = Zb+gb+Zb
    A = [f.golden(n, e)[0]]*3
    rev = Ze+A+Ze
    need(f.serial(gb_inv+gb) == f.eye(n), "paid inverse G on helper")
    base = f.serial(old[4:])
    before = [passive(w) for w in (old, by_event, by_head)]
    for val, micro in zip(before, (211484, 150982, 112352)):
        low, high = enclosure(val)
        need(micro < low*10**6 <= high*10**6 < micro+1, "outward return enclosure")
    lengths, repaired = [], []
    for u, word in ((e, by_event), (r, by_head)):
        rec = gb_inv+A+[f.cx(n, u, b)[0]]+rev
        need(all((i ^ j) & 48 == 0 for op in rec
                 for j, c in enumerate(op.cols) for i in c), "both labels at every call")
        need(f.serial(word[4:]+rec) == base, "same map on 64 columns")
        paid = word+[transfer(op, T, X, L) for op in rec]
        need(passive(paid) == before[0], "same nonzero fully paid return")
        test_record([paid])
        lengths.append(len(paid))
        repaired.append(paid)
    need(lengths == [50, 50], "real working duration")
    return repaired



def history_probe():
    # Allow an independent extra bit for each of the 8 paths. This example
    # retains the direction of the bra as well as both forward amplitudes.
    expected = col(scale(a, vec(2))+scale(p, vec(2)))
    surviving = {}
    for mask in product((0, 1), repeat=8):
        cols = []
        for x in (0, 1):
            c = {}
            for j, code in enumerate(product((0, 1), repeat=2)):
                role, sign, dst = core(x, code)
                power = f.ap(2*(2+sum(code)-3))
                v = scale(power if sign > 0 else neg(power), prefix(dst))
                base = 8*mask[4*x+j]+4*int(role == "X")
                for i, t in enumerate(v):
                    scatter(c, base+i, t)
            cols.append(c)
        V = f.plain(cols, 16)
        u = lift(1, vec(1))
        out = f.join(V, u)
        if mask == (1, 1, 0, 0)*2:
            norm = f.join(out.adj(), out).cols[0][0]
            need(norm == add(one, tuple(4*t for t in sq(p))), "PE26 separate roles")
        if out.cols != [expected]:
            continue
        r = f.join(V.adj(), out)
        need(f.join(u.adj(), r) == f.eye(1), "same first moment")
        variance = add(f.join(r.adj(), r).cols[0][0], neg(one))
        surviving[mask] = variance
    need(surviving == {(0,)*8: zero, (1, 1, 0, 0, 1, 1, 1, 0): f.ap(6)},
         "only one unseen bit on forward transfer; second moment distinguishes it")



def matched_clocks(keep_bank):
    """PE29-34. No inverse matrix is a schedulable instruction."""
    from collections import Counter
    from check_local_work import (B, G, S, compile_word, flags, models,
                                  return_map, rotation)
    e, b, r, t = 4, 8, 16, 32
    xe, xr = ("C", e, b), ("C", r, b)
    er, re, rt = ("C", e, r), ("C", r, e), ("C", r, t)
    gb = ("G", b)
    A = [G]*3
    prep = [B]*4+A+[er]
    tail = [S]*4+A+[S]*2
    enc = [rt, ("G", t), rt]
    original = [prep+tail+enc]+[prep+[x]+tail+[gb]+enc for x in (xe, xr)]
    old, by_event = program(e)
    _, by_head = program(r)
    need(list(map(compile_word, original)) == [old, by_event, by_head], "exact prefixes")
    # r controls e, e controls b. Neither label is changed at any time.
    identity = [re, xe, re, xe, xr]
    back = rotation(b, -1)
    suffix = [[gb]+back+A+[xe, xe, xr, xr],
              back+A+[xe, xr, xr], back+A+[xr, xe, xe]]
    # Two physical tasks. Keep the actual reverse bank in the second.
    finish = [S, S]+A+[S, S]+[xr, gb, xe, xe] if keep_bank else identity
    schedules = [v+w+finish for v, w in zip(original, suffix)]
    length = 50 if keep_bank else 44
    counts = dict(B=4, G=16, C=16, S=14) if keep_bank else dict(B=4, G=12, C=18, S=10)
    census = Counter(schedules[0])
    need(all(len(w) == length and Counter(w) == census for w in schedules),
         "same physical call counts by full address")
    need(Counter(g[0] for g in schedules[0]) == counts,
         "gate counts")
    for w in schedules:
        need(all(not any(flags(w, rule)) for rule in models()), "all eight laws")
    words = list(map(compile_word, schedules))
    ref = words[0]
    need(all(w[:8] == ref[:8] for w in words), "common prefix PE33")
    target = f.serial(by_head[4:] if keep_bank else old[4:]+compile_word(A, n=64))
    J = f.serial(old[:4])
    axis = [op if j < 4 else f.eye(64) for j, op in enumerate(ref[:-1])]
    R = f.direct_return([len(g.src) for g in ref], axis)
    clock = f.clock(ref, R)
    n = len(clock.src)
    need(n == (3004 if keep_bank else 2620) and f.join(clock.adj(), clock) == f.eye(n), "entire LW clock")
    T, X, L = cell()
    for prefix0, w in zip(original, words):
        need(all((i ^ j) & 48 == 0 for op in w[len(prefix0):]
                 for j, c in enumerate(op.cols) for i in c), "live labels")
        need(f.serial(w[4:]) == target, "same square endpoint")
        need(f.serial(w) == f.join(target, J), "same true output")
        need(all(transfer(op, T, X, L) == op for op in w), "PE13 on whole schedule")
        need(return_map(w, [0]*4) == R, "all complements")
        frames = [f.eye(len(op.src)) for op in w[:4]]+[f.eye(64)]
        for u, v in zip(ref[4:-1], w[4:-1]):
            frames.append(f.join(f.join(v, frames[-1]), u.adj()))
        U = f.stack(*frames)
        need(f.join(U.adj(), U) == f.eye(n), "every stage orthogonal")
        need(f.join(U, clock) == f.join(f.clock(w, R), U), "full cyclic map")
        def cut(word):
            q = f.eye(4)
            stages = []
            for op in word:
                stages.append(f.join(q, q.adj()))
                q = f.join(op, q)
            return f.stack(*stages)
        need(f.join(U, cut(ref)) == f.join(cut(w), U), "full source cut")
    test_record(words)
    k = passive(ref)
    lo, hi = enclosure(k)
    micro = 112352 if keep_bank else 586392
    need(micro < lo*10**6 <= hi*10**6 < micro+1, "nontrivial matched return")
    for m in (6, 24):
        ratio = Fraction(2, 2**m)
        rest = sum(ratio**j for j in range(length-7))+2*ratio**(length-8)
        need(rest < Fraction(21, 20), "remaining stage count")
        bound = 66*Fraction(21, 20)*Fraction(2**12, 2**(8*m))/(359*Fraction(763, 1000))
        need(bound < (Fraction(4, 10**12) if m == 6 else Fraction(17, 10**56)),
             "all PE modes after eight common calls")
    return (len(ref), n, micro)


def forward_boundary():
    # The boundary r=1 owes the zero in 10; it is not paid twice.
    masses = [one, zero]
    for h in (6, 12, 6):
        result = [zero, zero]
        for x, prior in enumerate(masses):
            if prior == zero:
                continue
            for path in product((0, 1), repeat=h):
                cur, weight = x, one
                for nxt in path:
                    if cur and nxt:
                        weight = zero
                        break
                    weight = mul(weight, one if cur else sq(p) if nxt else p)
                    cur = nxt
                if weight == zero:
                    continue
                need(weight == f.ap(2*(h+cur-x)), "forward versus reverse KR2")
                signed = mul(f.ap(h), f.ap(cur-x))
                need(sq(signed) == weight, "squared normalized factor before mass ratio")
                result[cur] = add(result[cur], mul(prior, weight))
        need(total(result) == one and zero not in result, "whole Markov boundary")
        masses = result



if __name__ == "__main__":
    optimum()
    history_probe()
    forward_boundary()
    print("PE: orientations at exponents 3 and 6", all_prefix_endpoints())
    check_packet()
    lengths = check_words()
    repaired = recovery()
    print("PE: repaired words", list(map(len, repaired)))
    dimensions(repaired)
    print("PE: matched lengths, clock sizes and return floors in millionths",
          [matched_clocks(keep) for keep in (False, True)])
    print("PE: exact prefix cell, minimum, packets, KA words", lengths,
          "and heat dimensions verified.")
