"""Д10. Один источник, два порядка и обе полярности прежних вопросов."""
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from math import comb

from check_occupied import early, inverse, mul, response

Z = 4


def graph():
    for m in (4, 5):
        pairs = tuple(combinations(range(m), 2))
        accepted, top = [], 0
        for mask in range(1 << len(pairs)):
            edges = {e for i, e in enumerate(pairs) if mask >> i & 1}
            if any(set(combinations(block, 2)) <= edges for block in combinations(range(m), 4)):
                continue
            degrees = sorted(sum(v in e for e in edges) for v in range(m))
            if m == 4 and degrees[-1] == 3:
                continue
            if m == 5 and len(edges) >= 8:
                assert degrees == [3, 3, 3, 3, 4]
                missing = set(pairs) - edges
                assert len(missing) == 2 and len(set().union(*missing)) == 4
                accepted.append(missing)
                continue
            top = max(top, len(edges))
        assert top == (4 if m == 4 else 7)
        assert len(accepted) == (0 if m == 4 else 15)
        assert Q(2*top, (m+1)**3) < Q(24, 343)
    assert Q(90, 1331) < Q(24, 343) < Q(6, 64)
    print("Fixed source: graph bounds at N=5,6 are 4,7 edges. All 15 exceptional graphs have two disjoint missing edges.")


def table(p_squares=True, q_squares=True):
    # Ordered generators 1,2 and 8,16. Generators in the two blocks commute.
    def sign(x, y):
        a = bool(x & 2) * bool(y & 1) + bool(x & 16) * bool(y & 8)
        for i in (1, 2, 8, 16):
            if (p_squares if i < 4 else q_squares) and x & y & i:
                a += 1
        return Z*(a % 2)

    return [[x ^ y ^ sign(x, y) for y in range(32)] for x in range(32)]


def inv(t, x):
    return x ^ t[x][x]


def rho(t, labels, a):
    seen = 0
    for c, d, b in product(labels, repeat=3):
        u = t[c][t[inv(t, a)][d]]
        v = t[d][t[inv(t, a)][c]]
        seen += (u == b and v == (Z ^ b)) or (v == b and u == (Z ^ b))
    return Q(seen, len(labels)**3)


def sharp():
    for squares in (False, True):
        t = table(squares)
        for g in range(8):
            labels = [t[g][k] for k in range(4)]
            assert all(rho(t, labels, a) == Q(3, 32) for a in labels)
        assert sum(t[i][i] == Z for i in (1, 2, 3)) == (3 if squares else 1)
    t = table(True, False)
    seven = (0, 1, 2, 3, 9, 10, 11)
    assert rho(t, seven, 0) == Q(24, 343)
    assert all(t[t[x][y]][w] == t[x][t[y][w]] for x, y, w in product(range(16), repeat=3))
    print("Quaternion and dihedral groups: 3/32 at every source. Seven occupied pairs in Q8 x C2: 24/343 at identity.")


def det(rows):
    out = 0
    for perm in permutations(range(4)):
        s = (-1)**sum(a > b for i, a in enumerate(perm) for b in perm[i+1:])
        for i, j in enumerate(perm):
            s *= rows[i][j]
        out += s
    return out


P, R = (1, 2, 3), (8, 16, 24)
H = ((1, 1, 1, 1), (1, -1, 1, -1), (1, 1, -1, -1), (1, -1, -1, 1))


def counts(m, n, length=1, flip=False):
    t = table()
    labels = (0,) + P[:m] + R[:n]
    pairs = len(labels)
    assert pairs == m+n+1
    flips = (1,) + (0,)*m + (1,)*n
    for side, x in product((0, 1), range(32)):
        def call(i, state):
            sa, name = state
            g = labels[i]
            if sa:
                g = Z ^ (inv(t, g) if flips[i] else g)
            return sa ^ flips[i], t[g][name]

        for i in range(pairs):
            assert call(i, call(i, (side, x))) == (side, x ^ Z)
            for j in range(i):
                a, u = call(i, call(j, (side, x)))
                b, v = call(j, call(i, (side, x)))
                assert a == b and u == (v ^ Z)

    s = {x ^ v for x in labels for v in (0, Z)}
    small, full = (None, *sorted(s)), (None, *range(32))
    columns = [[] for _ in range(4)]
    rows = {}
    for i, x in enumerate(labels):
        row = []
        for j in range(4):
            if length == 1:
                sign = H[i % 4][j]*(-1 if i == 0 and flip else 1)
                signed = (sign,)
            else:
                signed = [1 if (2*i+j+k+i*j) % 5 < 3 else -1 for k in range(length)]
            columns[j].extend(x ^ (Z if d < 0 else 0) for d in signed)
            row.append(sum(signed))
        rows[x] = row

    blocks = [block for block in (P, R) if set(block) <= s]
    ell = len(blocks)
    k = comb(pairs, 3)-m*n-4*ell
    delta = sum(det([rows[i] for i in (0,) + block]) for block in blocks)
    assert abs(delta) <= 16*length**4*ell
    cost = [0, 0, 0, 0]
    both = first = 0
    for a, c, d, b in product(*columns):
        u = t[c][t[inv(t, a)][d]]
        v = t[d][t[inv(t, a)][c]]
        f = u if u != v else None
        for i, (cs, lost) in enumerate(product((small, full), (b, None))):
            cost[i] += sum((q == lost) ^ (q == f) for q in cs)
        changed_same, changed_other = ((q == b) ^ (q == f) for q in (b, Z ^ b))
        success = not changed_same or changed_other
        assert success == (f in (b, b ^ Z))
        both += success
        first += success and a in (0, Z)
    M = (pairs*length)**4
    assert 2*M-cost[0] == (6*pairs*k+24*ell)*length**4+delta
    assert cost[1] == 6*pairs*(k+8*ell)*length**4
    assert 2*M-cost[2] == 24*ell*length**4+delta
    assert cost[3] == 12*pairs*(k+4*ell)*length**4
    good = pairs == 4 and ell == 1
    r, r0 = Q(2*M-cost[0], M), Q(cost[3], M)
    assert (0 < r < Q(98, 625)) == good
    assert (cost[2] < 2*M and Q(84, 125) < r0 < Q(7, 9)) == good
    assert both == 24*ell*length**4 and first == 6*ell*length**4
    assert (Q(both, M) > Q(24, 625)) == (Q(first*pairs, M) > Q(6, 125)) == good
    return r, r0


def sums():
    for m, n in product(range(4), repeat=2):
        counts(m, n, 2)
        counts(m, n)
    assert {counts(3, 0, flip=v)[0] for v in (True, False)} == {Q(1, 32), Q(5, 32)}
    assert min(counts(3, 1, flip=v)[0] for v in (True, False)) == Q(98, 625)
    assert Q(98, 625)-Q(5, 32) == Q(11, 20000)
    assert counts(1, 1)[0] == 0
    assert [counts(3, n)[1] for n in (0, 1, 2)] == [Q(3, 4), Q(84, 125), Q(7, 9)]
    print("Direct b' counts: 1/32 to 5/32, first larger value 98/625, gap 11/20000.")
    print("Full register, zero d, sizes 4,5,6: 3/4,84/125,7/9. Both sign tests agree.")


def sides():
    p, q, r = 8, 1, 2
    h = mul(p, inverse(mul(q, r)))
    for names, flips, positive in (
        ((0, 1, 2, 3), (1, 0, 0, 0), 1),
        ((0, 1, 2, 3), (1, 1, 1, 1), 1),
        ((h, mul(h, q), mul(h, r), p), (1, 1, 1, 0), 3)
    ):
        early(names, flips, range(16))
        s = {x ^ b for x in names for b in (0, Z)}
        assert len(s) == 8 and (0 in s) == (positive == 1)
        answers = [response(*a) for a in product(s, repeat=3)]
        assert set(answers) == s | {None} and answers.count(None) == 320
        for i, a in enumerate(names):
            for j, b in enumerate(names):
                assert (mul(a, b) == 0) - (mul(a, b) == Z) == (0 if i != j else 1 if i < positive else -1)

    # s^k i^a, i s i^{-1}=s^{-1}, i^2=s^6. Four side-changing calls.
    def times(x, y):
        k, a = x
        l, b = y
        return (k+(-1)**a*l+6*a*b) % 12, a ^ b

    def rev(x):
        k, a = x
        return (-(-1)**a*(k+6*a)) % 12, a

    group = tuple(product(range(12), range(2)))
    z = (6, 0)
    assert all(times(x, rev(x)) == (0, 0) for x in group)
    assert all(times(times(x, y), w) == times(x, times(y, w)) for x, y, w in product(group, repeat=3))
    a, b, g = (3, 0), (11, 1), (0, 1)
    labels = tuple(times(g, x) for x in ((0, 0), a, b, times(a, b)))
    s = {times(sign, x) for x in labels for sign in ((0, 0), z)}
    assert [times(x, x) for x in labels] == [z, z, (2, 0), (8, 0)]
    assert all(times(rev(u), v) == times(z, times(rev(v), u)) for u, v in permutations(labels, 2))
    for u, v, w in product(s, repeat=3):
        assert times(v, times(rev(u), w)) in s
    print("All three side choices: 512 triples each, 192 active each. Both +--- and +++- occur. Two negative squares alone do not force the form.")


if __name__ == "__main__":
    graph()
    sharp()
    sums()
    sides()
