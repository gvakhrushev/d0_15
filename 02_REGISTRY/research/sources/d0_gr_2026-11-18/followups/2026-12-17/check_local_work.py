"""LW. Exact primitive checks in Z[a] and Q. Run with and without -O."""
from fractions import Fraction as F
from itertools import product
from math import factorial
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "2026-12-15"))
from check_coherent_copy import (add, effect, f, mul, need, neg, one, program,
                                  test_record)
from check_single_sign_clock_gauge import a, p, power, zero

# B = birth, G = Golden rotation, C = controlled xor, S = SourceI.
B, G, C, S = ("B",), ("G", 4), ("C", 4, 8), ("S",)
TYPES = "GCS"


def matrix(n, gate):
    if gate == B:
        return f.birth(n)[0]
    if gate == S:
        return f.source(n)[0]
    if gate[0] == "G":
        return f.golden(n, gate[1])[0]
    need(gate[0] == "C", "primitive")
    return f.cx(n, *gate[1:])[0]


def compile_word(w, n=4):
    ops = []
    for g in w:
        op = matrix(n, g)
        ops.append(op)
        n = len(op.dst)
    return ops


def swap(i, j):
    return [("C", i, j), ("C", j, i), ("C", i, j)]


def rotation(i, sign):
    route = [] if i == 4 else swap(i, 4)
    core = [S]*4+[G] if sign > 0 else [S, S, G, S, S]
    return route+core+route


def inverse(g):
    if g == S:
        return [S]*3
    if g[0] == "G":
        return rotation(g[1], -1)
    need(g[0] == "C", "inverse on live gates only")
    return [g]


def cost_probes():
    # Each symbol is a real difference from the zero-input residue.
    # Common-output equations eliminate a symbol with coefficient ±1.
    w = [G, G, ("G", 8), C, G, ("G", 8), S, G]
    inv = sum((inverse(g) for g in w[::-1]), [])
    need(f.serial(compile_word(w+inv, 16)) == f.eye(16), "paid inverse")
    prev = [{()} for _ in range(16)]
    killed = set()
    for gate in w:
        bins = [set() for _ in prev]
        for j, col in enumerate(matrix(16, gate).cols):
            if gate[0] == "C":
                key = "C"+str(j//4)
            elif gate[0] == "G":
                key = "G"+str(int(bool(j & gate[1])))
            else:
                key = "S"+str(int(bool(j & 4)))
            extra = () if key.endswith("0") or key in killed else ((key, 1),)
            for i in col:
                bins[i].update(extra+tuple((x, -v) for x, v in term)
                               for term in prev[j])
        for bucket in bins:
            if () in bucket:
                for term in bucket:
                    if term:
                        need(len(term) == 1 and abs(term[0][1]) == 1, "unit pivot")
                        killed.add(term[0][0])
        prev = []
        for bucket in bins:
            red = {tuple(t for t in entry if t[0] not in killed)
                   for entry in bucket}
            need(bool(red), "all output columns")
            prev.append(red)
    need(killed == {"G1", "C1", "C2", "C3", "S1"}, "all local differences")
    b = F(619, 1000)
    need(b+b*b > 1 and 4*b**3 < 1, "h3 below 1/2")
    for g in (G, C, S):
        w = [B, B, g, B, B, B]+inverse(g)+[C, C]
        need(f.serial(compile_word(w)) == f.serial(compile_word([B]*5)),
             "three intervening births, neutral body")
        for d in [F(i, 2) for i in range(4)]:
            allowed = all(t % 1 < F(1, 2) for t in [-d, 2*d, -2*d])
            need(allowed == (d.denominator == 1), "last half-step obstruction")


def flags(w, shifts):
    bits = []
    for g in w:
        if g == B:
            bits.append(0)
        else:
            bits[-1] ^= shifts[g[0]]
    return bits


def return_map(ops, bits):
    # Direct leaf construction: an average and every detail, sent
    # to the ORIGINAL complement of its own birth.
    sizes = [len(t.src) for t in ops]
    offsets = [sum(sizes[:k+1]) for k, op in enumerate(ops)
               if len(op.src) != len(op.dst)]
    need(len(bits) == len(offsets) and sizes[-1] == 4 << len(bits), "layout")
    cols = []
    for j in range(sizes[-1]):
        k = 0
        col = {}
        for r in reversed(range(len(bits))):
            mask = 4 << r
            bit = int(bool(j & mask))
            t = bit ^ bits[r]
            for b0 in (0, 1):
                i = offsets[r] + (j % mask) + b0*mask
                v = f.ap(k + (2-t) + (2-b0))
                col[i] = v if b0 == bit else neg(v)
            k += 1+t
        col[j % 4] = f.ap(k)
        cols.append(col)
    return f.plain(cols, sum(sizes))


def parity(w, shifts):
    phases = []
    u = 0
    for g in w:
        phases.append(u)
        if g != B:
            u ^= shifts[g[0]]
    return phases


def paid_clock(w, shifts):
    ops = compile_word(w)
    bits = flags(w, shifts)
    R = return_map(ops, bits)
    passive = [op if g == B else f.eye(len(op.src))
               for op, g in zip(ops[:-1], w[:-1])]
    ref = f.direct_return([len(t.src) for t in ops], passive)
    need((R == ref) == (sum(bits) == 0), "RAW iff no flip")
    T = f.clock(ops, R)
    need(f.join(T.adj(), T) == f.eye(len(T.src)), "all columns orthonormal")
    info, residues = [], []
    for u, gate, op in zip(parity(w, shifts), w, ops):
        for j in range(len(op.src)):
            width = len(op.src).bit_length()-3
            h = (width + bin(j//4).count("1")) % 2
            info.append(2 + (h ^ u))
            chi = int(gate[0] == "G")
            if gate[0] == "C":
                chi = int(bool(j & gate[1]))
            residues.append(chi ^ shifts.get(gate[0], 0))
    k_of = {sign(f.ap(k)): k for k in range(2*len(bits)+5)
            for sign in (neg, lambda x: x)}
    A = f.Map([-u for u in info], [-u for u in info], [])
    for j, col in enumerate(T.cols):
        paid = {}
        for i, z in col.items():
            k = k_of[z]
            twice_cost = k+info[i]+info[j]
            need(twice_cost >= 2 and twice_cost % 2 == residues[j], "gross charge")
            weight = f.ap(twice_cost-2*(info[i]+info[j]))
            paid[i] = weight if z == f.ap(k) else neg(weight)
        A.cols.append(paid)
    need(A.unit() == T, "normalized KA1")
    need(f.join(A, A).unit() == f.join(T, T), "shared credit counted once")
    need(f.join(A, A, False).unit() != f.join(T, T), "double credit detected")
    return tuple(bits)


def models():
    for x in product((0, 1), repeat=3):
        yield dict(zip(TYPES, x))


def apparatus():
    old, e = program(4)
    _, r = program(16)
    test_record([old, e, r])
    # Same effect on the unsealed output. No extra measurement assumed.
    for w, positive in [(e, True), (r, False)]:
        V = f.serial(w)
        event = f.plain([{i: v for i, v in col.items() if (i & 24) == 16}
                         for col in V.cols], len(V.dst))
        joint = f.join(event.adj(), event)
        Q = effect(f.serial([f.birth(4)[0]]+[f.golden(8, 4)[0]]*3), 4).cols[0][0]
        prob = mul(f.ap(16), add(one, neg(Q))) if positive else zero
        need(prob != zero or not positive, "separating test")
        need(joint == f.plain([{i: prob} if positive else {} for i in range(4)], 4),
             "joint address effect")
    for ctrl, template in [(4, e), (16, r)]:
        A = [G]*3
        w = [B]*4+A+[("C", 4, 16), ("C", ctrl, 8), S, S, S, S]+A+[
            S, S, ("G", 8), ("C", 16, 32), ("G", 32), ("C", 16, 32)]
        need(compile_word(w) == template, "literal KA7")
        for shifts in models():
            need(not any(paid_clock(w, shifts)), "balanced KA7 on both controls")
    patterns = set()
    for shifts in models():
        pattern = []
        for g in (G, C, S):
            w = [B, B, B, g, B]+inverse(g)+[B, C, C]
            need(f.serial(compile_word(w)) == f.serial(compile_word([B]*5)),
                 "identical open word")
            swap_bit = shifts[g[0]]
            need(paid_clock(w, shifts) == (0, 0, swap_bit, swap_bit, 0),
                 "two switched helpers")
            pattern.append(swap_bit)
        patterns.add(tuple(pattern))
    need(len(patterns) == 8, "eight distinguishable laws")


def probe_physical_row():
    # Real routed macros on a live helper and all Spin columns.
    plus, minus = [rotation(8, s) for s in (1, -1)]
    P, M = [f.serial(compile_word(w, 16)) for w in (plus, minus)]
    need(P == f.golden(16, 8)[0] and M == P.adj(), "routed inverse")
    need(len(plus) == len(minus) == 11, "same duration")
    for shifts in models():
        for w in [plus+plus, minus+minus, plus+minus]:
            need(flags([B, B]+w, shifts) == [0, 0], "no parity change")
    d = add(mul(a, p), mul(a, p))
    y = f.ap(6)
    need(add(mul(d, d), mul(y, y)) == one and y != zero, "transverse component")
    for n in (1, 5, 19):
        U = f.serial([P]*(2*n))
        c, s = U.cols[0][0], U.cols[0][8]
        need(s != zero and c != zero, "finite chord")
        v = f.birth(8)[0]
        xv = f.plain([{i: p, i+8: a} for i in range(8)], 16)
        shifted = [add(mul(d, c), sign(mul(y, s))) for sign in (lambda x: x, neg)]
        for bra, expected in [(v, [c, c]), (xv, shifted)]:
            for op, val in zip([U, U.adj()], expected):
                actual = f.serial([v, op, bra.adj()])
                need(actual.cols == [{i: val} if val != zero else {} for i in range(8)], "helper return")
        pos, negval = shifted
        if n == 1:
            need(negval == zero and c == y, "exact dark helper vs nonzero RAW")
        diff = add(power(mul(d, pos), 2), neg(power(mul(d, negval), 2)))
        prod = mul(power(d, 3), mul(y, mul(s, c)))
        need(diff == tuple(4*t for t in prod) and diff != zero,
             "shifted determinant argument separates")
        L = 22*n
        x = F(2, 55)
        heat = L*F(176, 359)*x**L/factorial(L)/(1-x*x)/(1-x/L)
        need(heat*3**(2*n) < F(1, 10**40), "normalized full heat tail")
    # Row dominance on the entire q <= 1/2 interval.
    # a+ap>2p follows by squaring and p^3<1/4.
    need(4*F(619, 1000)**3 < 1, "uniform head gap")
    # Three CX archive swap and the extra paid five CX identity.
    U, V, W = ("C", 4, 8), ("C", 8, 16), ("C", 4, 16)
    neutral = [U, V, U, V, W]
    need(f.serial(compile_word(neutral, 32)) == f.eye(32), "KH8")
    for shifts in models():
        j = [B, B, B]+neutral+swap(4, 16)+[B]
        need(not any(flags(j, shifts)), "protected archive")
        need(flags([B, B, B]+swap(4, 16)+[B], shifts)[2] == shifts["C"],
             "unprotected archive control")


def finite_transport():
    # 0,1,2,3 stand for 0,1,alpha,alpha+1.  alpha^2=alpha+1.
    def red(z):
        u, v, w, t = z
        return (u+w+t) % 2 + 2*((v+w) % 2)

    def totals(col, masks):
        out = []
        for mask in [None]+masks:
            r = 0
            for i, z0 in col.items():
                if mask is None or i & mask:
                    r ^= red(z0)
            out.append(r)
        return out

    need(red(a) == 2 and red(p) == 3 and red(f.ap(6)) == 1, "residue field")
    masks = [4, 8, 16]
    for g in [B, S, G, ("G", 8), C, ("C", 16, 4)]:
        for j, col in enumerate(matrix(32, g).cols):
            expected = [1]+[int(bool(j & m)) for m in masks]
            if g == B:
                expected.append(3)
            elif g[0] == "G":
                expected[1+masks.index(g[1])] ^= 3
            elif g[0] == "C":
                expected[1+masks.index(g[2])] ^= int(bool(j & g[1]))
            need(totals(col, masks+([32] if g == B else [])) == expected,
                 "linear moment update on every column")
    for dots in product((0, 1), repeat=3):
        v = f.serial(compile_word([B]*3)).cols[0]
        flip = sum(m*b for m, b in zip(masks, dots))
        vals = totals({j ^ flip: val for j, val in v.items()}, masks)
        need(vals == [1]+[3 ^ b for b in dots], "flipped product")
        need((2 in vals) == bool(flip), "forbidden first moment")


if __name__ == "__main__":
    cost_probes()
    apparatus()
    probe_physical_row()
    finite_transport()
    print("LW: local collisions, eight laws, KA7, passive test, live chords, AD2 and F4 verified")
