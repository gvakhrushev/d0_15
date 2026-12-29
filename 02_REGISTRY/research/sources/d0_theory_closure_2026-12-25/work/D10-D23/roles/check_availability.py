"""Д10. Проверка доступности совпадений после утраты. Только стандартная библиотека."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import prod


def base_mul(a, b):
    """w^i r^j a^s p^t z^k in the central product of two Q8."""
    i, j, s, t = ((a >> v) & 1 for v in range(4))
    m, n, u, v = ((b >> v) & 1 for v in range(4))
    return a ^ b ^ ((i*m + j*n + s*u + t*v + s*m + t*n) % 2 << 4)


def left(g):
    return bytes(base_mul(g, t) for t in range(32))


def compose(*args):
    value = bytes(range(32))
    for perm in args:
        value = bytes(value[i] for i in perm)
    return value


def inverse(perm):
    return bytes(perm.index(i) for i in range(32))


def extra(i):
    alpha = i & 19
    inv = base_mul(alpha, base_mul(alpha, alpha))
    return (base_mul(inv, 19) if i & 4 else inv) ^ ((i & 12) ^ 4)


def swap(i):
    return ((i & 5) << 1) | ((i & 10) >> 1) | (i & 16)


O, Z, W, R, A, P = map(left, (0, 16, 1, 2, 4, 8))
H = [O, W, A, compose(W, A)]
J = [O, P, R, compose(P, R)]


def finite_group(gens):
    words, seen = [O], {O: 0}
    for a in words:
        for b in gens:
            ab = compose(a, b)
            if ab not in seen:
                seen[ab] = len(words)
                words.append(ab)
    mul = [[seen[compose(a, b)] for b in words] for a in words]
    inv = [seen[inverse(a)] for a in words]
    return seen, mul, inv


def det(rows):
    ans = 0
    for perm in permutations(range(4)):
        n = sum(perm[i] > perm[j] for i, j in combinations(range(4), 2))
        ans += (-1)**n * prod(rows[i][j] for i, j in enumerate(perm))
    return ans


def bill(labels, mul, neg, answer):
    # All B, both signs, all possible c. None denotes zero, index 0 the unit.
    amounts = [(2, 0, 0, 0), (0, 2, 0, 0), (0, 0, 2, 0), (0, 0, 0, 2),
               (0, 2, 2, 0), (0, 0, 2, 2), (0, 2, 0, 2)]
    m = 4
    counts = {g: tuple((m + sign*x)//2 for x in row)
              for label, row in zip(labels, amounts)
              for g, sign in ((label, 1), (neg[label], -1))}
    questions = list(range(len(mul))) + [None]
    assert len(questions) == 33
    used, active = 0, 0
    for aa, c, d in product(labels, repeat=3):
        f = answer(aa, c, d)
        active += f is not None
        used += f in counts
    assert (active, used) == (156, 48)

    kernels = {}
    for f, lost in product(questions, list(counts) + [None]):
        n = 0
        for request in questions:
            for b in (0, 1):
                out = b ^ (request == lost) ^ (request == f)
                assert (out == (request == f)) == (b == (request == lost))
                assert (out ^ b ^ (request == lost)) == (request == f)
                assert (out ^ (request == lost) ^ (request == f)) == b
                n += out != b
        assert n == 4*(f != lost)
        kernels[f, lost] = n//2

    totals = [0, 0]
    for args in product(counts, repeat=4):
        weight = prod(counts[g][i] for i, g in enumerate(args))
        f = answer(*args[:3])
        for i, lost in enumerate((args[-1], None)):
            totals[i] += weight*kernels[f, lost]
    dh = det(amounts[:4])
    dj = det([amounts[0]] + amounts[4:])
    assert (dh, dj) == (16, 32)
    assert totals == [4754*m**4 - dh - dj, 2184*m**4]

    def selectors(domain, calls):
        singles = set()
        for query in calls:
            hits = tuple(c for c in domain if query(c))
            if len(hits) == 1:
                singles.add(hits[0])
        return len(singles)

    signed = [c for c in counts if c not in (0, neg[0])]
    n = selectors(signed, (lambda c: answer(0, c, d) == q
                           for d, q in product(counts, repeat=2)))
    assert n == 12
    for roots, indices in ((labels, labels), ([0], labels[1:])):
        dimension = selectors(indices, (lambda c: answer(aa, c, d) in (b, neg[b])
                                        for aa, d, b in product(roots, labels, labels)))
        assert dimension == len(indices)
    print(f"active={active}, occupied={used}, det=({dh},{dj}), "
          f"R_B={totals[0]}, R_empty={totals[1]}, rank=7/6, signed={n}")


def run(name, flip, keep, size, expected, same_axis):
    ids, mul, inv = finite_group(flip + keep + [Z])
    assert len(ids) == size
    labels = [ids[g] for g in flip + keep]
    switch = set(labels[:len(flip)])
    base = labels[0]
    neg = mul[ids[Z]]
    assert all(mul[i][ids[Z]] == neg[i] != i == neg[neg[i]] for i in range(size))
    occupied = set(labels + [neg[t] for t in labels])
    assert len(occupied) == 2*len(labels)
    second = {i: neg[inv[i] if i in switch else mul[base][mul[i][inv[base]]]]
              for i in labels}
    assert len(set(second.values()) | {neg[b] for b in second.values()}) == len(occupied)

    def apply(g, start):
        side, item = start
        return side ^ (g in switch), mul[second[g] if side else g][item]

    def opposite(start):
        side, item = start
        return side, neg[item]

    # Checking unsigned generators suffices for all signs by centrality of Z.
    for start in product((0, 1), range(size)):
        for i in labels:
            assert apply(i, apply(i, start)) == opposite(start)
            assert apply(i, opposite(start)) == opposite(apply(i, start))
        for i, j in permutations(labels, 2):
            comm = apply(i, apply(j, apply(i, apply(j, start))))
            cancel = apply(i, apply(i, apply(j, apply(j, start))))
            assert comm == opposite(start) and cancel == start
            for tau, claimed in product((0, 1), repeat=2):
                delivered = (start, comm)[tau]
                restored = opposite(delivered) if claimed else delivered
                assert (restored == start) == (tau == claimed)
        for i, j, k in product(labels, repeat=3):
            a = apply(i, apply(j, apply(k, start)))
            b = apply(k, apply(i, apply(j, start)))
            if i == j or k not in (i, j):
                assert a == b
            else:
                assert a == opposite(b)
                assert a == (apply(j, start) if k == i else opposite(apply(i, start)))

    def answer(src, c, d):
        f = mul[c][mul[inv[src]][d]]
        g = mul[d][mul[inv[src]][c]]
        return f if f != g else None

    good, check_axis = [], True
    for i, src in enumerate(labels):
        vertices = set(range(len(labels))) - {i}
        arrows = set()
        for j, k in product(range(len(labels)), repeat=2):
            c, d = labels[j], labels[k]
            f, g = answer(src, c, d), answer(src, d, c)
            check_axis &= f is None or f == neg[g]
            if f in occupied:
                assert len({i, j, k}) == 3
                arrows.add((j, k))
            for aa, cc, dd in product((src, neg[src]), (c, neg[c]), (d, neg[d])):
                hit = answer(aa, cc, dd)
                assert (hit in occupied) == (f in occupied)
                if hit in occupied:
                    # Equivalent witness addressing the pair of source questions.
                    assert answer(hit, dd, cc) == aa
        head = {k for j, k in arrows}
        tail = {j for j, k in arrows}
        typed = all(j in (head if (src in switch) == (labels[j] in switch) else tail)
                    for j in vertices)
        if typed:
            assert head == tail == vertices
            assert all((k, j) in arrows for j, k in arrows)
            good.append(i)
        if i == 0:
            reached = {next(iter(vertices))}
            for _ in vertices:
                reached |= {k for j, k in arrows if j in reached}
                reached |= {j for j, k in arrows if k in reached}
            assert (reached == vertices) == (len(labels) == 4 or name == "swap")
            if name != "swap":
                weights = [Q(1, len(vertices)) for v in sorted(vertices)]
                bound = Q(2, len(vertices))
                if name == "six":
                    weights, bound = [Q(w, 7) for w in (1, 1, 1, 2, 2)], Q(2, 7)
                assert sum(weights) == 1
                for v in vertices:
                    assert sum(weights[k-1] for j, k in arrows if j == v) == bound
            if name == "swap":
                assert head == vertices and tail != vertices
            if name == "seven":
                assert len(arrows) == 12
                eps = Q(1, 100)
                for v in vertices:
                    for trans in (False, True):
                        def conditional(k, j):
                            edge = (k, j) if trans else (j, k)
                            return (1-eps)/2 * (edge in arrows) + eps/6
                        assert sum(conditional(k, v) for k in vertices) == 1
                        assert sum(conditional(v, j) for j in vertices) == 1
                        assert sum(conditional(k, v) for k in vertices
                                   if (v, k) in arrows) == 1 - 2*eps/3
                for result in labels[1:]:
                    assert sum(answer(src, labels[j], labels[k]) in (result, neg[result])
                               for j, k in arrows) == 2
                assert all(sum(v == j for j, k in arrows) == 2 for v in vertices)
                assert all(answer(src, c, d) in occupied | {None}
                           for c, d in product(occupied, repeat=2))
    assert check_axis == same_axis
    assert good == expected
    print(f"{name}: names={size}, calls={len(labels)}, sign={int(check_axis)}, "
          f"sources={good}")
    if name == "seven":
        bill(labels, mul, neg, answer)


if __name__ == "__main__":
    run("four-X", H, [], 8, [0, 1, 2, 3], True)
    run("four-D", H[:1], H[1:], 8, [0, 1, 2, 3], True)
    run("seven", H, J[1:], 32, [0], True)
    for tag, rule, size, good in (("six", extra, 128, [0, 1]), ("swap", swap, 64, [])):
        x = bytes(rule(i) for i in range(32))
        if tag == "six":
            assert compose(x, x) == compose(W, inverse(R))
            assert all(compose(x, q) == compose(Z, q, x) for q in (W, R))
        src = compose(P, inverse(x))
        run(tag, [compose(src, h) for h in H], [P, compose(P, R)], size, good, False)
