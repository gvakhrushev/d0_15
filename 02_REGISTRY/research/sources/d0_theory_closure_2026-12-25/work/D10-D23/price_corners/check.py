"""Д14. Целые полные комплекты и спаривание двух действующих утрат."""
from collections import defaultdict
from fractions import Fraction as R
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, permutations, product
from math import isqrt
from pathlib import Path
import sys

import sympy as sy

folder = Path("02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18")
for root in (*Path(__file__).resolve().parents, Path.cwd()):
    if (root/folder/"check_gr_execution.py").is_file():
        sys.path.insert(0, str(root/folder))
        break

import check_gr_execution as rec

assert sha256(Path(rec.__file__).read_bytes()).hexdigest() == (
    "8d2d3a09436af4b06cb4af9f8c5aa73b78480be1734027ca6a1378ab8fe5c671")
AX = range(4)
SIGNS = (-1, 1)
B = sy.Matrix([[1, 0, 0, 0], [0, 1, 1, 1], [0, 1, -1, 1], [0, 1, 1, -1]])
eta = sy.diag(1, -1, -1, -1)
A = sy.Rational(1, 8)
base = [sy.Matrix(m.astype(int).tolist()) for m in rec.scene.old.bases]
marks = rec.late_marker_table()
extra = {(1, 2): 1, (1, 3): 1, (2, 3): 2}


def geometry():
    g = B.T*eta*B
    gi = g.inv()
    assert B.det() == 4
    grad = sy.Matrix([A, 0, 0, 0])

    def gamma(k, i, j):
        return int(i == k)*grad[j]+int(j == k)*grad[i]-(gi*grad)[k]*g[i, j]

    Ric = sy.Matrix(4, 4, lambda i, j: sum(
        gamma(k, k, l)*gamma(l, i, j)-gamma(k, j, l)*gamma(l, i, k)
        for k, l in product(AX, repeat=2)))
    P = sy.zeros(4)
    for sign in SIGNS:
        w = sign*A*B[1, :].T
        assert grad.dot(gi*w) == 0
        P += 3*w*w.T
    F = Ric-P
    assert not P.is_zero_matrix and (gi*F).trace() == 0
    assert all(F[i, i] == 0 for i in AX)
    assert all(F[i, j] == -sy.Rational(extra.get((i, j), 0), 16)
               for i in AX for j in AX if i < j)
    D = -B.det()*B.inv().T*F*gi
    assert D[1, 2] == -sy.Rational(1, 8)
    assert -B.det()*(gi*F).trace()/2 == 0
    print("F_12 = F_13 = -1/16, F_23 = -1/8, trace = 0, D_12 = -1/8")
    return tuple(R(v) for v in D)


def coeff(a, j):
    u = sy.Matrix([A, a*A, 0, 0])
    v = B[:, j]
    mat = v*u.T-eta*u*v.T*eta
    out = [sy.trace(X.T*mat)/2 for X in base]
    assert sum((t*X for t, X in zip(out, base)), start=sy.zeros(4)) == mat
    return tuple(R(t) for t in out)


def field(n, flat=False):
    m = n**6
    ratio = R(16*n+1, 16*n-1) if not flat else R(1)
    K = [] if not flat else [0]*48
    if not flat:
        for a, j in product((1, -1), AX):
            for c in coeff(a, j):
                k = c*m/n
                assert k.denominator == 1
                K.append(int(k))

    @lru_cache(None)
    def read(x):
        f = ratio**(x[0]//2)
        ell = ratio**(sum(x[1:])//2)
        y = 0 if flat else round(R(m, 2)/f)
        e = [round(m*f*int(b)) for b in B]
        vals = [*e, *K, round(m*ell), round(m/ell), 0, -y, 0, 0, 0, y, 0, 0]
        assert len(vals) == 74 and max(map(abs, vals)) < 8*m-1
        return tuple(vals)

    return read


def budget(n):
    T = n**12*isqrt(n)
    L = 16*T
    slots = 16*192*3*L**3*(n//16)**4
    unit = 32*(2*T)**4//n**8
    assert R(slots, unit) == R(9, 8*isqrt(n))
    return (n**6, T), slots, unit


def schedule(n, switched):
    # Целое умножение после выдачи, обе мерки получают одинаковые числа.
    N = 4*n*n
    x = {}
    subtotal, margins = defaultdict(int), defaultdict(int)
    for ((r, s), (t, u), i), v in marks.items():
        if r == t or v is None:
            continue
        j, token = v
        assert i in (r, t) and j == r+t-i
        orientation = 1 if i == r else -1
        assert token == orientation*s*u
        delta = orientation*s*extra.get((r, t), 0) if switched and u == 1 else 0
        reps = N+delta
        assert reps > 0
        x[(r, s), (t, u), i] = j, reps*token
        subtotal[r, t, s, u] += reps
        margins[r, t, u, i] += reps
    assert len(x) == 96
    assert all(c == 2*N for c in (*subtotal.values(), *margins.values()))
    count = sum(abs(w) for _, w in x.values())
    collision = sum(w*w for _, w in x.values())
    assert count == 96*N and collision == 96*N*N + 24*int(switched)
    return x


def probe(n, flat, selected, src, z=0):
    read0 = field(n, flat)
    read = lambda v: read0((v[0]+2*z, *v[1:]))
    widths, cap, unit = budget(n)
    N = 4*n*n
    assert all(2*(read((0,)*4)[6]+side) > n**6 for side in (-1, 0, 1))
    old = rec.issued_differences(n, read, marks, widths=widths)
    new = rec.issued_differences(n, read, selected, widths=widths)
    assert len(old) == len(new) == 74
    before, after, errors = [], [], []
    scale = R(16*n+1, 16*n-1)**z if not flat else 1
    for k, side in product(range(74), SIGNS):
        j = int(side == 1)
        a, b = old[k][j], new[k][j]
        assert a % 16 == b % 16 == 0
        if abs(a) > cap:
            before.append((k, side))
        if abs(b) > N*cap:
            after.append((k, side))
        if k < 16:
            errors.append(abs(R(side*(N*a-b), N*unit)-src[k]*scale))
    expected = [(k, s) for k, s in product(range(16), SIGNS) if abs(src[k])*scale > R(cap,unit)]
    if flat:
        assert not before and after == expected
    else:
        assert before == expected and not after
    assert max(errors) < R(5, n*n)
    print("flat" if flat else "curved", "n", n, "x0", R(z, n),
          "rejected of 148", len(before), "->", len(after))


def calibration():
    n = 64
    widths, cap, unit = budget(n)
    m, T = widths
    origin = (0,)*4
    standard = schedule(n, False)
    blocks = 4*n*n

    def ID():
        v = [0]*74
        for j in (0, 5, 10, 15, 64, 65):
            v[j] = m
        return v

    def read_corner(x):
        z = ID()
        if x in updates:
            ix, val = updates[x]
            z[ix] = val
        assert 2*(z[6]+1) < m
        return z

    def corner_test(k, side, expected):
        edit = [0]*74
        edit[k] = side
        value = rec.issued_differences(n, read_corner, standard,
                                       {origin: edit}, widths=widths)
        assert R(abs(value), blocks*cap) == expected

    def pos(i, j, s, t):
        return tuple(2*s*(i == a)+2*t*(j == a) for a in AX)

    for (i, j), side in product(((0, 1), (0, 2), (0, 3), (1, 2), (1, 3)), SIGNS):
        updates = {pos(i, j, s, t): (64, m+s*10*m//512)
                   for s, t in product(SIGNS, repeat=2)}
        corner_test(66+i, side, R(10, 9))
    tests = 0
    for a, (i, j), s, t, eps, side in product((0, 1), permutations(AX, 2),
                                               SIGNS, SIGNS, SIGNS, SIGNS):
        k = min({1, 2, 3}-{i, j})
        mid = tuple(-2*s*int(i == d)+t*int(j == d) for d in AX)
        ix = 16+24*a+6*j+list(combinations(AX, 2)).index(tuple(sorted((j, k))))
        updates = {pos(i, j, s, t): (64+a, m+eps*36*m//512), mid: (ix, m)}
        corner_test(66+4*a+i, side, 1)
        tests += 1
    assert tests == 384
    print("CORNERS: 10 refusals at 10/9, 384 exact boundary passes")

    def dial(x):
        v = ID()
        v[4] = -m
        v[64] += 105*m*(x[0]+x[1])//(1024*2*n)
        assert 2*(v[6]+1) < m
        return v

    current = rec.issued_differences(n, dial, standard, widths=widths)
    assert [(k, R(abs(a), blocks*cap)) for k, row in enumerate(current)
            for a in row if abs(a) > blocks*cap] == [(66, R(35, 32))]*2

    # DIAL §6. У BOTH на втором старом опыте коэффициент не исчезает.
    light = rec.material_wave(n, [R(1, 5), -R(1, 7)], (0, 0, 0), False)
    for site in product((-2, 0, 2), repeat=4):
        z = light(site)
        assert 2*(z[6]+1) < m
        for change in (-1, 0, 1):
            b = z[0]-z[1]+z[4]-z[5]+change
            assert 4*(z[66]-1) > 2*m
            for offset in (-1, 0, 1):
                value = m*R(2*b, 1+b*b)*R(2, 3)/max(R(z[0]+offset, m), R(1, 2))
                assert -R(3, 2) < value < -R(1, 2)
    data = rec.issued_differences(n, light, marks, widths=widths, separate=True)
    picked = {key: (val[0], val[1]*({(0, 2): 1, (1, 2): -1}.get(
                  tuple(sorted((key[0][0], key[1][0]))), 0)))
              for key, val in marks.items() if val is not None}
    change = rec.issued_differences(n, light, picked, widths=widths, separate=True)
    biggest = 0
    for a, b in zip(data, change):
        for (v, w), (d, f) in zip(a, b):
            assert abs(v+w) <= cap
            value = abs((v+w)*m*m-(d-f))
            assert value <= cap*m*m
            biggest = max(biggest, value)
    print("DIAL: 2 refusals at 35/32, old light 148 passes, BOTH z=-1, max ratio x10^6 ceiling",
          (10**6*biggest+cap*m*m-1)//(cap*m*m))


if __name__ == "__main__":
    D = geometry()
    calibration()
    for level in (256, 1024):
        assert all(2*z < level**6 for z in (-1, 0, 1))
        nominal = schedule(level, False)
        altered = schedule(level, True)
        assert nominal != altered
        probe(level, False, altered, D)
        probe(level, True, altered, D)
    probe(level, False, altered, D, level//32)
