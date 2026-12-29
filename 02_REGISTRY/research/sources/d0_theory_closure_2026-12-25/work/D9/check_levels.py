"""Finite controls for LEVELS_RU. All inequalities use integers or rational arithmetic."""

from fractions import Fraction as Q
from itertools import product
from math import gcd

import sympy as sp
from check_late_bit import character


def arithmetic():
    # (x^8 - 1)(1 + y^3)=0, x != 1. There are no odd torsion points.
    # Test all points of mu_24^2 on all indicated chains, not just periodic orbits.
    t = sp.symbols("t")
    phi = sp.cyclotomic_poly(24, t)
    roots = [sp.Poly(sp.rem(t**i, phi, t), t) for i in range(24)]
    patterns = {}
    for a, b in product(range(24), repeat=2):
        indices = (0, 8 * a % 24, 3 * b % 24, (8 * a + 3 * b) % 24)
        vals = [sign * roots[i] for sign, i in zip((-1, 1, -1, 1), indices)]
        if sum(vals).is_zero and a != 0:
            assert (24 // gcd(24, a, b)) % 2 == 0
            # Choose a minimal nonempty zero subsum; the remaining pair also vanishes.
            mate = next(i for i in (1, 2, 3) if vals[i] == -vals[0])
            j, k = [i for i in range(1, 4) if i != mate]
            assert vals[j] == -vals[k]
            patterns[a, b] = (mate, indices[mate], (indices[k] - indices[j]) % 24)
    # Distinct components are essential even when all monomial ratios are the same.
    chain = [(3 * 2**i % 24, 0) for i in range(3)]
    assert len({patterns[x] for x in chain}) == 1 and len(set(chain)) == 3
    assert (0, 0) not in patterns
    count = longest = 0
    for z in product(range(24), repeat=2):
        for powers in product((4, 16, 64, 256), repeat=3):
            x = z
            hits = []
            for m in (*powers, 4):
                if x in patterns:
                    hits.append(x)
                x = tuple(a * m % 24 for a in x)
            assert len(hits) == len(set(hits))
            assert len(hits) <= 2
            longest = max(longest, len(hits))
            count += 1
    assert longest == 2
    print(
        "Zero subsums:",
        len(patterns),
        "marked points,",
        count,
        "chains; three equal ratio lists in distinct components",
    )


def powers():
    x = sp.symbols("x")
    w = x
    for k in range(1, 4):
        w = sp.expand((1 - 8 * w + 8 * w**2) ** 2)
        m = 4**k
        assert sp.rem(w - 1, x * (x - 1), x) == 0
        for u in (0, -1, -2, Q(-1, 2)):
            a = 4 * u - 2
            left, right = 2, a
            for _ in range(m - 1):
                left, right = right, a * right - left
            assert sp.Rational(right + 2, 4) == w.subs(x, u)
            if u != 0:
                assert w.subs(x, u) > 1
        # Constraints for the two transitions recovering the conformal factor.
        assert sp.rem(x**m - 1, x * x - 1, x) == 0
    print("Three different refinements, all nine ordered gaps: positive images and divisibilities")


def density():
    count = 0
    for items in product((0, 1), repeat=11):
        for length in (3, 4, 5):
            chosen = [
                i for i in range(len(items)) if items[i] and sum(items[i + 1 : i + 1 + length]) >= 2
            ]
            for k in range(0, len(items), length):
                assert sum(items[k : k + length]) - sum(k <= i < k + length for i in chosen) <= 2
        for q, d in ((Q(1), Q(4, 5)), (Q(2), Q(3, 5)), (Q(19, 10), Q(3, 5))):
            gamma = 1 - (4 / q) * (1 - d)
            assert gamma > 0
            prefix = [0]
            for value in items:
                prefix.append(prefix[-1] + value - d)
            start = prefix.index(min(prefix))
            for k in range(start + 1, len(prefix)):
                assert sum(items[start:k]) >= d * (k - start)
            good = [i - start for i in range(start, len(items)) if items[i]]
            for off, end in zip(good, good[1:]):
                for mid in range(off, end):
                    assert (end - mid) - 1 <= (1 - d) * end
                    assert -mid + (4 / q - 1) * (end - mid) <= 4 / q - gamma * end
            count += 1
    for exponent in range(4, 13):
        n = 2**exponent
        assert sum(2**k for k in range(exponent + 1)) <= 2 * n
        assert sum(range(8, n + 1, 8)) >= n * n // 16
    print(
        "Density and precision budgets:",
        count,
        "prefix tests; sparse and positive-density penalties separated",
    )


def restrict():
    # 4D samples at an isolated retained site. Failure of the same bound with no
    # amplification and the scale D^(4/s - 1) are both visible in this test.
    for d in (4, 16, 64, 256):
        for s in (1, 2):
            # fine value 1 at the old corner, 0 elsewhere. Physical coarse side = one.
            fine_function_error = Q(d**4 - 1, d**4)
            derivative_power = Q(4 * d**s, d**4)
            assert fine_function_error > derivative_power
            assert fine_function_error <= d ** (4 - s) * derivative_power
            assert fine_function_error > Q(1, 8) * d ** (4 - s) * derivative_power
    print("Old-site restriction at 4^1 through 4^4, two norms: amplification required")


def capacities():
    # Aggregate lines with different independent background sizes, and read
    # the optimal sign after the question. Binary label code has padding zeros.
    def experiment(m, n, k):
        size = m * n
        d = (size - 1).bit_length()
        if k >= size:
            return Q(m), Q(k, n)
        total = 0
        for mask in range(2**d):
            votes = [0] * k
            for u in range(size):
                votes[u % k] += character(mask, u)
            total += sum(map(abs, votes))
        bias = Q(total, n * 2**d)
        assert bias**2 <= Q(m * k, n)
        return bias, Q(k, n)

    menus = [(m, n, k, experiment(m, n, k)) for m, n, k in product((2, 3, 5), (1, 2, 4), (1, 3, 5))]
    count = 0
    for (m, _, _, (a, r)), (n, _, _, (b, s)) in product(menus, repeat=2):
        assert (a + b) ** 2 <= (m + n) * (r + s)
        count += 1
    print("Different background registers:", count, "pairs of complete parity tasks")


if __name__ == "__main__":
    arithmetic()
    powers()
    density()
    restrict()
    capacities()
