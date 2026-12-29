"""C8. Exact two-level test of the jump coefficient."""
from collections import defaultdict
from itertools import product

import sympy as sp
from sympy.polys.matrices import DomainMatrix

from check import EYE, G, I, symbol


def polarizations():
    # Restore the frame columns of the symmetric form.
    t = sp.Matrix([sp.Rational(1, 5), sp.Rational(1, 7), 0, 0])
    R = symbol(G, t)
    H = (sp.zeros(16).col_join(R[:16, :].T)).row_join(R)
    assert H == H.T
    s = t.applyfunc(lambda v: 2*v/(1+v*v))
    r = EYE[:, 0]*s[1]-EYE[:, 1]*s[0]
    rows = []
    for w in (r, EYE[:, 2]*s[0], EYE[:, 3]*s[0], s):
        rows.append([(w.T*G)[a]*r[b]+(r.T*G)[a]*w[b]
                     for a, b in product(I, I)]+[0]*29)
    ranks = [H.col_join(sp.Matrix(rows)[:n, :]).to_DM().rank() for n in (0, 3, 4)]
    assert ranks == [36, 36, 37]
    print("C2 rank, three transverse tests, wrong test:", ranks)


def S(n):
    return (n > 0)-(n < 0)


def twice_ds(n):
    return S(n+1)-S(n-1)


def plane_system(radius):
    # P kills all axis and diagonal profiles. Its extreme coefficients
    # give the annihilator T^2 (T-1)^2 in (626), up to a constant factor.
    x, y = sp.symbols("x y")
    coeff = sp.Poly((x-1)*(y-1)*(x-y)*(x*y-1), x, y).terms()
    rows = []
    transfer = []
    for a, b in product(range(-radius, radius+1), repeat=2):
        masks = [defaultdict(int) for _ in range(4)]
        for (u, v), c in coeff:
            c = int(c)
            i, j = a+u, b+v
            # Variables f_i,f_j,q_i,q_j. Level 1 = fine.
            for lev, line in enumerate(masks[:2]):
                line[lev, 0, i] += c*twice_ds(j)
                line[lev, 3, j] += c*twice_ds(i)
                for k in (-1, 1):
                    line[lev, 1, i+k] -= k*c*S(j)
                    line[lev, 2, j+k] -= k*c*S(i)
            for lev in range(2):
                masks[2][lev, 0, i*2**lev] += c*abs(j)*(-1)**lev
                masks[3][lev, 3, j*2**lev] += c*abs(i)*(-1)**lev
        rows.extend(masks[:2])
        transfer.extend(masks[2:])
    return rows, transfer


def jump(field):
    # Twice the difference of the two extracted coefficients.
    return {(lev, field, k): v*(-1)**lev for lev in range(2)
            for k, v in [(-2, 1), (-1, -2), (1, 2), (2, -1)]}


def rank(rows):
    cols = {}
    mat = {}
    for n, row in enumerate(rows):
        mat[n] = {cols.setdefault(k, len(cols)): sp.ZZ(v)
                  for k, v in row.items() if v}
    return DomainMatrix.from_dod(mat, (len(rows), len(cols)), sp.ZZ).rank()


def evaluate(row, profile):
    return sum(c*profile(*u) for u, c in row.items())


def exact_test():
    rows, transfer = plane_system(4)
    target = [jump(0), jump(3)]
    ranks = [rank(v) for v in (rows, rows+target, rows+transfer, rows+transfer+target)]
    assert ranks[1]-ranks[0] == 2 and ranks[2] == ranks[3], ranks
    print("two in-plane components, ranks without and with storage:", ranks)
    full = rows+transfer

    def good(level, field, n):
        return [3, -7, 3, -7][field]*S(n)

    def extra(level, field, n):
        return [1, 0, 0, -1][field]*twice_ds(n)

    def moved(level, field, n):
        return good(level, field, n)*level

    assert not any(evaluate(r, good) for r in full+target)
    assert not any(evaluate(r, extra) for r in rows)
    assert any(evaluate(r, extra) for r in transfer)
    assert not any(evaluate(r, moved) for r in rows)
    assert [evaluate(r, moved) for r in target] == [-6, 14]
    assert any(evaluate(r, moved) for r in transfer)
    print("sign retained, additional one-level mode and amplitude change rejected")


if __name__ == "__main__":
    polarizations()
    exact_test()
