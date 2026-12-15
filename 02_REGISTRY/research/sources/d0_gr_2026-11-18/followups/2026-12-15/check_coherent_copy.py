"""KA. Shared vertex credits, including all Spin and return details."""
from itertools import product

import check_cylinder_clock as f
from check_single_sign_clock_gauge import add, mul, need, neg, one, p


def program(control):
    e, b, r, t = 4, 8, 16, 32
    born = [f.birth(m)[0] for m in (e, b, r, t)]
    n = 64
    A = [f.golden(n, e)[0]]*3
    Z = [f.source(n)[0]]*2
    reverse = Z+A+Z
    need(f.serial(reverse) == f.serial(A).adj(), "literal inverse on Spin")
    enc = [f.cx(n, r, t)[0], f.golden(n, t)[0], f.cx(n, r, t)[0]]
    old = A+[f.cx(n, e, r)[0]]+Z+reverse+enc
    flip = [f.cx(n, control, b)[0]]
    finish = [f.golden(n, b)[0]]
    body = A+[f.cx(n, e, r)[0]]+flip+Z+reverse+finish+enc
    D = f.serial(A+flip+reverse+finish)
    need(f.serial(body) == f.serial(old+[D]), "transport on all 64 inputs")
    for j, col in enumerate(D.cols):
        need(all((i ^ j) & 48 == 0 for i in col), "D fixes each marked sector")
    return born+old, born+body


def effect(B, mask):
    cols = [{i: v for i, v in col.items() if i & mask}
            for col in B.cols]
    P = f.plain(cols, len(B.dst))
    return f.join(P.adj(), P)


def test_record(words):
    Q = effect(f.serial([f.birth(4)[0]]+[f.golden(8, 4)[0]]*3), 4)
    q = add(f.ap(4), mul(f.ap(6), Q.cols[0][0]))
    for w in words:
        V = f.serial(w)
        need(all(i & 48 != 48 for col in V.cols for i in col), "11 absent")
        need(effect(V, 16).cols == [{j: q} for j in range(4)], "same 10 effect")


exp = {sign(f.ap(k)): k for k in range(16) for sign in (neg, lambda x: x)}


def charge(B, j):
    if len(B.dst) != len(B.src):
        return 0
    if len(B.cols[j]) == 2:
        return 1
    target, = B.cols[j]
    return int(j//4 != target//4)


def transport(word, split):
    layers = [[0]*len(word[0].src)]
    for step, B in enumerate(word):
        nxt = [set() for _ in B.dst]
        for j, col in enumerate(B.cols):
            for i, v in col.items():
                nxt[i].add((layers[-1][j]+exp[v]+split*charge(B, j)) % 2)
        need(all(nxt), "all output coordinates reachable")
        if any(len(x) > 1 for x in nxt):
            return step, layers
        layers.append([next(iter(x)) for x in nxt])
    return None, layers


def verify_charges(word, layers, split):
    sizes = [len(B.src) for B in word]
    passive = [B if len(B.dst) != len(B.src) else f.eye(len(B.src))
               for B in word[:-1]]
    T = f.clock(word, f.direct_return(sizes, passive))
    info = [d+2 for layer in layers[:-1] for d in layer]
    chi = [split*charge(B, j) for B in word for j in range(len(B.src))]
    need(len(info) == len(T.src) == len(T.dst), "same domain")
    raw = f.Map([-x for x in info], [-x for x in info], [])
    for j, col in enumerate(T.cols):
        paid = {}
        for i, z in col.items():
            k = exp[z]
            twice = k+info[i]+info[j]
            need(twice % 2 == chi[j], "work parity on each arrow")
            u = f.ap(twice-2*(info[i]+info[j]))
            paid[i] = u if z == f.ap(k) else neg(u)
        raw.cols.append(paid)
    need(raw.unit() == T, "one D on all stages")
    need(f.join(raw, raw).unit() == f.join(T, T), "credit once at junction")
    need(f.join(raw, raw, False).unit() != f.join(T, T), "double count detected")
    need(f.join(T.adj(), T) == f.eye(len(info)), "complete clock")
    return len(info), sum(map(len, T.cols))


def orientations(depth):
    n = 2**depth-1
    survivors, just_leaves = [], 0
    for bits in product(range(2), repeat=n):
        diff = [0]
        for i, flip in enumerate(bits):
            diff += [diff[i] ^ flip]*2
        if not any(diff[n:]):
            just_leaves += 1
            if not any(diff[:n]):
                survivors.append(bits)
    need(survivors == [(0,)*n] and just_leaves > 1, "detail rows essential")
    return just_leaves


def hidden():
    # Two positive sums, no sign cancellations within an arrow.
    x = add(f.ap(4), f.ap(8))
    y = add(add(p, p), f.ap(6))
    m2 = mul(p, mul(x, x))
    n2 = mul(f.ap(6), mul(y, y))
    need(add(m2, mul(f.ap(4), mul(y, y))) == one, "unit analysis")
    # n^2 - m^2 in Z[p] is positive by 0.618 < p < 0.619.
    u, a1, v, a3 = add(n2, neg(m2))
    need(a1 == a3 == 0 and 1000*u+min(618*v, 619*v) > 0, "opposite sign")
    return m2, n2


def main():
    old, repaired = program(4)
    _, rival = program(16)
    test_record([old, repaired, rival])
    for bad in (old, rival):
        conflict, _ = transport(bad, 0)
        need(conflict is not None and conflict < len(bad)-3, "open contradiction")
    clocks = []
    for w, split in [(repaired, 0), (old, 1), (repaired, 1), (rival, 1)]:
        conflict, layers = transport(w, split)
        need(conflict is None, "consistent open arrows")
        need(layers[-1] == [(4-bin(i//4).count("1")) % 2 for i in range(64)],
             "canonical parity on every leaf")
        clocks.append(verify_charges(w, layers, split))
    print("KA exact | same 0/10/11 | clocks (size, arrows)", clocks,
          "| leaf-only", orientations(4), "full 1 | hidden", hidden())


if __name__ == "__main__":
    main()
