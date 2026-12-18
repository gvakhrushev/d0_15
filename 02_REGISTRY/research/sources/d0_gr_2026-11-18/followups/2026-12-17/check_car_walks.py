"""All admissible CAR walks. Independent integer count, no prescribed permutation.

Coordinates x,y,z,t here name the roles A,C,D,B. Jordan-Wigner order
in ArchiveCARRelations is A,B,C,D. A product acts on a column from the
right. To append on the right we propagate transposed products on a ket.
"""
from collections import defaultdict
from itertools import product, combinations
from math import comb, factorial, prod
from functools import lru_cache

O = (0, 0, 0, 0)
axes = range(4)
pairs = tuple(combinations(axes, 2))
letters = tuple(product(axes, (-1, 1)))
jw = (0, 2, 3, 1)


def need(ok, msg):
    if not ok:
        raise AssertionError(msg)


def gamma(mask, i):
    sign = (-1)**sum((mask >> r) & 1 for r in axes if jw[r] < jw[i])
    return mask ^ (1 << i), sign


def mask_at(x):
    return sum((r & 1) << i for i, r in enumerate(x))


def target_sign(i, j):
    return gamma(1 << i, j)[1]


def step(x, i, s):
    return x[:i] + (x[i]+s,) + x[i+1:]


def role_checks():
    for mask, i, j in product(range(16), axes, axes):
        def two(a, b):
            m, r = gamma(mask, a)
            n, u = gamma(m, b)
            return n, r*u
        m, s = two(i, j)
        n, t = two(j, i)
        if i == j:
            need((m, s) == (mask, 1), "square of actual Majorana")
        else:
            need((m, s) == (n, -t), "ordered Majoranas")
    need(target_sign(0, 1) != target_sign(1, 0), "old ordered pair")
    need(target_sign(1, 3) != target_sign(0, 3), "do not sort by bit id")


def advance(table):
    # All words ending at x have the same mask. Keep their count, signed sum,
    # and six signed ordered areas sum_{r<s} d_r^i d_s^j. No pair cancellation
    # or continuum approximation is used in the calculation.
    nxt = defaultdict(lambda: [0]*8)
    for x, row in table.items():
        mask = mask_at(x)
        for axis, s in letters:
            y = step(x, axis, s)
            m, sign = gamma(mask, axis)
            need(m == mask_at(y), "occupation is displacement parity")
            dst = nxt[y]
            dst[0] += row[0]
            dst[1] += sign*row[1]
            for k, (i, j) in enumerate(pairs, 2):
                dst[k] += sign*(row[k] + (row[1]*x[i]*s if axis == j else 0))
    return nxt


def compositions(m, n=4):
    if n == 1:
        yield (m,)
        return
    for k in range(m+1):
        for tail in compositions(m-k, n-1):
            yield (k,)+tail


def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def one_axis(k, d, odd):
    if odd:
        return choose(2*k, k+(d-1)//2)-choose(2*k, k+(d+1)//2)
    return choose(2*k, k+d//2)


@lru_cache(None)
def absolute(m, odd1, odd2, even1, even2):
    d = (odd1, odd2, even1, even2)
    return sum(factorial(m)//prod(map(factorial, k)) *
               prod(one_axis(k[i], d[i], i < 2) for i in axes)
               for k in compositions(m-1))


def prediction(m, d, i, j):
    x = sorted((abs(d[i]), abs(d[j])))
    y = sorted(abs(d[l]) for l in axes if l not in (i, j))
    return absolute(m, *x, *y) * (1 if d[i]*d[j] > 0 else -1)


def check_all(max_m):
    table = {O: [1, 1, 0, 0, 0, 0, 0, 0]}
    total = checks = 0
    for m in range(1, max_m+1):
        table = advance(advance(table))
        count = sum(row[0] for row in table.values())
        need(count == 8**(2*m), "all chronological histories")
        total += count
        endpoint_total = 0
        plain, mixed = [0]*6, [0]*6
        for d, row in table.items():
            mask = mask_at(d)
            if mask:
                need(row[1] == 0, "zero scalar amplitude")
            if bin(mask).count("1") != 2:
                if bin(mask).count("1") == 4:
                    need(row[2:] == [0]*6, "four odd directions have zero first response")
                continue
            for b, (i, j) in enumerate(pairs):
                if mask != (1 << i) + (1 << j):
                    need(row[b+2] == 0, "no unintended area")
                    continue
                predicted = prediction(m, d, i, j)
                actual = target_sign(i, j)*row[b+2]
                need(actual == predicted and actual*d[i]*d[j] > 0,
                     f"signed coefficient {2*m}, {d}, {(i,j)}")
                plain[b] += actual
                mixed[b] += actual*d[i]*d[j]
                endpoint_total += 1
        need(plain == [0]*6, "a coherent unsigned sum over endpoints is blind")
        need(mixed == [4*m*16**(m-1)]*6, "all-endpoint displacement moment")
        b = absolute(m, 1, 1, 0, 0)
        need(b >= m*6**(m-1), "wall estimate")
        print("length", 2*m, "all paths", count, "two odd end sites", endpoint_total,
              "unit corner", b, "mixed", mixed[0], flush=True)
        checks += endpoint_total
    print("histories", total, "verified destinations", checks, flush=True)


if __name__ == "__main__":
    role_checks()
    check_all(7)
