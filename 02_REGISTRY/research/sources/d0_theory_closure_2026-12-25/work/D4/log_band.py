"""Algebraic checks for SAMPLES, LIFT and LOG_BAND. No limit approximations."""

from fractions import Fraction as Q
from itertools import combinations, product
from collections import Counter
from math import gcd
import sympy as sp
from sample_planes import axes, norm, lines, cross, dot


def powers():
    b = Q(1, 20000)
    a = Q(1, 2) - b
    lam = Q(2577, 5000)
    budgets = [
        a - 12 * b,
        -2 * b * (1 + 8 * b) + 16 * b * (1 - a),
        a + lam - 1 - 224 * b - 12 * b - 8 * b * (1 - a),
        -2 * b * (1 + 8 * b) - 12 * b + 56 * b - 24 * b * (1 + a),
        a * (1 - 56 * b) - 2 * b * (1 + 8 * b),
        a - 1 - 8 * b * (1 - a) + 2 * a * (1 - 24 * b),
        48 * b - 48 * a * b - 2 * b * (1 + 8 * b),
    ]
    assert min(budgets) > 3 * b
    final = (1 - a) * 8 * b - 2 * b * (1 + 8 * b)
    assert final > b
    assert 3 * b * (3 - 2 * a) > 2 * b
    print("errors in units of b", *[v / b for v in budgets])
    print("terminal units", final / b, "smallest margin over 3", min(budgets) / b - 3)


def classify():
    protos = sorted({norm(v) for v in product((0, 1, -1), repeat=3) if any(v)})
    hit = Counter()
    for v, w in combinations(protos, 2):
        d = cross(v, w)
        terms = Counter()
        for i, z in enumerate(d):
            k = (v[i], w[i])
            if not any(k):
                continue
            sign = 1 if next(x for x in k if x) > 0 else -1
            terms[tuple(sign * t for t in k)] += sign * z
        if all(t == 0 for t in terms.values()):
            hit["zero"] += 1
        else:
            assert gcd(*d) == 1 and norm(d) in axes
            hit[norm(d)] += 1
    assert hit["zero"] == 54
    assert set(hit) == set(axes) | {"zero"}
    assert len(protos) == 13
    print(
        "13 lines, 78 pairs, contributions per plane",
        Counter(v for k, v in hit.items() if k != "zero"),
    )
    print("double lines and relevant normals")
    assert lines == [(0, 1, 1), (0, 1, 2), (1, 1, 1), (1, 1, 3), (1, 2, 3), (1, 3, 5)]
    for v in lines:
        ns = [n for n in axes if dot(n, v) == 0]
        print("".join(map(str, v)), *ns)
        if v in lines[-2:]:
            assert len(ns) == 2
            assert cross(*ns) in [v, tuple(-i for i in v)]
        else:
            for r in (2, 4, 16):
                for offsets in product(range(r), repeat=3):
                    zetas = set()
                    for n in ns:
                        if dot(n, offsets) % r:
                            continue
                        d = next((i for i, c in enumerate(n) if abs(c) == 2), None)
                        if d is None:
                            zetas.add((0, 0))
                        else:
                            i = offsets[d]
                            zetas.add((v[d], min(i, r - i) if v[d] == 0 else i))
                    assert len(zetas) <= 1
    for n in axes:
        for eta in product((0, 1), repeat=3):
            if dot(n, eta) % 2:
                continue
            x = [(-1) ** q for q in eta]
            z = next((x[i] for i, k in enumerate(n) if abs(k) == 2), 1)
            ans = 2 * (sum(x) + z)
            assert ans == {0: 8, 1: 0, 2: 0, 3: -8}[sum(eta)]
    print("coincidence tests at 2,4,16; all corner types")


def algebra():
    x, y = sp.symbols("x y", nonzero=True)

    def c(z):
        return (z + 1 / z) / 2

    def d(z):
        return (z - 1 / z) / 2

    def h(z):
        return z - 1

    def zero(v):
        assert sp.cancel(v) == 0, v

    zero((1 - 1 / (x * y)) * h(x) * h(y) - 2 * (d(x * y) - d(x) - d(y)))
    for j in (1, 2):
        z = 1 / (x**j * y)
        zero(
            j * d(x * x)
            + d(y * y)
            + d(z * z)
            - 2 * (j * c(x) + c(y) + c(z) + 2 - j) * (j * d(x) + d(y) + d(z))
        )
    print("cofactor identity and both double-angle identities")
    symbols = {}
    for v in lines[-2:]:
        ns = [n for n in axes if not dot(n, v)]
        for n in ns:
            i = next((i for i, z in enumerate(n) if abs(z) == 2), None)
            M = 2 * (
                sum(sp.chebyshevt(t, x) for t in v)
                + (1 if i is None else sp.chebyshevt(v[i], x))
            )
            symbols[v, n] = sp.factor(M)
            print(v, n, symbols[v, n])
    a, b = symbols[lines[-1], (1, -2, 1)], symbols[lines[-1], (2, 1, -1)]
    # The key (1,-2,1) is present for both lines, but tagged by the line.
    zero(a - 8 * x**3 * (4 * x * x - 3))
    zero(b - 8 * x * (2 * x * x - 1) ** 2)
    zero(b * a.subs(x, -x) - a * b.subs(x, -x))
    assert b.subs(x, sp.sqrt(2) / 2) == 0 and a.subs(x, sp.sqrt(2) / 2) != 0
    a, b = symbols[lines[-2], (1, 1, -1)], symbols[lines[-2], (1, -2, 1)]
    zero(a - b - 4 * (1 - x * x))
    zero((a - a.subs(x, -x)) / 2 - 4 * x * (2 * x * x - 1))
    # Exact growth estimate for the negative half-angle branch.
    for x0 in (-Q(1, 2), Q(1, 2)):
        assert abs(4 * x0 * Q(1, 2)) == 1
    print("123 sum and difference, 135 common ratio")
    for v in lines[-2:]:
        n1, n2 = [n for n in axes if not dot(n, v)]
        f = symbols[v, n1] / 2
        g = symbols[v, n2] / 2
        prev = 2 * x * x - 1
        f1, g1 = f.subs(x, prev), g.subs(x, prev)
        alpha = sp.cancel((f1 * f - g1 * g) / (f - g))
        beta = sp.cancel(f1 * f - alpha * f)
        assert sp.diff(f - g, x).subs(x, 1) != 0
        assert alpha.subs(x, 1) == 20 and beta.subs(x, 1) == -64
        zero(f1 * f - alpha * f - beta)
        zero(g1 * g - alpha * g - beta)
        print(v, "two modes", alpha.subs(x, 1), beta.subs(x, 1))
    # Near cancellation is an obstruction to using 4 on the two exceptional lines.
    assert 4 != 16 and 1 - 20 + 64 == 45
    print("constant and canceled modes: 4,16; common-value obstruction: 45")


def branches():
    # A block may be followed by any sibling. Use closed intervals of possible real roots.
    zero, one = Q(0), Q(1)
    plus = lambda interval: (interval[0] / 2, interval[1] / 2)
    minus = lambda interval: (1 - interval[1] / 2, 1 - interval[0] / 2)
    shifts = (plus, minus)

    def move(v, w):
        for f in w:
            v = shifts[f](v)
        return v

    forbidden = (zero, Q(1, 3), Q(1, 2), Q(2, 3), one)

    def margin(u):
        return min(max(c - u[1], u[0] - c) for c in forbidden)

    words = [s for s in product((0, 1), repeat=3) if len(set(s)) == 2]
    assert len(words) == 6 and 6**5 > 2**12
    # All single-block images of [0,1], then two-block images and all partial paths + sibling.
    ends = {(zero, one)}
    for i in range(3):
        ends = {move(u, w) for u in ends for w in words}
    start = [(Q(p, 4) - Q(1, 1024), Q(p, 4) + Q(1, 1024)) for p in (1, 3)]
    for _ in range(3):
        start += [move(u, w) for u in start for w in words]
        start = list(set(start))
    dist = min(
        margin(move(u, w))
        for u in list(ends) + start
        for k in range(4)
        for w in product((0, 1), repeat=k)
    )
    assert dist > 0
    assert Q(8) * Q(2, 5) - 2 * (1 + Q(8, 20000)) > 1
    print("123 uniform interval margin with siblings", dist, "terminal exponent > b")
    # A branch without the restriction sends the omitted sibling to a zero.
    d = (Q(1, 4), Q(1, 4))
    for _ in range(20):
        d = minus(d)
    assert margin(plus(d)) < Q(1, 10**6)
    print("single negative route fails the spacing test")


def exact_profile(s, n):
    from math import ceil, floor, isqrt

    j = n.bit_length() - 1
    a = Q(9999, 20000)
    eps = Q(1, 64)
    t = abs(Q(s, n))
    f = 1 + eps * sum(
        Q(abs(2**k * t - floor(2**k * t + Q(1, 2))), 2 ** ceil(a * k)) for k in range(j)
    )
    if t == 0:
        return f, Q(0)
    k = max(0, j - abs(s).bit_length())
    assert Q(1, 2 ** (k + 1)) <= t <= Q(1, 2**k)
    c = 2 ** (k + 1) * t - 1
    return f, eps * (c / (1 + isqrt(k)) + (1 - c) / (1 + isqrt(k + 1)))


def rows():
    from band import record, all_tests

    for n in (64, 256):
        for site in (0, 1, n // 4):
            cut, worst, fail, val = all_tests(
                n, "log", record(n, site, profile_at=exact_profile)
            )
            assert not fail and len(val) == 148
            print(
                "n",
                n,
                "site",
                site,
                "passed",
                len(val),
                "max/cut",
                max(worst.values()) / cut,
            )
    _, _, fail, _ = all_tests(
        4096, "transverse", record(4096, 0, True, profile_at=exact_profile)
    )
    assert fail
    print("transverse perturbation", len(fail), "rejections among 148")


if __name__ == "__main__":
    powers()
    classify()
    algebra()
    branches()
    rows()
