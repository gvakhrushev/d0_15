"""Finite coefficients in the launch test. No rank or spacetime signature is an input."""

from itertools import permutations, product, combinations
from math import factorial

import numpy as np
import sympy as s


def flat_words(g, links, w, y):
    """Order 2 of the actual signed affine loops. In these tests g is its own inverse.

    Arrays have integer dtype object. The second derivatives of linear
    blocks and twice the first derivatives of shifts are stored as integers.
    """
    d = len(g)
    z = np.zeros_like(g)
    identity = np.eye(d, dtype=object)
    assert np.array_equal(g @ g, identity)
    assert all(not (P.T @ g + g @ P).any() for P in links)
    u = [P + t * identity for P, t in zip(links, w)]
    square = [v @ v for v in u]
    coefficient = 0
    for (i, j), (a, b) in product(permutations(range(d), 2), product((-1, 1), repeat=2)):
        first = z.copy()
        second = z.copy()
        shift = np.zeros(d, dtype=object)
        for k, sign in ((i, a), (j, b), (i, -a), (j, -b)):
            shift += 2 * sign * first[:, k] + u[k][:, k]
            second += square[k] + 2 * sign * (first @ u[k])
            first += sign * u[k]
        assert not first.any()
        M = second @ g + np.outer(shift, y)
        coefficient += a * b * (M[i, j] - M[j, i])
    assert coefficient % 16 == 0
    return coefficient // 16


def flat(g, name):
    d = len(g)
    axes = range(d)
    # No random sampling. All signs use the same non-diagonal test of the probe.
    v = np.array([(3 * i + 2) % 7 - 3 for i in axes], dtype=object)
    w = np.array([(5 * i + 3) % 9 - 4 for i in axes], dtype=object)
    y = np.array([(7 * i + 2) % 11 - 5 for i in axes], dtype=object)
    e = np.eye(d, dtype=object)

    def C(x):
        return [np.outer(u, x) - np.outer(g @ x, u @ g) for u in e]

    def T(A):
        return sum(a[i, :] for i, a in enumerate(A))

    assert np.array_equal(T(C(v)), (d - 1) * v)
    p = []
    for r in axes:
        X = np.array(
            [[(3 * i + 4 * j + 7 * r + i * r) % 13 - 6 for j in axes] for i in axes], dtype=object
        )
        p.append((X - X.T) @ g)

    def quad(P):
        return sum(((P[i] @ P[j] - P[j] @ P[i]) @ g)[i, j] for i, j in permutations(axes, 2))

    def apply(m):
        tr = T(m)
        predicted = quad(m) + (tr - (d - 1) * w) @ y
        actual = flat_words(g, m, w, y)
        assert actual == predicted
        return actual

    plus = apply([a + b for a, b in zip(p, C(v))])
    minus = apply([a - b for a, b in zip(p, C(v))])
    assert plus - minus == 2 * v @ ((d - 1) * y - 2 * (d - 2) * g @ T(p))
    assert flat_words(g, C(w), w, 2 * (d - 2) * g @ w) == -(d - 1) * (d - 2) * (w @ g @ w)
    assert w @ g @ w != 0
    print(
        f"{name}, d={d}: {4 * d * (d - 1)} signed loops, Y factor {2 * (d - 2)}, scalar coefficient {(d - 1) * (d - 2)}"
    )


def trace_form(n):
    return np.eye(n * n, dtype=object).reshape(n, n, n * n).transpose(1, 0, 2).reshape(n * n, n * n)


def moments():
    # Use only the four axes and the two signed pair projections of each pair.
    directions = [s.eye(4)[:, i] for i in range(4)]
    first = sum(r.dot(r) / 3 for r in directions)
    second = sum(r.dot(r) ** 2 / 5 for r in directions)
    for a, b in combinations(directions, 2):
        mixed = sum((a + sign * b).dot(a + sign * b) ** 2 / 5 for sign in (-1, 1))
        second += (mixed - 2 * (a.dot(a) ** 2 + b.dot(b) ** 2) / 5) / 6
    assert (first, second) == (s.Rational(4, 3), s.Rational(8, 5))
    assert second - first**2 == -s.Rational(8, 45)
    print("four spatial axes: 16 directions, E[s]=4/3, E[s^2]=8/5, signed centred moment=-8/45")
    z = s.Symbol("z")

    def M(k):
        return s.Rational(4**k * factorial(k) * factorial(k + 1), factorial(2 * k + 1))

    for k in range(33):
        assert M(k) == s.integrate((k + 1) * (4 * z * (1 - z)) ** k, (z, 0, 1))
        if k > 0:
            assert M(k) * (2 * k + 1) == M(k - 1) * (2 * k + 2)
        # Averaging the k-th moment over a direction in four spatial dimensions.
        avg = s.prod(s.Rational(2 * r - 1, 2 * r + 2) for r in range(1, k + 1))
        assert avg * M(k) == s.Rational(1, 2 * k + 1)
    values = []
    for power in (1, 2, 4, 8, 16):
        poly = s.Poly((1 - (1 - z) ** 2 / 4) ** power, z)
        value = sum(M(k) * poly.nth(k) for k in range(2 * power + 1))
        assert value > 1 and (not values or value > values[-1])
        values.append(value)
    assert values[0] == s.Rational(61, 60)
    print(f"signed test on [0,3]: M(P1)={values[0]}, M(P16)={float(values[-1]):.9g}")
    # Radial Fourier modes with one transverse frequency; source coefficient is 1.
    t = s.Symbol("t")

    def even(k):
        return t ** (2 * k + 1) / (2 * k + 1)

    assert s.diff(even(0), t) == 1
    for k in range(1, 33):
        assert s.diff(even(k), t, 2) == 2 * k * (2 * k - 1) * even(k - 1)
    print("three spatial axes: retarded front, all directional moments through order 64")


if __name__ == "__main__":
    flat(trace_form(2), "M2")
    flat(np.diag([1, -1, -1, -1]).astype(object), "H")
    flat(np.diag([1, -1, -1, -1, -1]).astype(object), "H plus R")
    flat(trace_form(3), "M3")
    moments()
