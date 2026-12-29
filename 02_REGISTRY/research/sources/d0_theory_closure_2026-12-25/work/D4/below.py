"""Д4. Подъём веса при растущей глубине и показатели до и после оценки."""

from fractions import Fraction as F
from itertools import product


def margins():
    a, k = F(99, 200), F(1, 32)
    b, c = F(144, 1000), F(47, 2000)
    g, l = F(566, 1000), F(1013, 2000)
    stages = {
        "first scale": [a - k - (1 - a) / 4, a - 2 * k, 1 - 4 * k],
        "first curl": [a * (1 + b) - g, 1 - 3 * b - g],
        "second curl": [a * (1 + c) - l, g - 5 * c / 2 - l, 1 - 5 * c / 2 - l],
        "product": [a + l - 1, 3 * a - 1, 2 * a - l],
    }
    # L² times L∞ interpolation would not suffice with these exponents.
    assert 2 * a + l - F(3, 2) < 0
    b, c = F(809, 4000), F(33, 800)
    g, l = F(119, 200), F(2577, 5000)
    stages["fixed first"] = [a * (1 + b) - g, 1 - 2 * b - g]
    stages["fixed second"] = [
        a * (1 + c) - l,
        g - (F(5, 2) - g) * c - l,
        1 - 5 * c / 2 - l,
    ]
    stages["smoothing"] = [a + l - 1 - a / 50, 2 * a - 1 + (1 - a) / 50]
    assert stages["smoothing"] == [F(1, 2000), F(1, 10000)]
    for stage, diffs in stages.items():
        assert min(diffs) > 0
        print(stage, *diffs)


def cell():
    # Lift q from a periodic root by a sum of translates of |q| and
    # trilinear interpolation. Use integer numerators throughout.
    m, radius = 7, 1
    cube = lambda dim: product(range(dim), repeat=3)
    q = {
        (i, j, k): (i * 31 + j * 43 - k * 11 + i * j * k) % 29 - 14
        for i, j, k in cube(m)
    }
    offsets = list(product(range(-radius - 1, radius + 2), repeat=3))
    at = lambda x, r: tuple((v + d) % m for v, d in zip(x, r))
    u = {x: sum(abs(q[at(x, r)]) for r in offsets) for x in q}
    corners = list(cube(2))

    def energy(y, size):
        return sum(
            (y[tuple((j + (a == b)) % size for b, j in enumerate(p))] - v) ** 2
            for p, v in y.items()
            for a in range(3)
        )

    def squares(y):
        return sum(v**2 for v in y.values())

    assert energy(u, m) <= len(offsets) ** 2 * energy(q, m)
    for n in (2, 4, 8):
        mask = {}
        for r in cube(n):
            mask[r] = [
                (
                    a,
                    (r[0] if a[0] else n - r[0])
                    * (r[1] if a[1] else n - r[1])
                    * (r[2] if a[2] else n - r[2]),
                )
                for a in corners
            ]
            assert sum(c for a, c in mask[r]) == n**3
        w = {}
        const = {}
        for x in q:
            vals = {a: u[at(x, a)] for a in corners}
            # The enlarged set includes all eligible root starting nodes.
            hi = max(
                abs(q[at(x, r)]) for r in product(range(-radius, radius + 1), repeat=3)
            )
            assert min(vals.values()) >= hi
            for r, weights in mask.items():
                p = tuple(n * a + b for a, b in zip(x, r))
                w[p] = sum(vals[a] * weight for a, weight in weights)
                assert w[p] >= hi * n**3
                const[p] = q[x]
        assert squares(w) <= n**9 * squares(u)
        assert energy(w, m * n) <= n**7 * energy(u, m)
        assert energy(const, m * n) == n**2 * energy(q, m)
        print(
            "volume, envelope and H1",
            n,
            len(w),
            "constant extension: gradient cost squared",
            n,
        )


if __name__ == "__main__":
    margins()
    cell()
