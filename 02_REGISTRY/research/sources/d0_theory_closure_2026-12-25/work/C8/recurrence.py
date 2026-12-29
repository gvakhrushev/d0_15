"""Independent finite controls for C8's mean-over-levels argument."""
from collections import Counter
from itertools import combinations, product
from math import gcd

import numpy as np
import sympy as sp

from check import G, symbol


def planes():
    axes = [sp.Matrix(a) for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]
    types = Counter()
    for n0 in product(range(-2, 3), repeat=3):
        kind = tuple(sorted(map(abs, n0)))
        if n0[0] <= 0 or kind not in [(1, 1, 1), (1, 1, 2)]:
            continue
        n = sp.Matrix(n0)
        dirs = [v for v in axes if v.dot(n) == 0]
        assert len(dirs) == (3 if kind == (1, 1, 1) else 2)
        for a, b in combinations(dirs, 2):
            assert a.cross(b) in (n, -n)
            assert gcd(*map(int, a.cross(b))) == 1
            if len(dirs) == 3:
                c = next(v for v in dirs if v != a and v != b)
                assert c in (a-b, b-a, a+b, -a-b)
        types[len(dirs)] += 1
    assert types == {2: 12, 3: 4}
    A, B, C = [sp.Matrix(sp.symbols(f"{x}0:4")) for x in "abc"]

    def exterior(x, y):
        return x*y.T-y*x.T

    W = exterior(A, B)-exterior(A, C)-exterior(B, C)
    assert (W-exterior(A+C, B-C)).expand().is_zero_matrix
    assert (W-exterior(A+C, B)+exterior(A, C)).expand().is_zero_matrix
    print("12 planes with two directions, 4 with three; all pair coordinates primitive")


def centering():
    # A test of the order of binary digits in (40) and (41).
    rng = np.random.default_rng(811)
    A = rng.integers(-200, 200, (32, 32, 32))
    cube = np.zeros((1, 3), dtype=int)
    offsets = np.asarray(list(product(range(2), repeat=3)))
    for j in range(1, 6):
        cube = (2*cube[:, None, :]+offsets[None, :, :]).reshape(-1, 3)
        assert len(set(map(tuple, cube))) == 8**j
        step = 32//(2**j)
        values = A[tuple((cube*step).T)]
        assert values.sum() == A[::step, ::step, ::step].sum()
        assert np.sum(values**2) == np.sum(A[::step, ::step, ::step]**2)
    # A bad choice, always the same center, need not preserve mean square.
    assert A[0, 0, 0]**2 != np.mean(A**2)
    print("all 8^5 descendant centers and both empirical moments; fixed center rejected")


def accumulation():
    # A real stored passive rotation, with no claim that the rows pass.
    # Test the response of the missing internal rows at zero frequency.
    W = symbol(G, [0]*4)[17:, 1:]
    assert W.rank() == 28 and W[:, 18:24].rank() == 6
    print("frozen internal rows: all six passive components detected")
    old = None
    for j in range(2, 17):
        n = 2**j
        v = np.arange(n)
        T = sum(np.sin(2*np.pi*((v*2**m) % n)/n)/np.sqrt(m+1) for m in range(j-1))
        expected = sum(1/i for i in range(1, j))/2
        assert abs(np.mean(T*T)-expected) < 1e-12
        K = 2*np.tan(T/(2*n))
        angle = 2*np.arctan(K/2)
        if old is not None:
            assert np.max(abs(old-2*angle[::2])) < 1e-13
        old = angle
        step = np.max(abs(np.roll(T, 1)-T))
        assert step*np.sqrt(j) < 6
        if j in [4, 8, 12, 16]:
            print("j", j, "mean T^2 %.6f, max jump %.6f" % (expected, step))


if __name__ == "__main__":
    planes()
    centering()
    accumulation()
