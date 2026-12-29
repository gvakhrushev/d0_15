"""Exact decision trees on signed inputs for TWO_READINGS_RU.md."""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "role_audit"))
from check_order import quaternion, dihedral, quaternion_copy, signed_s3, command, Q


def depth(target, queries):
    """Each node may choose its question from all possible signed probes."""
    @lru_cache(None)
    def best(S):
        if len({target[i] for i in S}) <= 1:
            return 0
        cost = len(target) + 1
        for question in queries:
            blocks = {}
            for i in S:
                blocks.setdefault(question[i], []).append(i)
            if len(blocks) > 1:
                cost = min(cost, 1 + max(best(tuple(T)) for T in blocks.values()))
        return cost

    return best(tuple(range(len(target))))


def problem(label, axes, a, mul, N, distinct=False):
    inputs = tuple(product((1, -1), axes))
    one = inputs[0]
    assert all(mul(x, one) == x == mul(one, x) for x in inputs)
    assert all(mul(mul(x, y), z) == mul(x, mul(y, z)) for x, y, z in product(inputs, repeat=3))
    left = [mul(a, x) for x in inputs]
    right = [mul(x, a) for x in inputs]
    target = [p != q for p, q in zip(left, right)]
    assert sum(target) == 2 * N
    signed, unsigned, opposite, single = [], [], [], []
    for b in inputs:
        def read(y):
            return int(y == b) - int(y == (-b[0], b[1]))
        first = [read(p) if f else 0 for f, p in zip(target, left)]
        signed.append(first)
        unsigned.append(list(map(abs, first)))
        single.append([int(s > 0) for s in first])
        opposite.append([abs(read(p) - read(q)) for p, q in zip(left, right)])
    assert depth(target, signed) == depth(target, unsigned) == N
    assert depth(target, single) == 2 * N
    if len(axes) == 4:
        for i, t in enumerate(inputs):
            if target[i]:
                first, second = unsigned[i], unsigned[inputs.index(left[i])]
                assert [bool(x or y) for x, y in zip(first, second)] == target
    print(f"{label}: d={len(axes)}, first={N}, one polarity={2*N}, difference={depth(target, opposite)}")
    if distinct:
        assert depth(target, opposite) == 2
        active = [k for k, x in enumerate(inputs) if x[0] == 1 and target[k]]
        # The two chosen addresses test the axes of the first products.
        plans = list(combinations([inputs.index(left[i]) for i in active], 2))
        assert len(plans) == 3
        for i, value in enumerate(target):
            success = sum(bool(unsigned[p][i] or unsigned[q][i]) for p, q in plans)
            yes = Fraction(1, 4) + Fraction(3, 4) * Fraction(success, len(plans))
            assert (1-yes if value else yes) == Fraction(1, 4)
        print("S3±: each signed input has error 1/4 at the randomized boundary")


def full_meetings():
    count = 0
    for kind, (r, t), side, g, s, x in product(("X", "D"), permutations((1, 2, 3), 2),
                                               (0, 1), Q, (1, -1), range(4)):
        start = side, g
        a = quaternion((1, r), (1, t))
        def pair(value):
            out = command(kind, r, command(kind, t, value))
            assert out == (value[0], quaternion(a, value[1]))
            return out
        first = pair(command(kind, x, start, s < 0))
        last = command(kind, x, pair(start), s < 0)
        assert (first != last) == (x in (r, t))
        if first != last:
            expected = command(kind, t if x == r else r, start, (s < 0) ^ (x == t))
            assert first == expected
            assert first[0] == last[0] and first[1] == (-last[1][0], last[1][1])
        count += 1
    print(f"Sk19: {count} full meetings, X and D, old signed axes and sides")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions must be enabled")
    full_meetings()
    problem("Q8", range(4), (1, 1), quaternion, 2)
    problem("D4", range(4), (1, 1), dihedral, 2)
    problem("S3±", tuple(permutations(range(3))), (1, (1, 2, 0)), signed_s3, 3, True)
    problem("Q8 x C2", tuple(product(range(4), range(2))), (1, (1, 0)), quaternion_copy, 4)
