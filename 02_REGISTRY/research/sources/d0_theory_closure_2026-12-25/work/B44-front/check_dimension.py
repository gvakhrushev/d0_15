"""Dimension, from the number of addresses needed for a genuine refusal."""
from fractions import Fraction as Q
from math import factorial, isqrt
from itertools import permutations, product

from sympy import Matrix, diag, eye, kronecker_product, zeros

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


def order_algebras():
    # A square-zero matrix ideal, visible in all eight directions.
    units = [eye(2)[:, i]*eye(2)[j, :] for i, j in product(range(2), repeat=2)]
    gram = Matrix([[(u*v).trace()/2 for v in units] for u in units])
    full = kronecker_product(Matrix([[1, 1], [1, 0]]), gram)
    assert full.rank() == 8
    C = units[1]*units[2]-units[2]*units[1]
    assert C*C == eye(2)
    # One additional visible scalar with no order test.
    assert diag(gram, 1).rank() == 5 and diag(C, 0)**2 == diag(1, 1, 0)
    print("Двойные матрицы. Ранг 8, коммутатор обратим. Отдельный скаляр даёт 5 при ранге порядка 4.")

    # A finite monoid of signed basis names, scalar unit and zero.
    # The trace does not descend to the order quotient.
    phi = {}
    for face in ((1, 2, 3), (1, 4, 5)):
        for i, j, k in permutations(face):
            phi[i, j] = k if (i, j, k) in (face, face[1:]+face[:1], face[2:]+face[:2]) else -k

    def mul(a, b):
        if a*b == 0:
            return 0
        sign = 1 if a*b > 0 else -1
        i, j = abs(a), abs(b)
        if 12 in (i, j):
            return sign*min(i, j)
        if (i, j) in phi:
            k = phi[i, j]
            return sign*(k+(5 if k > 0 else -5))
        return sign*11 if abs(i-j) == 5 and max(i, j) <= 10 else 0

    def trace(a):
        return (1 if a > 0 else -1) if abs(a) in (11, 12) else 0

    names = range(1, 13)
    for i, j, k in product(names, repeat=3):
        assert mul(mul(i, j), k) == mul(i, mul(j, k))
    B = Matrix([[trace(mul(i, j)) for j in names] for i in names])
    assert B == B.T and B.rank() == 12
    comm = {abs(mul(i, j)) for i, j in product(names, repeat=2) if mul(i, j) != mul(j, i)}
    assert comm == set(range(6, 11))
    ideal = {abs(mul(mul(i, a), j)) for a in comm for i, j in product(names, repeat=2)}-{0}
    assert ideal == set(range(6, 12))
    observable = B[5:11, :]
    assert observable.rank() == 6
    assert observable[:, 5:11] == zeros(6) and B[10, 11] == 1
    print("Конечные необратимые имена. Порядок видит 6 направлений, произведение 12.")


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
    order_algebras()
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
