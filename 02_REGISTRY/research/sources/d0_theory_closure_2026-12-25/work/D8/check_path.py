"""Exact replay of the single path criterion from 7.7a.
No hypothesis on the response of a role on the second side except inverse = sign.
"""

from itertools import product
from collections import Counter


def mul(x, y, ps, qs):
    a, b, c, d = x & 1, (x >> 1) & 1, y & 1, (y >> 1) & 1
    return x ^ y ^ (((a * c * ps + b * d * qs + b * c) % 2) << 2)


def run(ps, qs):
    L = range(8)

    def m(x, y):
        return mul(x, y, ps, qs)

    def inv(x):
        return next(y for y in L if m(x, y) == 0)

    def U(flip, x, y):
        return tuple(8 * (s ^ flip) + m((x, y)[s], g) for s, g in product(range(2), L))

    def possibilities(x):
        yield U(True, x, inv(x) ^ 4)
        if m(x, x) == 4:
            yield from (U(False, x, y) for y in L if m(y, y) == 4)

    def cmp(A, B):
        return tuple(A[i] for i in B)

    def comm(A, B):
        return cmp(A, B) == cmp(B, A)

    def triple(A, B, C):
        return cmp(cmp(A, B), C)

    def loss(r, t, i, state):
        # Old polarity 0, old query "no change", new pair identical.
        d0 = triple(r, t, i)[state] == triple(i, r, t)[state]
        return int(0 ^ d0 ^ True)

    count = Counter()
    Z = tuple(i ^ 4 for i in range(16))
    for K in product(*(possibilities(x) for x in range(4))):
        count["tables"] += 1
        assert all(cmp(q, q) == Z for q in K)
        A, P, Q, R = K
        V = cmp(A, P)
        active = bool(loss(A, P, A, 0))
        assert active == (V[0] != P[A[0]])
        same = [not any(loss(A, P, h, s) for s in (0, 8)) for h in (Q, R)]
        assert same == [comm(V, h) for h in (Q, R)]
        same0 = [not loss(A, P, h, 0) for h in (Q, R)]
        other = any(loss(P, h, P, s) for h in (Q, R) for s in (0, 8))
        assert other == any(not comm(P, h) for h in (Q, R))
        # Try an unlabelled count of all altered roles instead of the list.
        budget = sum(loss(A, P, h, s) for h in K for s in (0, 8))
        assert not active or budget >= 4
        assert not active or all(same) == (budget == 4)
        if ps == qs == 1:
            flip = U(True, 1, 1)
            if K == (A, U(False, 1, 1), U(True, 2, 2), U(True, 3, 3)):
                assert not active and all(same) and other
                count["inactive_example"] += 1
            if K == (A, flip, U(True, 2, 2), U(False, 3, 7)):
                assert active and same == [True, False] and other
                count["missing_axis_example"] += 1
            if K == (A, U(False, 1, 2), U(False, 2, 6), U(False, 3, 7)):
                assert active and all(same0) and not all(same) and other
                count["missing_side_example"] += 1
        if active and all(same) and other:
            assert ps == qs == 1
            assert P[0] // 8 == Q[0] // 8 == R[0] // 8
            for i, j, h in product(range(4), repeat=3):
                w = triple(K[i], K[j], K[h])
                wp = triple(K[h], K[i], K[j])
                if i == j or h not in (i, j):
                    assert w == wp
                else:
                    assert w == cmp(Z, wp)
                    assert w == (K[j] if h == i else cmp(Z, K[i]))
            count["survive"] += 1
        if not active and all(same) and other:
            count["need_active"] += 1
        if active and same[0] and not same[1] and other:
            count["need_last"] += 1
        if active and all(same) and not other:
            count["need_other"] += 1
        if active and all(same0) and not all(same) and other:
            count["need_two_sides"] += 1
    print(ps, qs, dict(count))
    return count


total = sum((run(*s) for s in product(range(2), repeat=2)), Counter())
assert total["survive"] == 2
assert all(
    total[k] == 1 for k in ("inactive_example", "missing_axis_example", "missing_side_example")
)
assert all(total[k] > 0 for k in ("need_active", "need_last", "need_other", "need_two_sides"))
