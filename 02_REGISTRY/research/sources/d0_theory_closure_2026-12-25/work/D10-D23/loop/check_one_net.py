"""Д18. Целые версии (Ск35), встречные суммы и один столбец в двух порядках."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import isqrt
from pathlib import Path
import sys

import sympy as sp

SOURCE = Path(__file__).resolve().parents[4] / "d0_gr_2026-11-18/followups/2026-12-18"
sys.path.insert(0, str(SOURCE))
import check_gr_execution as old  # noqa: E402

I, ETA = sp.eye(4), sp.diag(1, -1, -1, -1)
AXES = range(4)
GENERATORS = [sp.Matrix(b.astype(int).tolist()) for b in old.scene.old.bases]
MARKS = old.late_marker_table()
ORIGIN = (0,) * 4


def record(n, phase, index):
    """Старые номера в полушагах. На середине ребра 0 берём чётность левого конца."""
    m = n**6
    d = m // (8*n)

    @lru_cache(None)
    def read(x):
        s = phase * (-1 if (x[0] // 2) % 2 else 1)
        t = s*d*(2*index+x[1]) // 2
        e = (m, m//2, 0, 0, m, -m//2, 0, 0, 0, 0, -m, t, 0, 0, t, m)
        angles = ((0, 0, 0, 0, 0, -2*t) + (0,)*6
                  + (0, 0, s*d, 0, -s*d, 0) + (0, s*d, 0, -s*d, 0, 0))
        return e + 2*angles + (m, m) + (0,)*8

    return read


def check_prices(n, T, read):
    rows = old.issued_differences(n, read, MARKS, widths=(n**6, T))
    assert len(rows) == 74 and all(len(row) == 2 for row in rows)
    assert all(row == [0, 0] for row in rows[:16]+rows[64:])
    assert rows[16:40] == rows[40:64] and any(any(row) for row in rows[16:40])
    # issued_differences возвращает изменение полного числа в единицах q_* D_2.
    gain = 32*(2*T)**4 // n**8
    last = 16*2*288*(16*T)**3*(n//16)**4  # 16 G, G = 2 g_* за обе полярности
    assert Q(last, gain) == Q(9, 8*isqrt(n))
    assert all(v % 32 == 0 for row in rows for v in row)
    charge = Q(sum(abs(v) for row in rows for v in row), last)
    assert (n//16)**4 * charge < Q(1, 64)
    return charge


def check_loops(n, T, read):
    """Независимое точное чтение старых знаков при y=0 в обоих порядках."""
    m = n**6

    def move(x, i, s):
        return tuple(u+s*(j == i) for j, u in enumerate(x))

    def frame(x):
        return sp.Matrix(4, 4, read(x)[:16])/m

    @lru_cache(None)
    def edge(x, i, s=1):
        start = 16+6*i
        vals = read(move(x, i, s))[start:start+6]
        k = sum((v*g for v, g in zip(vals, GENERATORS)), sp.zeros(4))
        return (2*m*I-s*k).inv() * (2*m*I+s*k)

    def rounded(v):
        assert max(map(abs, v)) < 8
        return (T*v).applyfunc(lambda u: sp.floor(u+sp.Rational(1, 2)))

    e = frame(ORIGIN)
    D = e.inv()
    assert e.det() > 0
    s0 = 0
    for i in AXES:
        C = sum((D*edge(ORIGIN, i, s)*frame(move(ORIGIN, i, 2*s))
                 for s in (-1, 1)), sp.zeros(4))-2*I
        assert C == (I[:, 0]*I[:, 1].T if i > 1 else sp.zeros(4))/(8*n)**2
        assert (n//16)*max(map(abs, C))*T <= (T//n)//1024

    for i, j in combinations(AXES, 2):
        a = edge(ORIGIN, i)*edge(move(ORIGIN, i, 2), j)
        b = edge(ORIGIN, j)*edge(move(ORIGIN, j, 2), i)
        P = a*b.inv()
        R = P.inv()
        assert P.T*ETA*P == ETA
        if i == 0:
            assert n*max(map(abs, D*P*e-I)) > sp.Rational(1, 8)
        else:
            assert P == I
        # Противоположная подпись меняет выданное имя после округления.
        assert MARKS[(i, 1), (j, 1), i] == (j, 1)
        assert MARKS[(j, 1), (i, 1), i] == (j, -1)
        z = ETA*D.T[:, j]
        assert P*z == R*z
        d = rounded(P*z)-rounded(R*z)
        assert d == sp.zeros(4, 1)
        p = max(AXES, key=lambda l: abs(D[j, l]))
        count = 0
        for k in set(AXES)-{i, j}:
            F = (e+I[:, p]*I[:, k].T/m).inv()
            z1 = ETA*F.T[:, j]
            dk = rounded(P*z1)-rounded(R*z1)
            v = (P-R)*ETA*D.T[:, k]
            assert (m+D[k, p])*(P-R)*z1 == -D[j, p]*v
            assert max(map(abs, m*dk/T + D[j, p]*v)) <= Q(2*m, T) + Q(8, n*m)
            count += sum(map(abs, dk-d))
        assert n*m*count <= 16*T
        if i == 0:
            assert 8*n*m*count > T
            s0 += int(m*count)
    assert 0 < s0 < T
    return s0


def check_difference():
    """(5) на настоящем квадрате с ненулевыми центральным ответом и сдвигом."""
    n = 64
    m, T = n**6, n**12*isqrt(n)
    e = I + sp.ones(4)/8
    D, y = e.inv(), sp.Matrix([1, -3, 2, 1])/8
    H = sum(((l+1)*A for l, A in enumerate(GENERATORS)), sp.zeros(4))/128
    R = (2*I-H).inv()*(2*I+H)
    # Только первое ребро 0 имеет поворот R. Все четыре репера совпадают.
    s = (I-R)*e[:, 0]/(2*n)
    V = R*ETA + s*y.T
    U = R.inv()*(ETA-s*y.T)
    j, p = 1, 1
    a = (V-U)*D.T
    assert s != sp.zeros(4, 1) and a[:, j] != sp.zeros(4, 1)
    assert ((R-R.inv())*ETA).is_anti_symmetric()

    def count(f):
        c = f.inv().T[:, j]
        return sum((sign*(T*A*c).applyfunc(lambda u: sp.floor(u+sp.Rational(1, 2)))
                    for A, sign in ((V, 1), (U, -1))), sp.zeros(4, 1))

    b = count(e)
    for k in (2, 3):
        f = e + I[:, p]*I[:, k].T/m
        diff = (V-U)*f.inv().T[:, j] - a[:, j]
        assert (m+D[k, p])*diff == -D[j, p]*a[:, k] != sp.zeros(4, 1)
        assert max(map(abs, count(f)-b-T*diff)) <= 2


def main():
    assert Q(96*48*8*8, 32*9*16**4) == Q(1, 64)
    check_difference()
    for n, indices in ((64, range(4)), (256, [7])):
        T = n**12 * isqrt(n)
        charges = []
        sizes = {}
        for s, k in product((-1, 1), indices):
            read = record(n, s, k)
            charges.append(check_prices(n, T, read))
            sizes[s, k] = check_loops(n, T, read)
        for k in indices:
            # На оси 0 чередуются обе фазы. Начальные B порогов добавляются один раз.
            size = (n//32)*(sizes[-1, k]+sizes[1, k])
            joined = size+max(0, T//n-sizes[1, k])
            assert 3*T < 128*size <= 128*joined <= 128*(size+T//n)
        print(f"n={n}, sites={len(charges)}, sides=148, "
              f"max*volume={max(charges)*(n//16)**4}, C=0,0,d^2W,d^2W")
    print("central column difference = 0, n*M*count/T > 1/8 in every 0j plane")


if __name__ == "__main__":
    main()
