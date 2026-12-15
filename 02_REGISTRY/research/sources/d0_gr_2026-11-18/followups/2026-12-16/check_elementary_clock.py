"""KN. Exact codes, calibration from the existing forbidden word, two-rail clock."""

from check_complete_path_codes import a, add, f, ge, mul, need, neg, one, p, total, zero
from check_coherent_copy import effect, program, transport
from check_integer_execution import H


# Each tuple is (first-halt word, row, sign).
empty = (("", 0, 1),)
ref = (("0", 0, 1), ("10", 0, -1))
left = (("0", 1, 1), ("10", 0, 1))
right = (("00", 0, -1), ("010", 0, 1), ("10", 1, 1))
other0 = (("0", 0, 1), ("100", 1, 1), ("1010", 0, -1))
other1 = (("0", 1, 1), ("1000", 1, -1), ("10010", 0, 1), ("1010", 0, -1))


def read(leaves):
    for word, i, sign in leaves:
        need(word.replace("10", "").replace("0", "") == "" and
             i in (0, 1) and sign in (-1, 1), "syntax")
        need(sum(z.startswith(word) for z, _, _ in leaves) == 1, "prefix-free")
    mass = [zero, zero]
    raw = [zero, zero]
    for word, i, sign in leaves:
        weight = f.ap(2*len(word))
        mass[i] = add(mass[i], weight)
        raw[i] = add(raw[i], weight if sign == 1 else neg(weight))
    need(total(mass) == one, "all leaves")
    return mass, raw


def pair(trees):
    signed, absolute = [], []
    for d, leaves in enumerate(trees):
        masses, raw = read(leaves)
        absolute.append(dict(enumerate(masses)))
        signed.append({i: mul(z, f.ap(-3*(d+1-i))) for i, z in enumerate(raw)})
    U, M = f.plain(signed, 2), f.plain(absolute, 2)
    need(f.join(U.adj(), U) == f.eye(2), "orthogonal")
    need(M.adj() == M, "row and column sums")
    return U


def codes():
    for d, tree in enumerate((empty, ref)):
        need(read(tree)[1] == [f.ap(6*d), zero], "contact")
    gold, other = pair((left, right)), pair((other0, other1))
    need(gold == f.golden(2, 1)[0], "golden angle")
    need(other.cols[0] == {0: add(f.ap(3), f.ap(3)), 1: f.ap(6)}, "rival")
    for U in (gold, other):
        X = f.plain([{1: one}, {0: one}], 2)
        xuv = f.serial([f.birth(1)[0], X, U, X])
        need((1 not in xuv.cols[0]) == (U == gold), "actual forbidden output")
    # Glue across two births. The raw composed norm already exceeds unit mass.
    two = f.serial([f.birth(1)[0], f.birth(2)[0]])
    raw = [mul(two.cols[0][j], f.ap(3*((j == 1) or (j == 2)))) for j in range(4)]
    need(raw == [p, f.ap(6), f.ap(6), f.ap(4)], "two births")
    need(ge(total(raw), one) and total(raw) != one, "strict positive obstruction")
    for u, r in ((p, f.ap(4)), (f.ap(4), p)):
        need(add(mul(u, u), mul(r, r)) == add(f.ap(4), f.ap(8)), "two leaves")


def support_check(word):
    # Delay tail and helper births. Move G_b after the encoder, including
    # both CX. All earlier operations are independent of t in the nominal word.
    bank = [f.plain(B.cols[:32], 32) for B in word[4:-6]]
    inside = word[-5:-2]+[word[-6]]+word[-2:]
    body = (word[:3]+bank+[f.birth(32)[0], f.birth(64)[0]]+
            [f.stack(B, B) for B in inside])
    issue, layers = transport(body, 0)
    need(issue is None and layers[-1] == [H(j, 5) for j in range(128)], "helper")
    index = len(body)-5
    before = f.serial(body[:index])
    got = set()
    for col in before.cols:
        for j, z in col.items():
            if j & 16 and not j & 32:
                need(mul(a, z) == mul(p, col[j+32]), "fresh flipped tail")
                got.add(layers[index][j])
    need(got == {0, 1}, "both types seen")
    final = f.serial(body)
    need(final == f.serial(word+[f.birth(64)[0]]), "delayed births on all inputs")
    need(all(not (j & 16 and j & 32) for col in final.cols for j in col), "11")
    need(effect(final, 16) == effect(f.serial(word), 16), "same marked effect")


def dual(word):
    fail, tags = transport(word, 0)
    sizes = [len(x.src) for x in word]
    need(fail is None and tags[-1] == [H(j, 4) for j in range(sizes[-1])], "KH")
    passive = [B if len(B.dst) != len(B.src) else f.eye(len(B.src))
               for B in word[:-1]]
    n = sum(sizes)
    count = 2*n + sizes[-1]-sizes[0]
    d = [k for row in tags[:-1] for k in row]
    off = [sum(sizes[:j]) for j in range(len(word))]
    aux = []
    for j, m in enumerate(sizes):
        layer = [H(k, (m//4).bit_length()-1) for k in range(m)]
        d.extend(layer)
        if j+1 < len(sizes) and m < sizes[j+1]:
            need(tags[j] == layer, "birth")
            aux.extend(1-k for k in layer)
    d.extend(aux)
    need(len(d) == count, "all degrees")
    T = f.plain([{} for _ in d], count)
    detail = 2*n

    def place(B, source, target):
        for j, col in enumerate(B.cols):
            need(not T.cols[source[j]], "disjoint inputs")
            T.cols[source[j]] = {target[i]: z for i, z in col.items()}

    def part(j, rail):
        return list(range(rail*n+off[j], rail*n+off[j]+sizes[j]))

    place(f.eye(4), part(0, 1), part(0, 0))
    place(word[-1], part(-1, 0), part(-1, 1))
    for j, B in enumerate(word[:-1]):
        m = sizes[j]
        if m == sizes[j+1]:
            place(B, part(j, 0), part(j+1, 0))
            place(f.eye(m), part(j+1, 1), part(j, 1))
        else:
            G = f.golden(2*m, m)[0]
            extra = list(range(detail, detail+m))
            detail += m
            place(G, part(j, 0)+extra, part(j+1, 0))
            place(G.adj(), part(j+1, 1), part(j, 1)+extra)
    need(detail == count and f.join(T.adj(), T) == f.eye(count), "entire step")
    raw = f.Map([3*x for x in d], [3*x for x in d], [])
    rows = [zero]*count
    lib = [read(b) for b in (empty, ref, left, right)]
    for j, col in enumerate(T.cols):
        paid = {}
        for i, z in col.items():
            if len(col) == 1:
                need(d[i] == d[j], "monomial grading")
                mass, vector = lib[d[j]]
                index = 0
            else:
                mass, vector = lib[2+d[j]]
                index = d[j] if d[i] != d[j] else 1-d[j]
            rows[i] = add(rows[i], mass[index])
            v = vector[index] if ge(vector[index], zero) else neg(vector[index])
            paid[i] = v if z in (one, a, p) else neg(v)
        raw.cols.append(paid)
    need(rows == [one]*count, "unsigned doubly stochastic")
    need(raw.unit() == T, "all columns reconstructed")
    need(f.join(raw, raw).unit() == f.join(T, T), "inverse Gram")
    need(f.join(raw, raw, False).unit() != f.join(T, T), "scalar sewing differs")

    # Compression to first return from active columns. No artificial projections
    # in the clock, and all active terminal inputs, including dirty ones, tested.
    current = f.plain([{n+off[-1]+i: x for i, x in c.items()}
                       for c in word[-1].cols], count)
    hit = f.plain([{} for _ in word[-1].cols], n)
    for _ in range(len(word)+1):
        for k, col in enumerate(current.cols):
            for i in list(col):
                if i < n:
                    f.scatter(hit.cols[k], i, col.pop(i))
        current = f.join(T, current)
    need(not any(current.cols), "return complete")
    ref_return = f.direct_return(sizes, passive)
    need(hit == f.join(ref_return, word[-1]), "raw terminal return G3")

    forward, back = [f.eye(4)], [f.eye(4)]
    for B, J in zip(word[:-1], passive):
        forward.append(f.join(B, forward[-1]))
        back.append(f.join(J, back[-1]))
    cut = f.stack(*(forward+back))
    cut.dst += [0]*(count-2*n)
    moved = f.join(T, cut)
    reduced = f.join(cut.adj(), moved)
    Q = f.complement(reduced.adj())
    direct = f.join(back[-1].adj(), f.serial(word))
    expected = f.complement(direct.adj())
    start = 4*(len(word)-1)
    for j, col in enumerate(Q.cols):
        i = j-start
        want = {start+k: z for k, z in expected.cols[i].items()} if 0 <= i < 4 else {}
        need(col == want, "every leakage column")
    need(any(expected.cols), "nontrivial feedback")
    # Flip every passive birth to the noncanonical transpose of the rival.
    V = f.plain([dict(c) for c in T.cols], count)
    rival = pair((other0, other1)).adj()
    extra = 2*n
    for j, m in enumerate(sizes[:-1]):
        if m == sizes[j+1]:
            continue
        for i in range(m):
            targets = (n+off[j]+i, extra+i)
            for b, col in enumerate(rival.cols):
                V.cols[n+off[j+1]+i+b*m] = {targets[r]: z for r, z in col.items()}
        extra += m
    need(f.join(V.adj(), V) == f.eye(count), "unitary rival")
    Q2 = f.complement(f.join(cut.adj(), f.join(V, cut)).adj())
    need(Q2.cols[:4*len(word)] == Q.cols[:4*len(word)], "active columns unchanged")
    overlap = total(mul(z, (a, p)[i]) for i, z in rival.adj().cols[0].items())
    delta = add(one, neg(mul(overlap, overlap)))
    need(delta != zero, "passive cost actually different")
    for j, col in enumerate(Q2.cols[4*len(word):]):
        k = j//4
        expect = {4*len(word)+j: delta} if k and sizes[k] != sizes[k-1] else {}
        need(col == expect, "KN4 on every passive input")
    print("KN clock:", count, "coordinates,", len(Q.cols), "active columns, G3 and F exact")


if __name__ == "__main__":
    codes()
    sample = program(4)[1]+[f.cx(64, 4, 8)[0]]*2
    support_check(sample)
    dual(sample)
