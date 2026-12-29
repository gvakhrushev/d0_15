"""Д18. Совпадение угловых версий на двух ветвях после точных порогов."""
from functools import lru_cache
from itertools import combinations, permutations, product
from math import isqrt

import sympy as sp

from check_parity import issuer

Q = sp.Rational
I = sp.eye(4)
eta = sp.diag(1, -1, -1, -1)
axes = range(4)
unit = tuple(I[:, i] for i in axes)
planes = tuple(combinations(axes, 2))
D = 5**6
C = Q(D, 2**14)


def wedge(i, j):
    return unit[i]*unit[j].T-unit[j]*unit[i].T


J = wedge(2, 3)
H = unit[0]*unit[2].T
P = unit[2]*unit[2].T


@lru_cache(None)
def sector(k, eps):
    b, u, v = (1, 2, 1) if k == 1 else (2, 1, 2)
    E = sp.diag(b, b, u, u)+eps*v*J
    K = eps*k*J
    A = I-K/2
    U = A.inv()
    R = 2*U-I
    assert E.det() == 5*b*b and R*(sp.diag(b, b, u, u)-eps*v*J) == E
    assert sp.sqrt(E.det())*U.T*E.inv().T == sp.sqrt(5)*sp.diag(1, 1, Q(2, 5), Q(2, 5))
    assert (eta*U-U.T*eta)/2 == -eps*Q(2, 5)*J
    return E, K, U, R


def data(rec, j):
    n, m, width = 4**j, 2**(12*j), 2**(25*j)
    assert width == n**12*isqrt(n)
    lam = (-m+D//2) % D-D//2
    t = (m+lam)/(C*m)
    delta = Q(1, m)
    gen = tuple(sp.Matrix(g.astype(int).tolist()) for g in rec.scene.old.bases)
    assert gen[5] == J or gen[5] == -J
    factor = int(gen[5][2, 3])
    assert t*m == int(t*m) and lam != 0
    return n, m, width, lam, t, delta, gen, factor


def check(rec, j, k):
    n, m, width, lam, t, delta, gen, factor = data(rec, j)

    def read(x):
        odd = [i for i, v in enumerate(x) if v % 2]
        assert len(odd) <= 1
        lower = sum(v//2 for v in x)
        eps = (-1)**(lower % 2)
        E, K, U, R = sector(k, eps)
        vals = [0]*74
        vals[:16] = [int(value*m*t) for value in E]
        for a in (0, 1):
            vals[64+a] = m
            for i in axes:
                vals[16+24*a+6*i+5] = int(m*K[2, 3]*factor)
        return tuple(vals)

    def issued(E, L):
        V = width*L*eta*E.inv().T
        assert max(abs(v) for v in V) < 8*width
        Z = V.applyfunc(lambda x: sp.floor(x+sp.S.Half))
        A = E.adjugate()*Z
        return tuple(A[i, l]-A[l, i] for i, l in planes), Z

    @lru_cache(None)
    def changed(eps, pos, comp, side):
        E, _, _, _ = sector(k, eps)
        _, K, U, R = sector(k, (-1)**pos*eps)
        base = I if pos == 0 else sector(k, eps)[3]
        G = side*gen[comp]
        Qnew = base*(2*(I-(K+delta*G)/2).inv()-I)*R.inv()*base.inv()
        actual, rounded = issued(t*E, Qnew)
        V0 = eta*E.inv().T
        V1 = base*U*G*eta*U.T*base.T*E.inv().T
        V2 = base*U*G*U*G*eta*U.T*base.T*E.inv().T/2
        expected = C*width*(V0+delta*(V1-lam*V0)+delta**2*(V2-lam*V1+lam**2*V0))
        assert all(v.q == 1 for v in expected) and expected == rounded
        return actual

    table = {}
    marks = rec.late_marker_table()
    residues = []
    for eps in (-1, 1):
        E = sector(k, eps)[0]
        assert issued(t*E, I)[0] == (0,)*6
        for (i, l), (s, r) in product(permutations(axes, 2), product((-1, 1), repeat=2)):
            index = planes.index((min(i, l), max(i, l)))
            assert marks[(i, s), (l, r), i] == (l, s*r)
            sign = 1 if i < l else -1
            for pos, direction in enumerate((s, r, -s, -r)):
                for comp, side in product(range(6), (-1, 1)):
                    v = changed(eps, pos % 2, comp, direction*side)[index]
                    table[eps, i, l, s, r, pos, comp, side] = s*r*sign*v
        if j >= 45:
            b = 1 if k == 1 else 2
            for side in (-1, 1):
                v, _ = issued(t*E+side*delta*H, I)
                assert v[planes.index((0, 2))] == width*3*side*C*t**2*lam**2*delta**3*b
            samples = [issued(t*E+s*delta*P, I)[0][-1] for s in (-1, 1)]
            even = sum(samples)/2
            assert even == -Q(6, 25)*eps*b**2*lam*C**2*t**2*delta**3*width
            residues.append(even)
    assert any(table.values()) and len(table) == 2*48*4*6*2
    rows = rec.issued_differences(n, read, marks, widths=(m, width))
    assert len(rows) == 74 and all(len(row) == 2 for row in rows)
    bound = 16*192*3*(16*width)**3*(n//16)**4
    assert max(abs(v) for row in rows for v in row) < bound
    return table, rows, residues


def main():
    rec = issuer()
    for j in (18, 48):
        table, rows, residues = check(rec, j, 1)
        other, totals, more = check(rec, j, 4)
        assert table == other and rows == totals
        assert not any(v for row in rows for v in row)
        print(f"j={j}. All {len(table)} angular word changes agree per marker. All 148 full increments agree.")
        print("Nonzero angular entries:", sum(v != 0 for v in table.values()),
              "Nonzero full increments:", sum(v != 0 for row in rows for v in row))
        if j >= 45:
            assert any(residues) and more == [4*r for r in residues]
            print("Control: exact individual E02 and E22 probes differ at cubic order.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("These checks require assertions. Run without -O or -OO.")
    main()
