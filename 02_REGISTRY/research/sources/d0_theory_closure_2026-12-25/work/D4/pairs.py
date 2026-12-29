"""Exact checks for PAIRS. The discretized records use all 148 original sides."""

from fractions import Fraction as Q
from itertools import product, combinations
from math import prod
import sympy as sp

from sample_planes import axes, lines, dot


def kernel():
    from quotient import eta, H, unit, boost

    d = [*sp.symbols("d0:3"), 0]
    x = sp.symbols("x0:3")
    C = [(1 + u) / 2 for u in x] + [1]
    w = sp.Matrix(3, 3, sp.symbols("a0:9"))
    f = sp.Symbol("f")
    A = sp.zeros(4)
    A[:3, :3] = w - f * unit
    A[3, 3] = f
    A[3, :3] = sp.Matrix([sp.symbols("b0:3")])
    # The scalar phi term is estimated separately using the wave equation.
    rows = H(eta, d, C, [0] * 4)[:, :17] * sp.Matrix([*A, 0])

    for i in range(3):
        c = [d[i] * w[j, j] - d[j] * w[j, i] for j in range(3)]
        c2 = [2 * x[i] * d[i] * w[j, j] - 2 * x[j] * d[j] * w[j, i] for j in range(3)]
        R = sum(c)
        old = sum(c2) / 2
        y = 2 * rows[41 + i]
        p = sum(x[j] * d[i] * f - (1 + x[i] + x[j]) * c[j] for j in range(3) if i != j)
        assert sp.expand(-rows[35 + boost(i)] / 2 - R + 2 * d[i] * f) == 0
        assert sp.expand(y - old - p) == 0
        assert sp.expand(y - 2 * old - p) != 0
        assert sp.expand(y + old - p) != 0
    print("C2 B,Y all rows; wrong sign and missing 1/2 rejected")


eps = tuple(product((-1, 1), repeat=3))
pairs = list(combinations(range(3), 2))


def walsh():
    x = sp.symbols("x0:3")
    r = dict(zip(eps, sp.symbols("r0:8")))
    d = {(i, j): sum(a[i] * a[j] * r[a] for a in eps) for i, j in pairs}
    mat = sp.Matrix(
        [
            [x[j] if k == i else x[i] if k == j else 0 for i, j in pairs]
            for k in range(3)
        ]
    )
    assert mat.det() == -2 * prod(x)
    assert mat[:2, :].subs(dict.fromkeys(x, 1)).rank() == 2
    for a in eps:
        total = sum(r.values()) + sum(a[i] * a[j] * v for (i, j), v in d.items())
        assert sp.expand(total - 4 * (r[a] + r[tuple(-v for v in a)])) == 0

    even = [a for a in eps if prod(a) > 0]
    for i in range(3):
        val = lambda a: (1 + dot(a, x)) * a[i]
        assert sp.expand(sum(map(val, even)) - 4 * x[i]) == 0
        for child in even:
            assert sp.expand(sum(val(a) for a in even if a != child) - 4 * x[i]) != 0
    # At q_i=0 the zero row cannot see the indicated component.
    v = sp.Matrix([1, -1, -1])
    assert mat[:2, :].subs(dict.fromkeys(x, 1)) * v == sp.zeros(2, 1)
    print("pair determinant", mat.det(), "all eight sections; missing row loses rank")
    print("111 cancellation, each of 12 dropped contributions rejected")


def parity():
    types = [n for n in axes if 2 in map(abs, n)]
    idx = lambda n: list(map(abs, n)).index(2)
    ct = 0
    for n, m in combinations(types, 2):
        if idx(n) == idx(m):
            continue
        for c, b in product((0, 1), repeat=2):
            missing = [
                v
                for v in product((0, 1), repeat=3)
                if dot(n, v) % 2 != c and dot(m, v) % 2 != b
            ]
            assert len(missing) == 2 and sum(x * y for x, y in zip(*missing)) == 0
            assert all(x + y == 1 for x, y in zip(*missing))
            ct += 1
    print("missing antipodal pairs", ct)

    for v in lines:
        ns = [n for n in axes if dot(n, v) == 0]
        top = [
            u
            for u in product((0, 1), repeat=3)
            if any(u) and all(dot(n, u) % 2 == 0 for n in ns)
        ]
        if v in [(1, 1, 3), (1, 3, 5)]:
            assert top == [(1, 1, 1)]
        if v == (1, 2, 3):
            assert top == [(1, 0, 1)]
        if v == (0, 1, 2):
            count = 0
            for k in (2, 4, 8, 16):
                for p in product(range(k), repeat=3):
                    if any(dot(n, p) % k for n in ns):
                        continue
                    a, b = [dot(n, p) // k % 2 for n in ns]
                    assert (a == b) == (p[0] == 0)
                    assert p[0] in (0, k // 2)
                    count += 1
            print("012 split checks", count)
        print("line", v, "common upper", top)
    for n in types:
        i = idx(n)
        for k in product((0, 1), repeat=3):
            if sum(k) != 1 or dot(n, k) % 2:
                continue
            assert k[i]
            active = [
                q
                for q in product((0, 1), repeat=3)
                if (dot(n, k) + 2 * dot(n, q)) % 4 == 0
            ]
            assert len(active) == 4
            assert all(sum(q) - q[i] == 1 for q in active)
    print("all active children near a single pi have a non-doubled small index")


def slow(s, n):
    from log_band import exact_profile

    f, _ = exact_profile(s, n)
    if s == 0:
        return f, Q(0)
    k = max(0, n.bit_length() - 1 - abs(s).bit_length())
    scale = lambda m: Q(1, 64 * (1 + m).bit_length())
    c = Q(2 ** (k + 1) * abs(s), n) - 1
    assert 0 <= c <= 1
    return f, scale(k) * c + scale(k + 1) * (1 - c)


def records():
    from band import record, all_tests

    for n in (64, 256):
        for site in (0, 1, n // 4):
            cut, worst, fail, vals = all_tests(
                n, "slow", record(n, site, profile_at=slow)
            )
            assert len(vals) == 148 and not fail
            print(n, site, "passed", len(vals), "max/cut", max(worst.values()) / cut)
        for site in range(-n, n + 1):
            assert slow(2 * site, 2 * n) == slow(site, n)
    _, _, fail, _ = all_tests(4096, "wrong", record(4096, 0, True, profile_at=slow))
    assert fail
    print("transverse perturbation", len(fail), "rejections among 148")
    for j in (1 << 8, 1 << 12, 1 << 18, 1 << 28, 1 << 60):
        L = 271 * (1 + j).bit_length()
        lower = Q(L - 271, 64 * (1 + j + L).bit_length())
        print("window", j, "lower bound (r alone)", float(lower))


if __name__ == "__main__":
    kernel()
    walsh()
    parity()
    records()
