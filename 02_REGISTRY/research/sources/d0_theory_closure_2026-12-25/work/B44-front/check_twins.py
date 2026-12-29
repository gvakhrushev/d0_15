"""B2. Keep a whole meter and all 148 pass bits. Change its partner."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import isqrt

import sympy as sp

from check_anti import GEN, I, MARKERS, NINE, R, ROT, SIGNS, W, keys, old, sums, verdict


eta = sp.diag(1, -1, -1, -1)
d = sp.Matrix([1, -1, 1, 1])
E = sp.diag(1, *[-sp.sqrt(3)]*3)[:, [0, 1, 3, 2]]
gamma = E.T*eta*E
m0 = E.inv().T*d
directions = [sp.Matrix((0, *v)) for v in
              ((-1, 1, 1), (1, 1, 1), (-1, -1, 1), (1, -1, 1))]
a = Q(1, 8)


def physical_constants():
    assert gamma == sp.diag(1, -3, -3, -3)
    assert E.det() == 3*sp.sqrt(3) and (d.T*gamma.inv()*d)[0] == 0
    assert all(r**4 == r and (I+r).det() == 4 for r in ROT)
    r = ROT[1]
    assert (I+r-2*r**2)*E[:, 1] == sp.sqrt(3)*sp.Matrix([0, -1, 2, -1])
    for i in R:
        J = I[:, 0].row_join(directions[i])
        assert J.T*gamma*J == sp.diag(1, -9)
        assert ROT[i]*E*J == E*J
        assert (ROT[i]-I).rank() == 2
    coeffs = []
    for i in R:
        c = E[:, i]*m0.T-eta*m0*E[:, i].T*eta
        row = [sp.trace(gen.T*c)/2 for gen in GEN]
        assert sum((gen*z for gen, z in zip(GEN, row)), sp.zeros(4)) == c
        assert E.inv()*c*E == I[:, i]*d.T-gamma.inv()*d*gamma[i, :]
        coeffs.extend(row)
    return coeffs


C = physical_constants()
bad = keys(ROT)


@lru_cache(None)
def factor(v):
    return int(sp.sign(v)), Q(v**2)


def scaled(v, q):
    """Exact rounding by comparing squares, ties away from zero."""
    s, w = factor(v)
    w *= q*q
    lo = isqrt(w.numerator // w.denominator)
    return (s if q >= 0 else -s)*(lo + int(4*w >= (2*lo+1)**2))


def sample(n, p, c, flavor, swap=False):
    # A shares the entire regular sector with B. C shares g and both Phi with B.
    assert flavor in "ABC" and p*(p+1) == 3*c*c
    m = n**6

    @lru_cache(None)
    def at(u):
        f = 1+a*Q(u, 2*n)
        assert f > 0
        sectors = []
        for side, s in enumerate((c, c if flavor == "A" else -p)):
            ell = scaled(1, m*f**s)
            if side == 1 and flavor == "B":
                k, y = [v*m for v in bad], [0]*4
            else:
                k = [scaled(v, (p+s)*a*m/(n*f)) for v in C]
                y = [scaled(v, 4*s*a*m/f**(p+1)) for v in eta*m0]
            sectors.append((k, [ell], y))
        if swap:
            sectors.reverse()
        data = [scaled(v, m*f**p) for v in E]
        for l, r in zip(*sectors):
            data.extend(l+r)
        assert len(data) == 74 and max(map(abs, data)) < 8*m-1
        return tuple(data)

    return lambda x: at(x[0]-x[1]+x[2]+x[3])


def experiment(n, read):
    m, t = n**6, n**12 * isqrt(n)
    den = 32*(2*t)**4 // n**8
    cap = 16*192*3*(16*t)**3*(n//16)**4
    assert Q(cap, den) == Q(9, 8*isqrt(n))
    delivered = {}
    rows = old.issued_differences(n, read, MARKERS, widths=(m, t), separate=True, delivery=delivered)
    assert len(rows) == 74 and all(len(pair) == 2 for pair in rows)
    assert all(isinstance(v, int) and v % 16 == 0 for pair in rows for block in pair for v in block)
    fail = [(j, b) for j, pair in enumerate(rows)
            for b, block in zip(SIGNS, pair) if abs(sum(block)) > cap]
    return rows, delivered, fail, den


def first(rows, meter):
    return [int(v[meter]) for pair in rows for v in pair]


def paths(n, read, sector):
    m = n**6

    def theta(z):
        row = read((z, 0, 0, 0))
        return sp.Matrix(4, 4, row[:16])*row[64+sector]/m**2

    @lru_cache(None)
    def edge(z, i, sign):
        step = sign*int(d[i])
        row = read((z+step, 0, 0, 0))
        k = 16+24*sector+6*i
        mat = sum((gen*v for gen, v in zip(GEN, row[k:k+6])), sp.zeros(4))
        r = (2*m*I-sign*mat).inv()*(2*m*I+sign*mat)
        return theta(z).inv()*r*theta(z+2*step)

    return edge


def transfer(n, read, sector, is_blind):
    e = paths(n, read, sector)
    e4 = paths(4*n, read.fine, sector)
    for i in R:
        p = I
        for j in range(4):
            p = p*e4(2*j*int(d[i]), i, 1)
        assert max(map(abs, p-e(0, i, 1))) <= Q(32, n**3)
    straight = [e(0, i, 1)+e(0, i, -1)-2*I for i in R]
    refused = [(i, j) for i, j in product(R, repeat=2) if verdict(n, straight[i][:, j])]
    if is_blind:
        assert (1, 1) in refused
        for i in R:
            for u in (I[:, 0], directions[i]):
                assert max(map(abs, straight[i]*u)) <= Q(16, n**6)
                assert not verdict(n, straight[i]*u)
            assert any((i, j) in refused for j in (2, 3))
        assert max(map(abs, straight[1][:, 1]-sp.Matrix([0, -2, 1, 1]))) <= Q(16, n**6)
    else:
        assert not refused
    return e


def verify_case(n, p, c, swap):
    readers = {}
    for label in "ABC":
        readers[label] = sample(n, p, c, label, swap)
        readers[label].fine = sample(4*n, p, c, label, swap)
    results = {key: experiment(n, read) for key, read in readers.items()}
    (rows_a, da, fa, _), (rows_b, db, fb, _), (rows_c, dc, fc, den) = results.values()
    left, right = int(swap), int(not swap)
    assert not fa and not fb
    assert first(rows_a, left) == first(rows_b, left) == first(rows_c, left)
    for w in da:
        if w[0] == left:
            assert (da[w] == db[w]).all() and (da[w] == dc[w]).all()
    assert first(rows_b, right) != first(rows_c, right)
    assert all(abs(v) <= den*Q(3, n) for v in first(rows_b, left))
    assert all(abs(v) <= den*Q(32, n**4) for v in first(rows_b, right))
    # At 256 the lower-amplitude control sees only the first row and column.
    ex = range(16) if p == 3 or n >= 1024 else (0, 1, 2, 3, 4, 8, 12)
    assert fc == list(product(ex, SIGNS))
    # Compare the surviving e00 response to det(E)*(T00-G00).
    T, G = 3*(p*p+c*c), 2*p*(p+1)
    limit_sq = 27*(T-G)**2*a**4
    for b, block in zip(SIGNS, rows_c[0]):
        measured = Q(b*sum(block), den)
        assert measured > 0 and abs(measured**2-limit_sq) <= Q(2, n*n)
    good = sums(n, readers["B"], db, left)
    blind = sums(n, readers["B"], db, right)
    ctrl = sums(n, readers["C"], dc, right)
    assert len(good) == len(blind) == len(ctrl) == 48
    assert max(abs(y) for x in good.values() for y in x) < Q(5, n*n)
    assert max(abs(y) for x in ctrl.values() for y in x) <= Q(16, n**6)
    assert all(blind[w][:, 0] == ctrl[w][:, 0] for w in blind)
    assert blind[W][:, 1] == -4*I[:, 1]
    assert verdict(n, blind[W][:, 1], verify=True) == [0]
    for data, expected in ((good, 0), (blind, 22), (ctrl, 0)):
        assert sum(bool(verdict(n, data[w][:, j])) for w in NINE for j in R) == expected
    transfer(n, readers["B"], left, False)
    b = transfer(n, readers["B"], right, True)
    t = transfer(n, readers["C"], right, False)
    assert all(b(0, i, sign)[:, 0] == t(0, i, sign)[:, 0] for i, sign in product(R, SIGNS))
    print(f"n={n}, p={p}, c={c}, common={15*left}, G={G}, T_B={T}, G/T_B={Q(G,T)}")
    print(f"A,B 148/148 pass, first counts identical. C fails both signs of {len(ex)} frame rows")
    print("B: 36+36 probes, failures 0+22. S(01)r1=-4r1. Linear storage passed")
    print("B: two fixed vectors pass on each straight line, a transverse vector rejects on each")


if __name__ == "__main__":
    for n in (256, 1024):
        for p, c in ((3, 2), (-1, 0)):
            verify_case(n, p, c, n == 1024)
