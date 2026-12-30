"""All Boolean readers, all pairs on four labels up to denominator four.

Each bit of a Python integer represents a different 4 by 4 comparison
table. Generate joint laws from matched lists of atoms. Check selected
queries independently by the 16 row cuts, without using the coupling
construction in Coupling.lean. No optimization-dependent assertions.
"""
from fractions import Fraction as Q
from itertools import combinations_with_replacement, permutations, product
from math import comb


A = range(4)
N = 1 << 16
ALL = (1 << N) - 1


def require(ok, *data):
    if not ok:
        raise ArithmeticError(data)


def column(k):
    # Bit f of this integer is the prediction (f >> k) & 1.
    stride = 1 << k
    return (ALL // ((1 << stride) + 1)) << stride


BIT = tuple(column(k) for k in range(16))
REFLEXIVE = ALL
for a in A:
    REFLEXIVE &= ALL ^ BIT[5*a]


def thresholds(atoms):
    """Entry k gives all tables that return true at least k times."""
    ge = [ALL] + [0] * (len(atoms) + 1)
    for n, atom in enumerate(atoms, 1):
        yes = BIT[atom]
        for k in range(n, 0, -1):
            ge[k] |= ge[k-1] & yes
    return ge


def marg(atoms):
    return tuple(atoms.count(i) for i in A)


def cut(p, q, bad):
    best = len(p)
    for rows in range(16):
        pay_rows = sum(not (rows >> i & 1) for i in p)
        covered = 0
        for i in A:
            if rows >> i & 1:
                covered |= (bad >> (4*i)) & 15
        pay_cols = sum(covered >> j & 1 for j in q)
        best = min(best, pay_rows + pay_cols)
    return best


def fixed(p, q):
    """Worst number of errors by table, separately for each target."""
    n = len(p)
    atoms = {tuple(sorted(4*i+j for i, j in zip(p, v))) for v in permutations(q)}
    lo, hi = [0]*(n+2), [0]*(n+2)
    for cells in atoms:
        ge = thresholds(cells)
        for k in range(1, n+1):
            lo[k] |= ge[k]                 # expected false
            hi[k] |= ALL ^ ge[n+1-k]       # expected true
    # Independent pairing in n² units. Test the quadratic bound for
    # both decisions on all tables, even when rows or columns vanish.
    ge = thresholds([4*i+j for i in p for j in q])
    for k in range(1, n+1):
        at_least = (k*k + 3)//4
        require(not (lo[k] & ~ge[at_least]), p, q, k, False)
        require(not (hi[k] & ge[n*n + 1 - at_least]), p, q, k, True)
    for expected, flags in enumerate([lo, hi]):
        for f in [0, 65535, 0x6db1, 0xd16b, 0x33cc, 0x8421]:
            bad = f ^ (65535 if expected else 0)
            upper = cut(p, q, bad)
            got = sum(row >> f & 1 for row in flags[1:])
            require(upper == got, p, q, f, expected, upper, got)
    return lo, hi, len(atoms)


def control(n):
    laws = list(combinations_with_replacement(A, n))
    num = sharp = strong = upper = 0
    diag = {p: fixed(p, p) for p in laws}
    for p in laws:
        for q in laws:
            left = diag[p]
            right = diag[q]
            forward = left if p == q else fixed(p, q)
            reverse = left if p == q else fixed(q, p)
            num += forward[2]
            forbidden = [a | b | c | d for a, b, c, d in
                         zip(left[0], forward[1], reverse[1], right[0])]
            best = next(k for k in range(n+1) if ALL ^ forbidden[k+1])
            real = next(k for k in range(n+1) if REFLEXIVE & ~forbidden[k+1])
            common = sum(min(a, b) for a, b in zip(marg(p), marg(q)))
            require(min(2*common, n) <= 2*best <= 2*real, p, q, best, real)
            require(common <= real <= min(2*common, n), p, q, real)
            # The binary rule actually used in the upper bound.
            first = [a >= b for a, b in zip(marg(p), marg(q))]
            f = sum((first[i] != first[j]) << (4*i+j) for i, j in product(A, repeat=2))
            count = sum(mask >> f & 1 for mask in forbidden[1:])
            require(real <= count <= min(2*common, n), p, q, f)
            sharp += (min(2*common, n) == 2*best)
            strong += (common == real)
            upper += (0 < 2*common <= n and best == 2*common)
    require(num == comb(n + 15, 15), n, num)
    return len(laws)**2, num, sharp, strong, upper


def common_draw():
    pairs = list(permutations(A, 2))

    def perm(pair, flags):
        i, j = pair
        if (i < 2) == (j < 2):
            spare = (i ^ 2, j ^ 2)
        else:
            spare = (j ^ 1, i ^ 1)
        y = list(A)
        for k, v in zip(pair, spare):
            if flags >> k & 1:
                y[k], y[v] = y[v], y[k]
        require(sorted(y) == list(A), pair, flags)
        return y

    keep = tests = 0
    for pair in pairs:
        for i in pair:
            for u, v in product(range(16), repeat=2):
                if ((u ^ v) >> i) & 1:
                    continue
                a = perm(pair, u)
                b = perm(pair, v)
                require(a.index(i) == b.index(i), pair, i, u, v)
                keep += 1
    for l, r in product(pairs, repeat=2):
        for a, b in product([0, 1], repeat=2):
            x, y = perm(l, 15*a), perm(r, 15*b)
            err = lambda i, j: ((x[i]//2 != y[j]//2) != (a != b))
            require(not any(err(i, i) for i in A), l, r, a, b)
            require(sum(err(i, j) for i, j in product(A, repeat=2)) == 8, l, r)
            require(all(err(i, i ^ 2) for i in A), l, r, a, b)
            tests += 4
    return keep, tests


def endpoint(k, reflexive):
    # Non-reflexive off the record image, and the sharp small-overlap rule.
    s = Q(k, 48)
    if reflexive or s <= Q(1, 2):
        p = (1-s/2, s/2, 0, 0)
        q = (s/2, 1-s/2, 0, 0)
        f = lambda i, j: (i == 0) != (j == 0)
    else:
        p = (Q(1, 2), Q(1, 2), 0, 0)
        q = (s/2, s/2, (1-s)/2, (1-s)/2)
        f = lambda i, j: i % 2
    require(sum(map(min, p, q)) == s, s)
    words = [tuple(i for i in A for _ in range(int(v[i]*96))) for v in [p, q]]
    for a, b in product(range(2), repeat=2):
        bad = sum((f(i, j) != (a != b)) << (4*i+j) for i, j in product(A, repeat=2))
        require(cut(words[a], words[b], bad) == (2*k if reflexive else min(2*k, 48)), s, a, b)


def negative_branch():
    # C = -1/3, d_i = 1/3. On e0 and e1 use the split {1,2} | {0,3}.
    words = [(1, 2, 3), (0, 2, 3)]
    for a, b in product(range(2), repeat=2):
        bad = sum((((i in (1, 2)) != (j in (1, 2))) != (a != b)) << (4*i+j)
                  for i, j in product(A, repeat=2))
        require(cut(words[a], words[b], bad) == 2, "negative gain", a, b)


def main():
    for k, mask in enumerate(BIT):
        raw = mask.to_bytes(N//8, "little")
        require(all((raw[f//8] >> (f % 8) & 1) == (f >> k & 1)
                    for f in range(N)), "truth bits", k)
    rows = [control(n) for n in range(1, 5)]
    pairs, joints, sharp, strong, upper = map(sum, zip(*rows))
    require((pairs, joints) == (1741, 4844), pairs, joints)
    require((sharp, strong, upper) == (849, 1121, 464), sharp, strong, upper)
    keep, tests = common_draw()
    require((keep, tests) == (3072, 2304), keep, tests)
    for k in range(49):
        endpoint(k, False)
        endpoint(k, True)
    negative_branch()
    print("Ordered pairs:", pairs, "joint laws:", joints, "tables per pair:", N)
    print("Sharp lower bounds:", sharp, "diagonal:", strong, "positive twice-overlap:", upper)
    print("Protected continuations:", keep, "common comparisons:", tests, "overlap grid:", 49)


if __name__ == "__main__":
    main()
