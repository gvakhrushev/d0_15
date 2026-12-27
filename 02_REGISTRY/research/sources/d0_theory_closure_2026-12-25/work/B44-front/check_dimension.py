"""Dimension, from the number of addresses needed for a genuine refusal."""
from fractions import Fraction as Q
from math import factorial, isqrt
from itertools import product

from sympy import Matrix, diag, eye, zeros

from check_gain import recorder


def nine():
    # Signed tetrahedral rotations, not a four-coordinate block padded by zeros.
    S = Matrix([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
    group = [diag(a, b, a*b) * S**j for a, b, j in
             product((-1, 1), (-1, 1), range(3))]
    assert len(set(tuple(g) for g in group)) == len(group) == 12
    assert all(x*y in group for x, y in product(group, repeat=2))
    units = [eye(3)[:, i]*eye(3)[j, :] for i, j in product(range(3), repeat=2)]
    for i, j in product(range(3), repeat=2):
        E = units[3*i+j]
        assert sum((g[i, j]*g for g in group), zeros(3)) == 4*E
    gram = Matrix([[(u*v).trace() for v in units] for u in units])
    assert gram.eigenvals() == {1: 6, -1: 3}
    u, v, w = units[1], units[3], units[0]
    assert ((u*v-v*u)*w).trace() == 1
    # Prefixes and suffixes prevent a whole simple factor from becoming silent.
    C = u*v-v*u
    assert all(units[3*i]*C*units[j] == units[3*i+j]
               for i, j in product(range(3), repeat=2))
    print("12 обратимых имён. Девять считываемых осей, форма (6,3), порядок различим.")


def dial(n, d, scale):
    # Complete determinant count for the false unit. Units are q D2.
    m, starts = n**6, (n//16)**d
    assert scale % m == 0 and scale % (4*m*n*n) == 0
    delta, rem = divmod(2*(d-1)*(2*scale)**d, m*n*n)
    assert rem == 0
    budget = 32*d*(d-1)*factorial(d)*(16*scale)**(d-1)*starts
    cut = Q(d*(d-1)*factorial(d)*8**(d-1)*starts*m*n*n, 2*scale)
    assert Q(delta, budget) == Q(d-1, 16)/cut
    return Q(delta, budget)


def four(n, scale):
    markers = recorder.late_marker_table()
    m = n**6

    def read(x):
        entries = [0]*74
        for index in (0, 5, 10, 15, 64, 65):
            entries[index] = m
        entries[64] += x[0]*n**5//8
        return tuple(entries)
    values = recorder.issued_differences(n, read, markers, widths=(m, scale))
    budget = 16*192*3*(16*scale)**3*(n//16)**4
    bad = [(i, Q(abs(raw), budget)) for i, pair in enumerate(values)
           for raw in pair if abs(raw) > budget]
    assert bad == [(66, dial(n, 4, scale))]*2


def main():
    nine()
    for n in (64, 256):
        scale = n**12*isqrt(n)
        four(n, scale)
        assert dial(n, 4, scale) > 1 and dial(n, 9, scale) < 1
        print(f"n={n}, отношение к допуску у ложной единицы. "
              f"d=4 даёт {dial(n,4,scale)}, d=9 даёт {dial(n,9,scale)}.")
    n = 4**13
    scale = n**17*isqrt(n)
    assert dial(n, 9, scale) > 1
    print(f"d=9, n=4^13, T=n^17√n. Отказ с отношением {dial(n,9,scale)}.")


if __name__ == "__main__":
    main()
