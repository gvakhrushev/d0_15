"""C8. Cancellation at all eight preimages and the transfer on five grids."""

from itertools import combinations, product

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows
from thirteen import NORMALS, dot

DIRECTIONS = ((0, 1, 1), (1, 0, 1), (1, 0, -1), (1, 1, 1))
FREQ = (2, 1, -1, 2)
SCALE = 1/(2-sp.sqrt(2))


def level(r):
    return 2**((r-1)*(r+2))


def sparse_pairs():
    a, b, c, d = map(sp.Matrix, DIRECTIONS)
    assert a.cross(b) == sp.Matrix([1, 1, -1])
    assert c.cross(d) == sp.Matrix([1, -2, 1])
    w = 2*a+b
    assert w == 2*d-c == sp.Matrix([1, 2, 3])
    assert a.cross(c).dot(w) == -2
    for u, v in ((b, c), (a, d), (b, d)):
        assert 0 in u.cross(v)

    # wt is the scalar coefficient after stripping i/r^4.
    for r in range(1, 7):
        size = level(r)
        assert level(r+1) % (8*size) == 0
        for scale in (4, 8):
            N = scale*size
            terms = {}
            for l, t in product(range(1, r+1), repeat=2):
                for u, v, i, h, weight in ((a, b, 2, 1, 1), (c, d, -1, 2, SCALE)):
                    for sign in (1, -1):
                        k = sign*(level(l)*i*u+level(t)*h*v)
                        key = tuple(int(x % N) for x in k)
                        if any((x-y*size) % (4*size) for x, y in zip(key, w)):
                            continue
                        assert (l, t, sign) == (r, r, 1)
                        args = [2*sp.pi*x/N for x in key]
                        wt = sp.simplify(weight*dot(u.cross(v), list(map(sp.sin, args)))/2)
                        terms.setdefault(key, []).append(wt)
            assert set(terms) == {tuple(size*w)}
            vals = terms[tuple(size*w)]
            assert vals == ([1, 0] if scale == 4 else [sp.Rational(1, 2), -sp.Rational(1, 2)])
            if scale == 8:
                for offset in product((0, 1), repeat=3):
                    key = tuple(size*(w+4*sp.Matrix(offset)))
                    assert sum(terms.get(key, [])) == 0
                    assert a.cross(c).dot(sp.Matrix(key)) % N != 0
    k = sp.pi*w/4
    assert [sp.simplify(2*(sum(map(sp.cos, k))+v)) for v in (1, sp.cos(k[1]))] == [2, 0]
    print("Six sparse levels: all eight fine coefficients vanish, coarse coefficient i/r^4")
    print("Separately the two fine contributions are +i/(2r^4), -i/(2r^4), multipliers 2 and 0")


def physical_rows():
    dirs = np.array(DIRECTIONS)
    steps = np.eye(4)
    rng = np.random.default_rng(10529)

    def waves(x, r):
        t = (x[..., :3]@dirs.T)*FREQ
        z = sum(np.expm1(2j*np.pi*((level(l)*t) % 1))/l**2 for l in range(1, r+1))
        z[..., 1] = 1j*z[..., 1].conj()
        z[..., 3] = 1j*float(SCALE)*z[..., 3].conj()
        return z

    def differences(x, r, h):
        val = np.zeros(x.shape[:-1])
        for i in range(3):
            p, m = (waves(x+sign*h*steps[i], r) for sign in (1, -1))
            for t, v in combinations(range(4), 2):
                val += np.cross(dirs[t], dirs[v])[i]*(
                    p[..., t].conj()*p[..., v]-m[..., t].conj()*m[..., v]).imag/2
        return val

    for r in (1, 2, 3):
        class Example:
            def e(self, x):
                z = waves(x, r)
                pol = z.real[..., None]*steps[0]+z.imag[..., None]*steps[1]
                return BASE+np.swapaxes(pol, -1, -2)@np.pad(dirs, ((0, 0), (0, 1)))/128

            def phi(self, x, t):
                return np.zeros(x.shape[:-1])

            def K(self, x, i, t):
                return np.zeros(x.shape[:-1]+(4, 4))

            def y(self, x, t):
                return np.zeros(x.shape)

        for width in (4, 8):
            N = width*level(r)
            pts = rng.integers(N, size=(12, 4))/N
            assert np.array_equal(waves(pts, r), waves(pts, r+1))
            ge, gk, gp, gy = site_rows(Example(), pts, 1/N, ETA, (0, 15))
            assert max(np.max(abs(q/N**2)) for q in (ge, gp, gy)) < 1.e-11
            expected = np.zeros_like(gk)
            expected[:, :, 3, 2, 3] = -differences(pts, r, 1/N)[None, :]/(2*128**2)
            expected -= np.swapaxes(expected.copy(), -1, -2)
            assert np.max(abs(gk/N**2-expected)) < 1.e-11
            assert np.max(abs(expected)) > 1.e-10
            if r == 1:
                grid = np.stack(np.indices((N, N, N)), axis=-1)/N
                data = differences(np.pad(grid, ((0, 0), (0, 0), (0, 0), (0, 1))), r, 1/N)
                coeff = np.fft.fftn(data)/N**3
                for offset in product(range(width//4), repeat=3):
                    key = tuple(np.arange(1, 4)+4*np.array(offset))
                    assert abs(coeff[key]-(1j if width == 4 else 0)) < 1.e-11
    print("Both sectors at 72 sampled sites, exact stored profiles, independent FFT for N=4 and 8")


def rank_and_axes():
    axes = [u for u in product((-1, 0, 1), repeat=3) if u > (0, 0, 0)]
    count = 0
    for n in NORMALS:
        if 2 not in map(abs, n):
            continue
        a, b = sorted((a for a in axes if dot(n, a) == 0), key=lambda v: dot(v, v))
        assert dot(a, a) == 2 and dot(b, b) == 3
        # Laurent polynomial for twice the central contribution, independent of overall sign.
        x, y = sp.symbols("x y", nonzero=True)
        raw = sum(l*(x**s*y**t-x**(-s)*y**(-t)) for l, s, t in zip(n, a, b))
        ratio = sp.cancel(raw/((y-1/y)*(2-x-1/x)))
        assert abs(ratio) == 1
        assert 1 in map(abs, sp.Matrix(a).cross(sp.Matrix(b)))
        factors = [(abs(dot(a, m)), abs(dot(b, m))) for m in NORMALS if m != n]
        assert sorted(u for u, v in factors if not v) == [3, 3]
        assert sorted(v for u, v in factors if not u) == [1, 3, 4]
        oblique = [(u, v) for u, v in factors if u*v]
        assert len(oblique) == 10 and tuple(map(sum, zip(*oblique))) == (18, 22)
        count += 1
    assert count == 12
    print("All 12 planes 211: separated multiplier, rank <= 2, axial 3,3 and 1,3,4")
    print("Ten oblique differences, widths 18 and 22. Degree bounds 36 and 44")
    assert 4*(1+3+12*(36+44)) == 3856

    # Axis checks in one plane, ten bits of phase suffice for these samples.
    a, b = (0, 1, -1), (1, -1, -1)
    cases = set()
    N = 1024
    for u in range(1, N, 2):
        for p, q in ((0, u), (u, 0), (u, N//4), (u, N//2), (u, 3*N//4)):
            k = [p*s+q*t for s, t in zip(a, b)]
            group = {m for m in NORMALS if dot(m, k) % N == 0}
            if not p:
                assert group == {m for m in NORMALS if dot(b, m) == 0}
                assert len(group) == 3
            else:
                assert all(dot(a, m) == 0 for m in group)
                if q:
                    assert all(m[0] == 2 for m in group)
                else:
                    assert len(group) == 4
            cases.add((not p, q == 0, len(group)))
    assert cases == {(True, False, 3), (False, False, 2), (False, True, 4)}
    print("2560 high dyadic axial points: all 3, 2, 4 plane cases seen")


def five_grids():
    b, x = sp.symbols("b x")

    def check(values):
        divisor = sp.Poly(sp.prod(b-u for u in (2, *values)), b)
        cur = [sp.sympify(u) for u in values]
        f, p = sp.Poly(b, b), sp.Poly(1, b)
        polys = []
        for r in range(5):
            polys.append(p)
            if r < 4:
                p *= f+sum(cur)
                f = f*f-2
                cur = [u*u-2 for u in cur]
        reduced = [sp.Poly(u.rem(divisor).as_expr().subs(b, x+2), x) for u in polys]
        A = sp.Matrix(4, 5, lambda i, r: reduced[r].nth(i))
        assert A[:, :4].det()
        w = A.nullspace()[0]
        assert w[4] == 1
        assert not sum((w[r]*polys[r] for r in range(5)), sp.Poly(0, b)).rem(divisor)
        # Direct grid-by-grid transfer independent of the polynomial remainder.
        cur = list(map(sp.sympify, values))
        M = [sp.S.One]*4
        total = [w[0]]*4
        for r in range(1, 5):
            for i, z in enumerate((2, *cur)):
                M[i] *= sum(cur)+z
                total[i] += w[r]*M[i]
            cur = [u*u-2 for u in cur]
        assert total == [0]*4
        return A, sum(w[i]*x**i for i in range(5))

    A, P = check((2, 2, 2))
    assert A == sp.Matrix([[1, 8, 64, 512, 4096], [0, 1, 40, 1344, 43520],
                           [0, 0, 12, 2016, 274176], [0, 0, 1, 1512, 936768]])
    assert A[:, :4].det() == 16128
    assert sp.factor(P) == sp.prod(x-c for c in (8, 32, 128, 512))
    assert P.subs(x, 2) == 11566800
    # A rule fitted only at zero fails even for nearby, nearly coincident cosines.
    for offsets in ((1, 1, 1), (0, 0, 1), (1, 2, 7), (0, 1, 3)):
        vals = [2-sp.Rational(d, 1000) for d in offsets]
        B, Q = check(vals)
        assert Q != P and B*A.nullspace()[0] != sp.zeros(4, 1)
    print("Five grids including repeated roots, determinant 16128, response to 2 is 11566800")
    print("Using only the coefficients at zero fails in all four nearby controls")


if __name__ == "__main__":
    sparse_pairs()
    physical_rows()
    rank_and_axes()
    five_grids()
