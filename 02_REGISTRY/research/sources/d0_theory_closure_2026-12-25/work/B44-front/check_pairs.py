"""B44. Recover both signed sums on the second meter from two columns per site."""
from fractions import Fraction
from itertools import combinations, product

import sympy as sp

from check_anti import I, R, verdict
from check_twins import directions, experiment, gamma, paths, sample


V = I.copy()
for a in (1, 2, 3):
    V[0, a] = 2


def pair(c):
    return c, (c + 1) % 4


def colors(last):
    table = [0, 1]
    for m in range(2, last + 1):
        unavailable = {table[i] for i in (m - 1, m // 4, (m + 3) // 4)}
        table.append(min(set(R) - unavailable))
    return table


def registers():
    assert V.det() == 1
    assert (V.T * gamma * V).diagonal() == sp.ones(1, 4)
    for a, b in combinations(R, 2):
        u, v = V[:, a], V[:, b]
        gram = V[:, [a, b]].T * gamma * V[:, [a, b]]
        assert gram.det() < 0
        # Both null lines in every plane. There is no division by a time component.
        p = (u.T * gamma * v)[0]
        for sign in (-1, 1):
            w = u - (p + sign * sp.sqrt(p * p - 1)) * v
            assert (w.T * gamma * w)[0].expand() == 0
    # A projective infinitesimal generator common to two pairs must be scalar.
    # For real Lorentz isometries the proof of this step is in PAIRS_RU.
    g = V.T * gamma * V
    for a, b in combinations(R, 2):
        t = sp.symbols("t:16")
        d = sp.Matrix(4, 4, t)
        skew = g * d + d.T * g - sp.trace(d) * g / 2
        eqs = list(skew)
        for c in (a, b):
            J = I[:, list(pair(c))]
            annihilator = I[:, list(pair((c + 2) % 4))]
            eqs.extend(annihilator.T * d * J)
        A, _ = sp.linear_eq_to_matrix(eqs, t)
        assert A.rank() == 15 and A * sp.Matrix(list(I)) == sp.zeros(A.rows, 1)
    print("Timelike integer basis, all 6 hyperbolic planes and 6 adjacent pair systems: scalar kernel")


def rotate():
    # Keep all seven terms of the triangular stencil. The untested entry in
    # the parent is seen by every one of the seven pairs used on children.
    table = colors(4 * 4096 + 3)
    assert set(table) == set(R)
    assert all(a != b for a, b in zip(table, table[1:]))
    for m in range(2, 4097):
        c = table[m]
        assert set(table[4*m-3:4*m+4]).isdisjoint({c})
    w = {k: 4 - abs(k) for k in range(-3, 4)}
    assert sum(w.values()) == 16
    assert all(w.get(k, 0) - w.get(k+1, 0) == (1 if k >= 0 else -1)
               for k in range(-4, 4))
    for c in R:
        i, j = pair((c + 2) % 4)
        assert {i, j}.isdisjoint(pair(c))
        for other in R:
            assert bool({i, j}.intersection(pair(other))) == (c != other)
        # A genuine undetected skew direction on one grid if the child test is absent.
        A = V.inv().T * (I[:, i] * I[:, j].T - I[:, j] * I[:, i].T) * V.inv()
        J = V[:, list(pair(c))]
        d = gamma.inv() * A
        assert d.rank() == 2 and (A + A.T).is_zero_matrix and (d * J).is_zero_matrix
        assert all((d * V[:, l]).is_zero_matrix == (l in pair(c)) for l in R)
        o = (I - d / 128).inv() * (I + d / 128)
        assert o.T * gamma * o == gamma and o.det() == 1 and o * J == J and o != I
        assert (o + o.inv() - 2 * I) * J == sp.zeros(4, 2)
    print("Color rule:", "".join(str(c) for c in table[:32]))
    print("4 missing entries recovered, 4095 parent addresses tested, stencil 1 2 3 4 3 2 1")


def receipts():
    n = 256
    for flavor, gain in (("A", Fraction(1)), ("B", Fraction(8, 13))):
        read = sample(n, 3, 2, flavor)
        rows, _, fail, _ = experiment(n, read)
        assert len(rows) == 74 and not fail
        blocked = 0
        for a in (0, 1):
            edge = paths(n, read, a)
            for i in R:
                s = edge(0, i, 1) + edge(0, i, -1) - 2 * I
                if a == 0:
                    assert not any(verdict(n, s[:, l]) for l in R)
                    continue
                assert not any(verdict(n, s * x) for x in (I[:, 0], directions[i]))
                for c in R:
                    fails = [verdict(n, s * V[:, l], verify=(i == 0 and c == 0 and l == 1))
                             for l in pair(c)]
                    blocked += int(any(fails))
                    assert bool(any(fails)) == (flavor == "B")
        print(f"n={n} kappa={gain}: 148 old sides pass, 0/4 fixed pairs fail, {blocked}/16 address choices fail")


if __name__ == "__main__":
    registers()
    rotate()
    receipts()
