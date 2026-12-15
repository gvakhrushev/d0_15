"""KI. Integer positive histories, first-halt partitions and the absolute clock."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "2026-12-15"))
from check_coherent_copy import f, transport
from check_return_selection import ge
from check_single_sign_clock_gauge import a, add, mul, need, neg, one, p, total, zero
from check_zero_action import rot_power


def half(x):
    u, odd, v, tail = x
    need(odd == tail == u % 2 == v % 2 == 0, "KI2 integral halves")
    return u//2, 0, v//2, 0


def positive(x):
    return x if ge(x, zero) else neg(x)


def slices(m, z, zz):
    peak = maxabs(z, zz)
    need(ge(mul(mul(m, m), f.ap(34)), mul(peak, peak)), "KI3 margin")
    u = half(add(z, zz))
    v = mul(f.ap(-6), half(add(z, neg(zz))))
    b = half(add(m, neg(add(positive(u), positive(v)))))
    need(b != zero and ge(b, zero), "KI4 positive reserve")
    # Each group gives a signed quantity and the last labels in both laws.
    fixed = ((1, 2), (1, 2))
    return ((u, fixed), (v, ((1, 2), (2, 1))), (b, fixed), (neg(b), fixed))


def maxabs(x, y):
    return positive(x) if ge(positive(x), positive(y)) else positive(y)


def frontier(groups):
    # Compute numbers of leaves, without expanding the entire tree.
    for k in range(1, 500):
        counts = [mul(positive(x), f.ap(-2*k)) for x, _ in groups]
        if all(u >= 0 and w >= 0 and v == t == 0 for u, v, w, t in counts):
            break
    else:
        raise ArithmeticError("insufficient depth for this finite example")
    left, right = 1, 0
    for _ in range(k):
        left, right = left+right, left
    need(total(counts) == (left, 0, right, 0), "KI5 complete prefix")
    for (x, permutations), count in zip(groups, counts):
        need(mul(count, f.ap(2*k)) == positive(x), "exact assignment")
        need(all(sorted(pair) == [1, 2] for pair in permutations), "same histogram")
    return k


def read(groups, side):
    mass = response = zero
    for x, permutations in groups:
        first, second = permutations[side]
        for i, length in enumerate((first, second)):
            leaf = mul(x, f.ap(2*length))
            mass = add(mass, positive(leaf))
            flip = i == 1 and permutations[0] != permutations[1]
            response = add(response, neg(leaf) if flip else leaf)
    return mass, response


def rotation(pair, row, col, analysis=False):
    c, s = pair
    if row == col:
        return c
    return neg(s) if (row == 1) == analysis else s


def clock(head, sign):
    # Head and tail. Include an independently routed sign or a CX pair
    # and two last identical CX, the second of which is the real final g.
    r, t, n = 4, 8, 16
    C, U, G = f.cx(n, r, t)[0], f.source(n)[0], f.golden(n, r)[0]
    word = [f.birth(r)[0], f.birth(t)[0], G, G]+[U if sign else C]*2+[C, C]
    issue, layers = transport(word, 0)
    need(issue is None and layers[-1] == layers[2], "KH7")
    sizes = [len(X.src) for X in word]
    info = [6*((size//4).bit_length()-1)+3*d
            for size, layer in zip(sizes, layers) for d in layer]
    Y = f.plain([{} for _ in range(n)], sum(sizes))
    for j, col in enumerate(Y.cols):
        b, e, spin = int(bool(j & t)), int(bool(j & r)), j % 4
        mean = (a, p)[b]
        col[spin] = mul(mean, head[e])
        for bit in (0, 1):
            unit = (neg(p), a)[bit]
            col[4+spin+bit*r] = mul(unit, mul(mean, rotation(head, 1, e, True)))
            col[12+j % t+bit*t] = mul(unit, (neg(p), a)[b])
    if head == (a, p):
        passive = word[:2]+[f.eye(n)]*(len(word)-3)
        need(Y == f.direct_return(sizes, passive), "exact G3 on original law")
    T = f.clock(word, Y)
    need(f.join(T.adj(), T) == f.eye(len(info)), "full orthogonal clock")
    return T, info, sizes


def masses(T, sizes):
    out = []
    exponent = {f.ap(k): k for k in range(7)}
    for j, col in enumerate(T.cols):
        row = {}
        for i, t in col.items():
            if j >= sum(sizes[:-1]):
                steps = 3 if 4 <= i < 12 else 2
            else:
                steps = int(len(col) == 2)
            k = exponent[positive_monomial(t, exponent)]
            row[i] = f.ap(2*(3*steps-k))
        out.append(row)
    M = f.plain(out, len(T.cols))
    for side in M, M.adj():
        need(all(total(col.values()) == one for col in side.cols), "bistochastic")
    return M


def positive_monomial(t, exponent):
    return t if t in exponent else neg(t)


def check_clock(head):
    T, info, sizes = clock((a, p), False)
    U, other, _ = clock(head, False)
    need(other == info and T != U, "same addressing, different closing")
    M = masses(T, sizes)
    n = len(info)
    odd = [f.plain([{} for _ in info], n) for _ in range(2)]
    largest = 0
    changed = 0
    for j, col in enumerate(M.cols):
        groups = []
        for i, m in col.items():
            z, zz = [mul(f.ap(30+info[j]-info[i]), X.cols[j][i]) for X in (T, U)]
            parts = slices(m, z, zz)
            groups.extend(parts)
            if z != zz:
                need(j >= sum(sizes[:-1]), "same open history")
                changed += 1
            for side, q in enumerate((z, zz)):
                weight, response = read(parts, side)
                need((weight, response) == (m, q), "KI7 reconstruction")
                odd[side].cols[j][i] = response
        largest = max(largest, frontier(groups))
    need(changed > 0, "altered assignment is visible")
    for X, W in zip((T, U), odd):
        V, Y = f.eye(n), f.eye(n)
        for length in range(1, 6):
            V, Y = f.join(X, V), f.join(W, Y)
            normalized = f.plain([
                {i: mul(y, f.ap(info[i]-info[j]-30*length)) for i, y in col.items()}
                for j, col in enumerate(Y.cols)], n)
            need(V == normalized, "KI9 iteration, signed sector")
            need(Y != V, "dropping normalization changes absolute clock")
    return n, changed, largest


def even():
    # The absolute SourceI permutation on the four labels is a pair of
    # transpositions, also the action of i on Q8/{1,-1} in a suitable basis.
    def build(sign):
        T, info, sizes = clock((a, p), sign)
        M = masses(T, sizes)
        return f.plain([{i: mul(x, f.ap(info[i]-info[j])) for i, x in col.items()}
                        for j, col in enumerate(M.cols)], len(info)), sizes
    A, sizes = build(False)
    B, _ = build(True)
    D = f.join(f.source(16)[0], f.cx(16, 4, 8)[0])
    Q = f.stack(*(f.plain([{i: one for i in col} for col in D.cols], 16)
                  if k == 5 else f.eye(n) for k, n in enumerate(sizes)))
    need(A != B and f.join(Q, Q.adj()) == f.eye(len(A.cols)), "internal change")
    need(f.join(Q, f.join(A, Q.adj())) == B, "KI11 full even conjugation")
    need(f.join(A.adj(), A) != f.eye(len(A.cols)), "G13 not applicable")


if __name__ == "__main__":
    even()
    for k in (1, 2, 5, 13):
        c, s = rot_power((a, p), 4*k-1)
        head = (neg(c), s) if k % 2 else (c, neg(s))
        print("KI", k, "dimension, changed arrows, max K", check_clock(head))
