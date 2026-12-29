"""One old-path verdict against STATIC, BRANCH, BLIND and CONE.

Run from the repository root with python3 -B. No other draft PR is imported.
"""
import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import isqrt
from pathlib import Path

import sympy as sp

ROOT = next(p for p in (Path.cwd(), *Path(__file__).resolve().parents) if (p / "02_REGISTRY").is_dir())
SRC = ROOT / "02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18"
sys.path.insert(0, str(SRC))
import check_gr_execution as old  # noqa: E402

I = sp.eye(4)
R = range(4)
Z = (0,) * 4
SIGNS = (-1, 1)
MARKERS = old.late_marker_table()
GEN = [sp.Matrix(g.astype(int).tolist()) for g in old.scene.old.bases]
PERM = I[:, [0, 2, 3, 1]]
ROT = [sp.Matrix.hstack(I[:, 0], -I[:, 2], I[:, 3], -I[:, 1]),
       sp.Matrix.hstack(I[:, 0], I[:, 3], I[:, 1], I[:, 2]),
       sp.Matrix.hstack(I[:, 0], -I[:, 2], -I[:, 3], I[:, 1]),
       sp.Matrix.hstack(I[:, 0], I[:, 2], -I[:, 3], -I[:, 1])]
# (axis i, sign s, axis j, sign t). Both words start at the same site.
W = (0, 1, 1, 1)
NINE = [(i, -1, 3, t) for i in range(3) for t in SIGNS] + [
    W, (1, 1, 2, 1), (2, 1, 0, 1)]
WORDS = [(i, s, j, t) for i, j in permutations(R, 2) for s, t in product(SIGNS, repeat=2)]


def reverse(w):
    i, s, j, t = w
    return j, -t, i, -s


def move(x, i, k):
    return tuple(v + k * (j == i) for j, v in enumerate(x))


def root(v, m):
    assert v >= 0
    return isqrt(int(v * m**2))


def keys(rotations):
    vals = []
    for r in rotations:
        k = 2 * (r - r.T)
        assert (2 * I - k) * r == 2 * I + k
        assert r.T * r == I and r.det() == 1
        block = [int(sp.trace(k.T * gen) / 2) for gen in GEN]
        assert sum((v * gen for v, gen in zip(block, GEN)), sp.zeros(4)) == k
        vals.extend(block)
    return vals


def setup(n, name, phase=0, power=1, backward=False):
    """Old input letters. Coordinates of old.issued_differences are in half-steps."""
    m = n**6
    angular = {}
    for p in range(3):
        if name in ("STATIC", "BRANCH"):
            q = sp.diag(1, *(1 if j == p else -1 for j in range(3)))
            rot = [PERM**p * a * (PERM**((p + 1) % 3)).T for a in (q, I, I, I)]
        elif name == "BLIND":
            rot = [a.T if backward else a for a in ROT]
        else:
            rot = [I] * 4
        angular[p] = [v * m for v in keys(rot)]

    @lru_cache(None)
    def read(x):
        k = [z // 2 for z in x]
        p = (sum(k) + phase) % 3
        y = [0] * 4
        if name in ("STATIC", "BRANCH"):
            z = 1 + Q(k[1] if name == "BRANCH" else sum(k[1:]), n)
            a, b, ell = (root(z**i, m) for i in (-3, 3, -1))
            first = root(z, m) if name == "BRANCH" else b
            e = PERM**p * sp.diag(a, first, b, b)
        elif name == "CONE":
            # Only the stencil at (x,y)=(h,0). On [0,1/4] b=-5/2-4y.
            i, j, ell = 1 + k[1], k[2], m
            assert 0 <= i <= 3 and max(j + i, j) <= n // 4
            a = (0, 7 * m // 2, 7 * m // 8, 7 * m // 8)[i]

            def value(t):
                return -5 * m // 2 - 4 * max(0, t) * (m // n)

            c, d = value(j + i), -value(j - i)
            e = m * I
            e[1:3, 1:3] = sp.Matrix([[a, -value(j)], [c - d, c + d]])
        else:
            assert name in ("BLIND", "LIFT", "DROP_Y")
            z = 1 + Q(k[0] - k[1] + k[2] + k[3], n)
            F = z**power
            f, b, ell = (root(v, m) for v in (F, 3 * F, 1 / F))
            e = sp.diag(f, -b, -b, -b)[:, [0, 1, 3, 2]]
            if name == "LIFT":
                assert power > 0
                v = 4 * power**2 / (z**2 * F)
                d, s = root(v, m), root(v / 3, m)
                y = [-d, s, -s, -s]
        data = tuple(map(int, list(e) + angular[p] * 2 + [ell] * 2 + y * 2))
        assert len(data) == 74 and max(map(abs, data)) < 8 * m
        return data

    return read


def issue(n, read):
    m, t = n**6, n**12 * isqrt(n)
    gain = 32 * (2 * t)**4 // n**8
    cap = 16 * 192 * 3 * (16 * t)**3 * (n // 16)**4
    assert Q(cap, gain) == Q(9, 8 * isqrt(n))
    delivered = {}
    rows = old.issued_differences(n, read, MARKERS, widths=(m, t), delivery=delivered)
    assert len(rows) == 74 and all(len(row) == 2 for row in rows)
    return [[Q(int(z), gain) for z in row] for row in rows], delivered


def sums(n, read, delivered, a):
    """Reconstruct all 48 words from integers. Check against actual 5x5 deliveries."""
    m = n**6

    def frame(x):
        return sp.Matrix(4, 4, read(x)[:16]) / m

    def theta(x):
        return frame(x) * sp.Rational(read(x)[64 + a], m)

    @lru_cache(None)
    def rotation(vals, s):
        k = sum((v * gen for v, gen in zip(vals, GEN)), sp.zeros(4))
        return (2 * m * I - s * k).inv() * (2 * m * I + s * k)

    def transfer(w):
        i, s, j, t = w
        x, r = Z, I
        for axis, sign in ((i, s), (j, t)):
            start = 16 + 24 * a + 6 * axis
            r = r * rotation(read(move(x, axis, sign))[start:start + 6], sign)
            x = move(x, axis, 2 * sign)
        out = theta(Z).inv() * r * theta(x)
        if {i, j} == {0, 1}:
            g = sp.Matrix(delivered[(a, *w)].tolist())
            assert out == frame(Z).inv() * g[:4, :4] * frame(x) / g[4, 4]
        return out

    paths = {w: transfer(w) for w in WORDS}
    return {w: paths[w] + paths[reverse(w)] - 2 * I for w in WORDS}


def rounded(x):
    return int(sp.floor(x + sp.Rational(1, 2)))


def verdict(n, c, verify=False, *, k=6, planes=False):
    """Four sites by default. The plane control changes both endpoints of each sampled side."""
    m, t = n**6, n**12 * isqrt(n)
    q = [rounded(v * m / 2**k) for v in c]
    ends = 2 if planes else 1
    assert 8 * max(map(abs, q)) <= m
    cap = 16 * 192 * 3 * (16 * t)**3 * (n // 16)**4
    rows = []
    for j in R:
        row = []
        for b in SIGNS:
            z = sp.Rational(ends * b * t * q[j ^ 1], 2 * n * m**2)
            count = 4 * (1 if j % 2 else -1) * (rounded(z) - rounded(-z))
            signed = Q(b * n**2 * m * count, 32 * t)
            slope = ends * (1 if j % 2 else -1) * c[j ^ 1] * n / (8 * 2**k)
            assert abs(signed - slope) <= Q(ends * n, 16 * m) + Q(n**2 * m, 8 * t)
            if k == 5:
                assert signed == slope  # exact grid and half-integer cases below
            row.append(16 * t**3 * count)
        rows.append(row)

    if verify:
        def star(x):
            v = [0] * 74
            for k in (0, 5, 10, 15, 64, 65):
                v[k] = m
            for i in (0, 2):
                for s in SIGNS:
                    if x[i] == 2 * s and (planes or x == move(Z, i, 2 * s)):
                        for j in R:
                            v[4 * j + i + 1] += s * q[j]
            return tuple(v)

        actual = old.issued_differences(n, star, MARKERS, widths=(m, t))
        assert actual[66:70] == rows == actual[70:74]
    assert all((abs(x) > cap) == (abs(y) > cap) for x, y in rows)
    return [i for i, pair in enumerate(rows) if abs(pair[0]) > cap]


def boundary():
    n = 64
    # Each old signed reading is exact. Test J and the off-by-two decision.
    for i in R:
        c = I[:, i] / 2
        assert verdict(n, c, True, k=5) == []
        assert verdict(n, c, True, k=5, planes=True) == [i ^ 1]
    center = sp.Rational(9, 16)
    for delta in (-512, -256, 0, 256, 512):
        c = (center + sp.Rational(delta, n**6)) * I[:, 1]
        assert verdict(n, c, True, k=5) == ([0] if delta > 0 else [])
    print("n=64 k=5 c=r1/2: y0=-1/8 four sites PASS, -1/4 planes FAIL, cap=9/64")
    print("all J signs, both meters; c1=9/16+(-512,-256,0,256,512)/M: PASS PASS PASS FAIL FAIL")


def first_variations():
    """Differentiate four multiplied affine matrices in the fixed E_0 coordinates."""
    h, left, right, x, y, z, u = sp.symbols("h b0 b1 a0 a1 a2 a3")
    for j, k, s, t in product(range(1, 4), range(1, 4), SIGNS, SIGNS):
        L = sp.zeros(4)
        L[0, j], L[j, 0] = 1, sp.Rational(1, 3)
        base, boost, frame = sp.eye(5), sp.zeros(5), sp.zeros(5)
        for i, b, beta, alpha in ((0, s, left, x+y), (k, t, 0, 0),
                                  (0, -s, right, z+u), (k, -t, 0, 0)):
            edge, db, de = sp.eye(5), sp.zeros(5), sp.zeros(5)
            edge[:4, 4] = b*h * I[:, i]
            db[:4, :4] = b*h*beta * L
            db[:4, 4] = db[:4, :4] * edge[:4, 4] / 2
            de[:4, 4] = alpha * edge[:4, 4] / 2
            boost = boost * edge + base * db
            frame = frame * edge + base * de
            base = base * edge
        assert base == sp.eye(5)
        assert (boost[:4, :4] - s*h*(left-right)*L).expand().is_zero_matrix
        shift = h**2 * L * ((right-left)*I[:, 0]/2 + s*t*right*I[:, k])
        assert (boost[:4, 4] - shift).expand().is_zero_matrix
        assert (frame[:4, 4] - s*h*(x+y-z-u)*I[:, 0]/2).expand().is_zero_matrix
    print("affine loops: independent boost and frame variations verified for all 36 orientations")


def check(n, name, **kwargs):
    read = setup(n, name, **kwargs)
    rows, delivered = issue(n, read)
    miss = [{i for i, row in enumerate(rows) if abs(row[b]) > Q(9, 8 * isqrt(n))} for b in (0, 1)]
    if name == "DROP_Y":
        assert all(16 in bad and all(16 <= i < 64 for i in bad) for bad in miss)
    elif name == "LIFT" and kwargs["power"] == 2:
        assert miss == [set(range(16))] * 2
        for b, value in zip(SIGNS, rows[0]):
            assert b * value > 0 and abs(value**2 - 108) < Q(100, n**4)
    else:
        assert miss == [set(), set()]

    matrices = sums(n, read, delivered, 0)
    assert matrices == sums(n, read, delivered, 1)
    c = matrices[W][:, 1]
    fail = verdict(n, c, verify=True)
    if name == "BLIND":
        assert c == -4 * I[:, 1]
    elif name == "CONE":
        assert (sp.Matrix(4, 4, read(Z)[:16]) * c)[1] * 8 == -49 * n**6
    elif name in ("STATIC", "BRANCH"):
        p = kwargs["phase"]
        expected = (-2, -4, -2)[p]
        if name == "STATIC":
            expected += sp.Rational((2, 0, -2)[p], n)
        assert max(map(abs, c - expected * I[:, 1])) <= sp.Rational(32, n**6)
    else:
        assert max(abs(z) for mat in matrices.values() for z in mat) < sp.Rational(16, n**6)
    passing = name in ("LIFT", "DROP_Y")
    assert (not fail) == passing
    if not passing and name != "CONE":
        assert fail == [0]
    for words in (NINE, [w for w in WORDS if w < reverse(w)]):
        results = {(w, j): verdict(n, matrices[w][:, j]) for w in words for j in R}
        assert len(results) in (36, 96)
        assert (not any(results.values())) == passing
        assert results[W, 1] == fail


if __name__ == "__main__":
    first_variations()
    boundary()
    assert len(NINE) == 9 and W in NINE
    for n in (64, 256):
        for name, p in product(("STATIC", "BRANCH"), range(3)):
            check(n, name, phase=p)
        print(f"n={n} STATIC + BRANCH: 3 phases each; old 148 pass, (01, r1) fails both signs")
        for power, backward in product((-2, 1, 2), (False, True)):
            check(n, "BLIND", power=power, backward=backward)
        print(f"n={n} BLIND: F=t^(-2,1,2), both rotations; old 148 pass, S_01 r1=-4 r1")
        check(n, "CONE")
        print(f"n={n} CONE: old 148 pass, (e S_01 r1)_1=-49/8")
        check(n, "LIFT", power=1)
        check(n, "LIFT", power=2)
        check(n, "DROP_Y", power=1)
        print(f"n={n} K=0: 36/96 pass, both meters; old 148 pass for F=t")
        print("F=t^2: both signs fail exactly e[0:16], signed row 0 squared near 108")
        print("F=t, y=0: failures only among K, including row 16, both signs")
