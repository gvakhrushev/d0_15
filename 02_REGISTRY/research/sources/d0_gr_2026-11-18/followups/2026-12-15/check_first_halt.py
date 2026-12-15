"""KB. Exact first-halt and interference checks on the binary incidence."""
from collections import Counter
from itertools import product

import check_cylinder_clock as f
from check_single_sign_clock_gauge import add, mul, need, neg, one, p, total, zero


def gram(C):
    return f.join(C.adj(), C)


def signed_tree():
    # Repeated genuine golden splits. At each split Z signs can flip the
    # second input. Keep all decisions until the last addition.
    G = f.golden(2, 1)[0]
    Z = f.plain([{0: one}, {1: neg(one)}], 2)
    steps = [G, G, G, Z]  # read the two columns, keeping all paths
    actions = f.serial(steps)
    # Express the first-quadrant rotation obtained by changing end signs.
    x = add(f.ap(4), f.ap(8))
    y = add(add(p, p), f.ap(6))
    C, S = mul(f.ap(1), x), mul(p, y)
    need(actions.cols[0] == {0: neg(C), 1: neg(S)}, "triple angle")
    need(actions.cols[1] == {0: neg(S), 1: C}, "other column")
    for j in range(2):
        paths = [(j, one, 0)]
        for step in steps:
            paths = [(i, mul(z, u), k+(0 if step is Z else 1+(i != r)))
                     for r, z, k in paths for i, u in step.cols[r].items()]
        need(total(f.ap(2*k) for _, _, k in paths) == one, "full raw tree")
        need(total(mul(u, u) for _, u, _ in paths) == one, "square norm")
        for i in range(2):
            need(total(u for r, u, _ in paths if i == r) == actions.cols[j][i],
                 "coherent sum")
        need(len(paths) == 8, "eight paths before addition")
    return Counter(k for _, _, k in paths)

def analyse(depth, flips, triple=None):
    # Root plus every detail, by a recursive orthogonal analysis on leaves.
    M = 2**depth
    G = f.golden(2, 1)[0]
    A = f.eye(M)
    edges = []
    for height in range(depth):
        stride = 2**height
        layer = f.eye(M)
        for offset in range(0, M, 2*stride):
            node = M//(2*stride)-1+offset//(2*stride)
            C, S = G.cols[0][0], G.cols[0][1]
            if node == triple:
                g3 = f.serial([G]*3)
                C, S = neg(g3.cols[0][0]), g3.cols[0][1]
            if flips[node]:
                C, S = S, C
            r, t = offset, offset+stride
            edges.append((r, t))
            layer.cols[r] = {r: C, t: neg(S)}
            layer.cols[t] = {r: S, t: C}
        A = f.join(layer, A)
    need(gram(A) == f.eye(M), "square orthogonal analysis")
    # Add a disjoint parent at each vertex, using actual canonical births.
    W = f.stack(A, f.eye(M-1))
    last = f.eye(2*M-1)
    for detail in range(1, M):
        parent = M+detail-1
        edges.append((parent, detail))
        last.cols[parent] = {parent: f.ap(1), detail: p}
        last.cols[detail] = {parent: neg(p), detail: f.ap(1)}
    B = f.join(last, W)
    need(gram(B) == f.eye(2*M-1), "all parents and all details")
    need(all(len(col) == 2*depth+1 for col in B.cols[:M]), "leaf routes")
    need(all(len(col) == 2 for col in B.cols[M:]), "birth columns")
    components = list(range(2*M-1))
    for i, j in edges:
        u, v = components[i], components[j]
        need(u != v, "tree never rejoins")
        components = [v if c == u else c for c in components]
    need(len(set(components)) == 1, "one connected component")
    return A, B


def tight(depth):
    M = 2**depth
    # For arbitrary orientation the root cost distribution is the same.
    cost = {f.ap(k): k for k in range(1, 2*depth+1)}
    raw = Counter()
    for x in product(range(2), repeat=depth):
        raw[depth+sum(x)] += 1
    candidates = 0
    for bits in product(range(2), repeat=M-1):
        A, B = analyse(depth, bits)
        k = [cost[col[0]] for col in A.cols]
        need(Counter(k) == raw, "full tree histogram")
        if all((u-depth-bin(j).count("1")) % 2 == 0 for j, u in enumerate(k)):
            candidates += 1
        need(all(col[0] != zero for col in B.cols[:M]), "dense root")
    need(candidates > 1, "leaf parity not sufficient")
    return candidates


def check_projection():
    # All binary linear permutations in three bits. No probability rounding.
    delta = add(p, neg(f.ap(4)))
    delta_powers = [f.ap(0), delta, mul(delta, delta), mul(delta, mul(delta, delta))]
    weights = [f.ap(2*(3+bin(j).count("1"))) for j in range(8)]

    def bit(u, j):
        return bin(u & j).count("1") % 2

    def mass(rows):
        sums = [zero]*(2**len(rows))
        for j, wt in enumerate(weights):
            index = sum(bit(u, j) << i for i, u in enumerate(rows))
            sums[index] = add(sums[index], wt)
        return sums

    seen = products = triangular = 0
    for u, v, w in product(range(1, 8), repeat=3):
        if u == v or w in (u, v, u ^ v):
            continue
        seen += 1
        old, new, joint = mass([u]), mass([v, w]), mass([u, v, w])
        x, y, z = [delta_powers[bin(i).count("1")] for i in (v, w, v ^ w)]
        need(mul((2, 0, 0, 0), add(new[0], new[2])) == add(one, x), "KB10 head")
        need(mul((4, 0, 0, 0), new[1]) == add(add(one, neg(x)), add(y, neg(z))),
             "KB10 10")
        if old[0] == p and new[0] == f.ap(4):
            products += 1
            need(joint == [mul(a, b) for b in new for a in old], "KB15")
        signs = True
        for i in range(3):
            for prefix in range(2**i):
                group = joint[prefix::2**i]
                signs &= total(group[::2]) in (mul(p, total(group)), mul(f.ap(4), total(group)))
        staircase = (bin(u).count("1") == 1 and bin(v & ~u).count("1") == 1)
        need(signs == staircase, "KB14 conditional masses")
        triangular += int(signs)
    need((seen, products, triangular) == (168, 18, 48), "all three-bit maps")
    return seen, products, triangular


def conjugate_size(row):
    # Take squared moduli after p -> -1/p and a -> i/sqrt(p).
    result = zero
    for z in row.values():
        even = add((z[0], 0, 0, 0), mul((z[2], 0, 0, 0), neg(f.ap(-2))))
        odd = add((z[1], 0, 0, 0), mul((z[3], 0, 0, 0), neg(f.ap(-2))))
        result = add(result, add(mul(even, even), mul(f.ap(-2), mul(odd, odd))))
    return result


def archive_gap():
    canonical, _ = analyse(2, (0, 0, 0))
    mixed, _ = analyse(2, (0, 0, 1))
    # Outputs in analyse() occupy (root, detail 0, old detail, detail 1).
    CX = f.cx(4, 2, 1)[0]
    S = f.eye(4)
    S.cols[3][3] = neg(one)
    need(f.serial([CX, canonical, S]) == mixed, "carried test")
    J = f.stack(f.birth(1)[0], f.birth(1)[0])
    P = f.plain([{0: one}, {}, {1: one}, {}], 2)
    old, _ = analyse(1, (0,))
    need(f.serial([J, CX, mixed, P]) == old, "moving inclusion")
    shrink = f.eye(2)
    shrink.cols[1][1] = add(f.ap(3), f.ap(3))
    need(f.serial([J, mixed, P]) == f.join(old, shrink), "fixed inclusion")
    contracted = mixed.adj().cols[0]
    contracted = {y: add(mul(f.ap(1), contracted[y]), mul(p, contracted[y+2]))
                  for y in range(2)}
    value = total(mul(x, x) for x in contracted.values())
    gap = mul(add(f.ap(6), f.ap(6)), add(one, neg(shrink.cols[1][1])))
    need(value != one and add(value, gap) == one, "KB15b sharp gap")


def main():
    archive_gap()
    hist = signed_tree()
    depth = 3
    M = 2**depth
    bits = (0,)*(M-1)
    base, W = analyse(depth, bits)
    changed, V = analyse(depth, bits, triple=0)
    need([set(col) for col in W.cols] == [set(col) for col in V.cols],
         "same support")
    need(V != W, "different completion")
    L = add(f.ap(-2), f.ap(-4))
    L3 = mul(L, mul(L, L))
    need(conjugate_size(base.adj().cols[0]) == L3, "KB6")
    level3 = add(mul((4, 0, 0, 0), L3), neg(mul((3, 0, 0, 0), L)))
    need(conjugate_size(changed.adj().cols[0]) == mul(level3, mul(L, L)), "KB5")
    print("KB | linear, split, triangular", check_projection(), "| triple costs", sorted(hist.items()), "| vertices", 2*M-1,
          "| tree edges", 2*M-2, "| root-only orientations", tight(depth))


if __name__ == "__main__":
    main()
