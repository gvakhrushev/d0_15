"""Exact old-bit tables in DIRECTIONS_RU. No external packages."""
from collections import Counter
from fractions import Fraction as R
from itertools import permutations, product

# An element is a base-group name and a sign. None is loss zero.
def neg(x):
    return x[0], 1 - x[1]


def data(kind):
    if kind in ("Q8", "D8", "Q8xC2"):
        def mul(x, y):
            u, v = x[0], y[0]
            a, b, c, d = u & 1, u >> 1 & 1, v & 1, v >> 1 & 1
            e = b*c + (a*c + b*d if kind != "D8" else 0)
            return u ^ v, x[1] ^ y[1] ^ (e % 2)
        base = list(range(8 if kind == "Q8xC2" else 4))
        occupied = [(t, 0) for t in base]
    if kind == "S3":
        base = list(permutations(range(3)))
        def mul(x, y):
            return tuple(x[0][i] for i in y[0]), x[1] ^ y[1]
        occupied = [(t, 0) for t in base]
    if kind == "H3":
        base = list(product(range(3), repeat=3))
        def mul(x, y):
            (a, b, c), (u, v, w) = x[0], y[0]
            return ((a+u) % 3, (b+v) % 3, (c+w+a*v) % 3), x[1] ^ y[1]
        occupied = [((0, 0, 0), 0), ((1, 0, 0), 0), ((0, 1, 0), 0),
                    ((1, 1, 0), 1)]
    unit = (base[0], 0)
    group = list(product(base, range(2)))
    inv = {x: next(y for y in group if mul(x, y) == unit) for x in group}

    def both(a, c, d):
        return mul(mul(c, inv[a]), d), mul(mul(d, inv[a]), c)

    return both, occupied


def flip(d, f, c):
    # b xor b' from (Sk18), including a missing f outside the questions.
    return int((c == d) != (c == f))


def hit(d, f, c):
    return int(bool(flip(d, f, c)) != (c == d))


def loss(both, a, c, d):
    u, v = both(a, c, d)
    return u if u != v else None


def count(both, xs):
    # Compare the anchored source with a fixed question at the lost corner.
    ref, n = xs[0], len(xs)
    actual = paired = onesided = 0
    for c, d, b in product(xs, repeat=3):
        u, v = both(ref, c, d)
        event = u == neg(v) and u in (b, neg(b))
        actual += event
        h = []
        for first, second in ((d, c), (c, d)):
            f = loss(both, b, first, second)
            at = hit(None, f, ref) + hit(None, f, neg(ref))
            assert at == (1 - flip(ref, f, ref) + flip(ref, f, neg(ref)))
            assert at == (hit(neg(ref), f, ref)
                          + hit(neg(ref), loss(both, neg(b), first, second), ref))
            h.append(at)
        assert event == h[0] * h[1]
        paired += h[0] * h[1]
        onesided += h[0]
    assert actual == paired
    return R(actual, n**3), R(onesided, n**3)


def bounds():
    for n in range(1, 8):
        total = (n-1)*(n-2) if n > 1 else 0
        excess = total - (n**3//12 + 1)
        assert excess == [-1, -1, -1, 0, 1, 1, 1][n-1]
    assert R(42, 8**3) < R(1, 12)
    assert (1 - R(1, 17))*R(3, 32) == (1 + R(1, 17))*R(1, 12)
    for kind in ("Q8", "D8", "S3", "H3"):
        both, xs = data(kind)
        p, j = count(both, xs)
        print(kind, "rho", p, "one order", j)
        assert (p > R(24, 343)) == (j > R(1, 12))
    both, xs = data("Q8xC2")
    p, j = count(both, [xs[i] for i in (0, 1, 2, 3, 5, 6, 7)])
    assert p == j == R(24, 343)
    print("seven directions", p, j)


def column(xs, i, t):
    # Saturated signs in four independently numbered slots.
    negative = (bin(i & t).count("1") + int(i == 3)) % 2
    return neg(xs[i]) if negative else xs[i]


def saturated():
    for kind in ("Q8", "H3"):
        both, xs = data(kind)
        for r in range(4):
            kept = []
            for triple in product(range(4), repeat=3):
                args = [column(xs, i, t ^ r) for t, i in enumerate(triple)]
                if flip(None, loss(both, *args), xs[0]):
                    kept.append(triple)
            assert kept == [(3, 1, 2)]
        print(kind, "fixed question on four routings:", kept)
    totals = Counter()
    for signs in product((1, -1), repeat=9):
        marks = 0
        for perm in permutations(range(3)):
            invs = sum(i > j for t, i in enumerate(perm) for j in perm[t+1:])
            sign = (-1)**invs
            for i, j in enumerate(perm):
                sign *= signs[3*i+j]
            marks += (sign > 0)
        totals[marks] += 1
    assert set(totals) == {1, 3, 5}
    print("three-column counts", sorted(totals.items()))


def no_change_only():
    both, xs = data("Q8xC2")
    target = xs[:4]
    wrong = xs[:3] + [xs[7]]
    def call(i, row, point):
        side, x = point
        out = both(xs[0], row[i], x)[0] if i else (neg(x) if side else x)
        return 1 - side, out

    for row in (target, wrong):
        for s, v, i, j in product(range(2), xs + list(map(neg, xs)), range(4), range(4)):
            ij = call(i, row, call(j, row, (s, v)))
            if i == j:
                assert ij == (s, neg(v))
            else:
                ji = call(j, row, call(i, row, (s, v)))
                assert ij == (s, neg(ji[1]))
    for t in product(range(4), repeat=3):
        assert len({flip(None, loss(both, *(u[i] for i in t)), None)
                    for u in (target, wrong)}) == 1
        active = len(set(t)) == 3
        for args in product(*[(wrong[i], neg(wrong[i])) for i in t]):
            f = loss(both, *args)
            signed = wrong + list(map(neg, wrong))
            assert (f is not None) == active and f not in signed
            for d in [None] + signed:
                changes = sum(flip(d, f, c) for c in [None] + signed)
                assert changes == (int(active) if d is None else 2-int(active))
    vals = [count(both, u)[0] for u in (target, wrong)]
    assert vals == [R(3, 32), 0]
    print("same zero question, rho", *vals)


def original():
    both, xs = data("Q8")
    for T in (1, 2):
        L = 16*T
        # Exact register for e=I and the unchanged-order d=0 question.
        tokens = [[(xs[i] if k < L//2 + T*(i == j) else neg(xs[i]))
                   for i in range(4) for k in range(L)] for j in range(4)]
        counts = [Counter(row) for row in tokens]
        q = 2 * 16**2  # a sample known multiplicity, normalized back out
        m = (4*L)**4
        # Old roles A,C,D,B = 1,j,k,i in dictionary 0,2,3,1.
        for shift in range(4):
            freq = Counter()
            for a, c, d in product(xs + list(map(neg, xs)), repeat=3):
                freq[loss(both, a, c, d)] += (counts[0 ^ shift][a] *
                    counts[2 ^ shift][c] * counts[3 ^ shift][d] * (4*L))
            assert sum(freq.values()) == m
            assert sum(2*k for f, k in freq.items() if f is not None) == 192 * L**4
            # The sign of the lost number may be saturated in the active block.
            for weight in (counts[1 ^ shift], Counter({v: L for v in xs})):
                k_eq = k_z = 0
                for d, w in weight.items():
                    for f, v in freq.items():
                        k_eq += w*v*(1-flip(d, f, d))
                        k_z += w*v*(1-flip(d, f, neg(d)))
                factor = m*4*L
                assert R(k_z-k_eq, factor) == R(29, 32)
                assert R(11, 12) - R(29, 32) == R(1, 96)
                for trial in (R(k_eq, factor), 1-R(k_z, factor)):
                    assert 2*trial > (1 + R(1, 512))/12
            for i in range(4):
                c = xs[i]
                keep = [q * (m - freq[k]) for k in (c, neg(c))]
                assert 2 - R(sum(keep), q*m) == R(3, 32)
                for kept in keep:
                    assert 2*(1 - R(kept, q*m)) > (1 + R(1, 512))/12
                for c0 in (c, neg(c)):
                    weight = counts[1 ^ shift]
                    t = R(weight[c0], 4*L)
                    active = sum(v*w*flip(d, f, c0) for d, v in weight.items()
                                 for f, w in freq.items())
                    assert (R(active, m*4*L) - t)/(1-2*t) == R(freq[c0], m)
        print("old thresholds L", L, "block ratio", R(3, 32),
              "ordinary corrections", 192*L**4)


if __name__ == "__main__":
    bounds()
    saturated()
    no_change_only()
    original()
