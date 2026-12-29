"""One more output after exact origin identification. Integers in Z[p], p^2=1-p."""

from dataclasses import dataclass
from itertools import product, combinations
from collections import Counter
from math import comb
from functools import total_ordering


@total_ordering
@dataclass(frozen=True)
class Z:
    a: int
    b: int = 0

    def __add__(self, o):
        return Z(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        return Z(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        a, b, c, d = self.a, self.b, o.a, o.b
        return Z(a * c + b * d, a * d + b * c - b * d)

    def __pow__(self, n):
        if n < 0:
            raise ValueError(n)
        if n == 0:
            return Z(1)
        u = self ** (n // 2)
        return u * u if n % 2 == 0 else u * u * self

    def __lt__(self, o):
        t = self - o
        # compare C+B*sqrt(5) with 0, no floating point
        C = 2 * t.a - t.b
        B = t.b
        if B >= 0:
            return C < 0 and C * C > 5 * B * B
        return C < 0 or C * C < 5 * B * B


zero = Z(0)
one = Z(1)
p = Z(0, 1)
q = p * p
a = one + p
assert p * a == one and q + p == one and p - q == q * p


def realize(z):
    assert zero <= z <= one
    z0 = z
    stack = []
    bound = 5 + 2 * (abs(z.a) + 2 * abs(z.b) + 1).bit_length()
    while z not in (zero, one):
        first = z < p
        stack.append(first)
        z = z * a if first else (z - p) * (a * a)
        assert zero <= z <= one and len(stack) <= bound
    for first in stack[::-1]:
        z = p * z if first else p + q * z
    assert z == z0
    return len(stack)


def joint(r, realize_bits=True):
    u = one - a * r
    v = a * a * r - p
    assert p * u + q * v == q and q * u + p * v == r
    ok = zero <= u <= one and zero <= v <= one
    assert ok == (p * q <= r <= p)
    if not realize_bits:
        return ok, None
    return (True, max(realize(u), realize(v))) if ok else (False, 0)


def golden():
    # Every length-m word with i letters B has mass p^(m+i).
    # Split each multiplicity binomial(m,i) into bounded binary chunks.
    m = 8
    states = {zero}
    for i in range(m + 1):
        n = comb(m, i)
        k = 1
        while n:
            t = min(k, n)
            w = Z(t) * p ** (m + i)
            states |= {z + w for z in states}
            n -= t
            k *= 2
    assert all(x in states for x in (p, q, p * q, one, zero))
    accepted = 0
    height = 0
    for z in sorted(states):
        height = max(height, realize(z))
        ok, d = joint(z)
        height = max(height, d)
        accepted += int(ok)
    assert joint(p)[0] and joint(p * q)[0] and not joint(one)[0] and not joint(zero)[0]
    print("Exact frequencies", len(states), "compatible", accepted, "maximal tested depth", height)


def ballot(runs, counts):
    # One site has 4 equiprobable indices and 2 equally likely requested polarities.
    b = 3 * len(counts)
    A = one - Z(2) * p * q
    bit = zero
    for _ in range(runs):
        bit = bit * A + p * q
    assert Z(2) * bit + A**runs == one
    table = [1]
    for count in counts:
        win = 4 + count
        table = [u * (8 - win) + v * win for u, v in zip(table + [0], [0] + table)]
    assert sum(table) == 2**b
    numerator = sum(table[len(counts) // 2 + 1 :])
    r = Z(numerator) * bit**b
    assert zero <= r <= one
    return joint(r, len(counts) <= 5)


def sweep():
    depth = 0
    accepted = 0
    count = 0
    for n in range(1, 6):
        for clicks in product(range(5), repeat=n):
            count += 1
            ok, d = ballot(12, clicks)
            depth = max(depth, d)
            accepted += int(ok)
    assert 0 < accepted < count
    print("Strict majorities with refusals", count, "compatible", accepted, "maximal depth", depth)
    for n in (16, 64, 256):
        assert ballot(40, [0] * n)[0]
        assert not ballot(40, [1] * n)[0]


def independent():
    # Linear two-wise independence over Z/4 on the binary square.
    sites = list(product((0, 1), repeat=2))
    images = []
    for u, v, w in product(range(4), repeat=3):
        images.append(tuple((u + v * x + w * y) % 4 for x, y in sites))
    for s, t in combinations(range(4), 2):
        assert set(Counter((r[s], r[t]) for r in images).values()) == {4}
    assert len(set(images)) == 64
    # Arbitrary k: construct interpolating indicators in the actual monomial basis.
    points = list(product((0, 1), repeat=4))
    rows = 0
    for k in (1, 2, 3, 4):
        for block in combinations(points, k):
            for x in block:
                literals = [
                    next((i, x[i]) for i in range(4) if x[i] != y[i]) for y in block if y != x
                ]
                for y in block:
                    assert all(y[i] == v for i, v in literals) == (x == y)
                rows += 1
    assert rows == sum(k * comb(16, k) for k in range(1, 5))
    print(
        "Interpolation witnesses",
        rows,
        "two-wise test uses",
        len(set(images)),
        "of",
        4**4,
        "possible texts.",
    )


if __name__ == "__main__":
    golden()
    sweep()
    independent()
