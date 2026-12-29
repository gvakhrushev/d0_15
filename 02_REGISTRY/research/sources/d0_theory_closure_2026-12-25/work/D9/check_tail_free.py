"""Two old secants and root homogeneity. All arithmetic is rational."""

import sympy as s
from itertools import combinations, product
from functools import lru_cache


def verify():
    eta = s.diag(1, -1, -1, -1)
    k = s.Integer(2) ** 15
    e = s.Matrix([[1, 2, 1, 0], [0, 1, 1, 3], [0, 0, 1, 1], [0, 0, 0, 1 / k]])
    ell = s.Rational(3, k)
    y = s.Matrix([1, 1, 2, -1])
    # A very large Lorentz boost, no inverse bound used.
    a = (k + 1 / k) / 2
    b = (k - 1 / k) / 2
    A = s.Matrix([[a, b, 0, 0], [b, a, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    assert A.T * eta * A == eta and A.det() == 1
    c = s.Matrix([2, -1, 0, 3])
    shift = s.Matrix([-1, 2, 4, -2])
    h = s.Rational(1, k**3)

    def price(E, scale, Y):
        S = (shift + A * (scale * E * c)) / scale
        X = A * eta + S * Y.T
        C = E.inv()
        D = C * X * C.T
        return (D - D.T) * E.det()

    def incoming(E, scale):
        return scale * (s.Matrix([3, 5, -7, 11]).T * E * c)[0]

    skew = s.Matrix(4, 4, lambda r, t: t - r)

    @lru_cache(None)
    def score(entries, scale, yy):
        E = s.Matrix(4, 4, entries)
        return price(E, scale, s.Matrix(yy)) + incoming(E, scale) * skew

    def cost(E, scale, Y):
        return score(tuple(E), scale, tuple(Y))

    base = cost(e, ell, y)
    variation = s.zeros(4)
    for i, j in product(range(4), repeat=2):
        u = s.zeros(4)
        u[i, j] = h
        fp = cost(e + u, ell, y)
        fm = cost(e - u, ell, y)
        # Third difference at one raw frame letter is zero.
        assert cost(e + u * 2, ell, y) - 3 * fp + 3 * base - fm == s.zeros(4)
        variation += e[i, j] * (fp - fm) / (2 * h)
    for i in range(4):
        u = s.eye(4).col(i) * h
        variation -= y[i] * (cost(e, ell, y + u) - cost(e, ell, y - u)) / (2 * h)
    variation -= (
        (ell + h) * (cost(e, ell + h, y) - base) + (ell - h) * (base - cost(e, ell - h, y))
    ) / (2 * h)
    assert variation == 2 * price(e, ell, y)
    assert variation != s.zeros(4)
    assert all(variation[i, j] != 2 * base[i, j] for i, j in combinations(range(4), 2))
    print(
        "All six skew components: 16 central frame secants, 4 origin secants and weighted scale secant exact."
    )
    print("Incoming contribution cancelled, remaining root contribution doubled.")


def plane():
    # Test intersections of supports for logarithmic cutoffs, including both signed steps.
    radii = [4**j for j in range(1, 6)]
    centres = [(-1, 1), (5, -6), (71, 3)]

    def distance(x):
        return min(max(abs(a - b) for a, b in zip(x, y)) for y in centres)

    def support(r):
        return set(range(r, 2 * r + 1))

    assert all(not support(a) & support(b) for a, b in combinations(radii, 2))
    for x in product(range(-50, 50), repeat=2):
        d = distance(x)
        for i, k in product(range(2), [-1, 1]):
            u = list(x)
            u[i] += k
            e = distance(u)
            a = [r for r in radii if min(max(0, 2 * r - d), r) != min(max(0, 2 * r - e), r)]
            assert len(a) <= 1
            assert abs(d - e) <= 1
    print("Plane cutoff: both signs, disjoint difference layers.")


if __name__ == "__main__":
    verify()
    plane()
