"""C8. Two prescribed layers, including the collisions at gaps zero and one."""
from collections import Counter, defaultdict
from functools import reduce
from itertools import product
from math import gcd

import numpy as np
import sympy as sp

from interference import axes, shape, index, actions, a1, b1, d, v, eps, mu, BASE, ETA


def directions():
    dirs = [u for u in product(range(-1, 2), repeat=3) if any(u)]
    for a, b in product(dirs, repeat=2):
        n = tuple(map(int, np.cross(a, b)))
        if all(n):
            yield a, b, n


def kind(u):
    return tuple(sorted(map(abs, u)))


def sine_transform(u, n):
    return tuple(sum(y*(1 if x > 0 else -1) for x, y in zip(u, n) if abs(x) == k)
                 for k in sorted(set(map(abs, u))-{0}))


def collisions():
    roots = defaultdict(list)
    for gap in range(15):
        for a, b, n in directions():
            if not gap and (kind(a), a) > (kind(b), b):
                continue
            u = tuple(x+(-2)**gap*y for x, y in zip(a, b))
            assert reduce(gcd, u) == 1
            slow = tuple(x+y for x, y in zip(a, b))
            response = sine_transform(u, n)
            if gap >= 2:
                assert len(set(kind(u))) == 3 and min(kind(u)) >= 1
            assert bool(any(response)) == (kind(u) != (0, 1, 1))
            roots[u].append((gap, a, b, slow, response))
    short = Counter()
    for u, values in roots.items():
        if values[0][0] >= 2:
            assert len(values) == 1
            continue
        short[kind(u), len(values), len(set(line[3] for line in values))] += 1
        for s in {line[3] for line in values}:
            grouped = [line for line in values if line[3] == s]
            if len(grouped) > 1:
                assert kind(u) in [(0, 1, 1), (0, 1, 2)]
                assert all(gap == 0 for gap, *_ in grouped)
                assert tuple(-x for x in grouped[0][-1]) == grouped[1][-1]
    assert len(list(directions())) == 192
    assert sum(k*v for (_, k, _), v in short.items()) == 288
    print("Small gaps: (absolute coordinates, pairs, slow phases) and counts")
    print(sorted(short.items()))
    print("Primitive roots, unique signed pairs for gaps 2 through 14")
    # A countercheck: only one of these three births uses two equal layer numbers.
    for g, a, b, s, z in roots[(1, 1, 2)]:
        print("u=112", "gap", g, "a", a, "b", b, "slow", s, "sine weights", z)
    for g, a, b, s, z in roots[(0, 1, 2)]:
        print("u=012", "gap", g, "a", a, "b", b, "slow", s, "sine weights", z)


def aliases():
    pairs = list(directions())
    resolution = 18
    unit = 1 << resolution
    period = 3*unit

    def weight(t):
        return unit if t >= 0 else (-1)**(-t)*(unit >> (-t))

    def key(i, j, a, b):
        return tuple((weight(i)*x+weight(j)*y) % period for x, y in zip(a, b))

    same_v = defaultdict(set)
    for gap in range(9):
        for a, b, _ in pairs:
            if gap == 0 and (kind(a), a) > (kind(b), b):
                continue
            u = tuple(x+(-2)**gap*y for x, y in zip(a, b))
            same_v[u].add((gap, a, b))
    for l in (0, 1, 2, 5, 9):
        # Both indices are relative to the old grid. Index l denotes the tail.
        found = defaultdict(set)
        for i in range(-resolution, l+1):
            for j in range(i, l+1):
                for a, b, _ in pairs:
                    if i == j and (kind(a), a) > (kind(b), b):
                        continue
                    found[key(i, j, a, b)].add((i, j, a, b))
        for a, b, _ in pairs:
            expected = {(-4, m, a, b) for m in range(l+1)}
            assert found[key(-4, 0, a, b)] == expected
        for u, group in same_v.items():
            for gap, a, b in group:
                m = -4-gap
                expected = {(m, m+t, x, y) for t, x, y in group}
                assert found[key(m, -4, a, b)] == expected
    print("Exact signed lifts: 18 older levels, 5 depths, gaps 0..8 and the entire tail")


def profile(j, n, unused=0.):
    f = np.zeros(n.shape, complex)
    for m in range(3, j+1):
        coef = (-1)**(m-3)*(m**-3+((m+1)**-3 if m < j else 0.))
        f += coef*(np.exp(2j*np.pi*index(m)*2.**(-j)*(n@axes.T))-1.)
    return f, None


def alternating():
    f = sp.Rational(1, 27)
    B = sp.Matrix([[sp.Rational(float(val)) for val in row] for row in BASE])
    g = B.T*sp.Matrix(ETA).applyfunc(lambda a: sp.Rational(float(a)))*B
    D = sp.Matrix(d)
    assert (D.T*g*D)[0] == -2
    answer = -B.det()*(D.T*g*D)[0]*(1-6*sp.Rational(eps)*f)*sp.Rational(mu)**2
    assert answer == sp.Rational(35, 4608)
    print("Exact alternating-tail mean", answer)
    amp = np.cross((d-1j*v)[:3], (d+1j*v)[:3])*eps**2/4
    assert abs(amp).max() == 1/128
    k = a1+4*b1
    assert np.array_equal(k, [5, 3, 4, 0])
    rng = np.random.default_rng(1072)
    n = rng.integers(-7, 7, (24, 4))
    for j in range(3, 16):
        old = shape(profile(j, n)[0])
        new = shape(profile(j+1, n*2)[0])
        assert np.max(abs(old-new)) < 1.e-13
    print("Stored profile, surviving pair at gap two: u=534, max |cross|=1/128")
    for j in (3, 4):
        de, dk, pred, raw = actions(j, profile)
        assert abs(raw-float(answer)) < 1.e-14
        assert abs(de+dk-pred) < 3.e-8
        print(f"j={j}  e={de:.9f}  K={dk:.9f}  full={de+dk:.9f}  quadratic={pred:.9f}")


if __name__ == "__main__":
    collisions()
    aliases()
    alternating()
