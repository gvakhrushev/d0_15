"""C8. All six short profiles. Symbolic checks, hostile data, one stored sequence."""
from collections import defaultdict
from itertools import combinations, product
from math import sqrt

import numpy as np
import sympy as sp

from four_planes import S, Q, amp, wave, fast, angular, cube
from triangle import a, b, c, e, n, m, p, I, E, BASE, Record, total, bracket, w0, original

B = np.array([0, 1, 1])
C = np.array([1, -1, 0])
q = np.array([1, 1, -1])
ds = dict(a=a, e=e, b=b, c=c, B=B, C=C)
ts = dict(n=n, m=m, p=p, q=q)
ks = ['a', 'b', 'C', 'c', 'B']
v = {k: sp.Matrix(sp.symbols(k+'0:3')) for k in ks}
vm = {k: sp.Matrix(sp.symbols('t'+k+'0:3')) for k in ks}
A0, b0, C0, c0, B0 = [sp.Matrix(ds[k]) for k in ks]
E0 = sp.Matrix(e)
ex, ey, ez = sp.eye(3).columnspace()
u, w = sp.symbols("u w", nonzero=True)


def table():
    rows = defaultdict(list)
    for name, j in ds.items():
        if name == 'e':
            continue
        for t, d in list(ts.items())[:2]:
            for sig, eps in product(S, repeat=2):
                k = cube(sig*d+eps*j)
                if sum(abs(k)) == 3 or sum(abs(k)) == 1 and k[1]:
                    continue
                if k[np.flatnonzero(k)[0]] < 0:
                    continue
                lab = next((l for l, z in ds.items() if np.array_equal(z, k)), str(np.argmax(k)))
                rows[lab].append((name, t, sig, eps, k))
    return rows


tab = table()


def invert():
    # C=e-B, c=e+b: the second Fourier multipliers must be conjugate only in the second pair.
    rng = np.random.default_rng(1551)
    re = rng.integers(-8, 9, (18, 1, 3))
    for sign in S:
        vk = rng.integers(-8, 9, (1, 3, 3))
        vl = rng.integers(-8, 9, (1, 3, 3))
        P, T = np.indices((18, 18))
        g = vk[0, T % 3]+sign*vl[0, (P+sign*T) % 3]
        f = np.cross(re, g)
        z = np.exp(1j*Q)
        ft = (f[:, :3]*z**(-np.arange(3)[None, :, None])).sum(1)/3
        v1 = (vk*z**(-np.arange(3)[:, None])).sum(1)/3
        v2 = (vl*z**(-sign*np.arange(3)[:, None])).sum(1)/3
        ref = np.cross(re[:, 0], v1+sign*z**(sign*np.arange(18)[:, None])*v2)
        assert abs(ft-ref).max() < 1.e-12
    assert np.array_equal(np.cross(e, b), p) and np.array_equal(np.cross(e, c), p)
    assert np.array_equal(np.cross(e, B), -q) and np.array_equal(np.cross(e, C), q)
    print("The two paired readings use b+c and B-conjugate(C).")
    for name, row in tab.items():
        print(name, " ".join(f"{k}{t}({s:+},{g:+})" for k, t, s, g, _ in row))
        if name in ('0', '2'):
            W = sp.Matrix.vstack(*(v[k] for k, *_ in row))
            H = sum((angular(s*ts[t], ds[k], r, v[k]) for k, t, s, _, r in row), sp.zeros(6, 1))
            M = H.jacobian(W)
            assert M.rank() == 2 and M[:, [int(name), int(name)+3]].rank() == 2
        if name in ('b', 'C', 'B', 'c'):
            (j, t, s, g, r), (k, t2, s2, g2, r2) = row
            H = angular(s*ts[t], ds[j], r, v[j])+angular(s2*ts[t2], ds[k], r2, v[k])
            H = H.col_join(sp.Matrix([v[k][np.argmin(abs(ds[k]))]]))
            M = H.jacobian(v[j].col_join(v[k]))
            P = M.rref()[0][:4, :]
            assert P.rank() == 4
            print("  rank 4,", P.tolist())


def response(vp, vn, U, labels=None, planes=('n', 'm')):
    """Use both signs of each target, without assuming reality in the input columns."""
    rows = []
    for key in tab if labels is None else labels:
        for flip in S:
            terms = [angular(flip*s*ts[l], ds[h], flip*k,
                             U[l, flip*s]*(vp if flip*g == 1 else vn)[h])
                     for h, l, s, g, k in tab[key] if l in planes]
            if terms:
                rows.extend(sum(terms, sp.zeros(6, 1)))
    return sp.Matrix(rows)


def polars(vp, vn):
    """Extract the quadratic coefficient as a sum over actual pairs and harmonics."""
    out = {}
    for t, normal in list(ts.items())[:2]:
        val = sp.zeros(3, 1)
        for i, j in combinations(ks, 2):
            d0, d1 = ds[i], ds[j]
            if d0@normal or d1@normal:
                continue
            for s, g in product(S, repeat=2):
                if np.array_equal(cube(s*d0+g*d1), normal):
                    sign = int(np.cross(d0, d1)@normal)//3
                    val += sign*(vp if s > 0 else vn)[i].cross((vp if g > 0 else vn)[j])
        out[t] = val.applyfunc(sp.factor)
    return out


def conjdict(vp):
    return {k: sp.conjugate(s).subs({sp.conjugate(u): 1/u, sp.conjugate(w): 1/w})
            for k, s in vp.items()}


def assert_same(l, r):
    assert all(sp.cancel(z) == 0 for z in l-r), (l, r)


def variable(cols):
    return sp.Matrix([z for arr in (v, vm) for k in cols for z in arr[k]])


def one():
    N = sp.Matrix(n)
    # Direct elimination on b, C, a before introducing an 18-column minor.
    tests = (
        ('b', [0, 3, 4], u*v['C']-vm['a'][[0, 2, 1], :]),
        ('C', [0, 3, 5], v['b']-u*vm['a'][[1, 0, 2], :]),
        ('a', [0, 3, 4], vm['b']+u*vm['C'][[2, 1, 0], :]),
    )
    for label, idx, target in tests:
        eq = response(v, vm, {('n', 1): 1, ('n', -1): u}, labels=(label,), planes=('n',))
        block = eq[idx, :].jacobian(variable('abC'))
        reduced = target.jacobian(variable('abC'))
        assert block.rank() == reduced.rank() == block.col_join(reduced).rank() == 3
    D = response(v, vm, {('n', 1): 1, ('n', -1): u}, planes=('n',)).jacobian(variable('abC'))
    piv = tuple(D.T.rref()[1])
    det = sp.factor(D[list(piv), :].det())
    ref = 531441*(u-1)**2*(u+1)**4*(u**2-u+1)**4*(u**2+u+1)**2/sp.Integer(16777216)
    assert sp.cancel(det-ref) == 0
    print("One tone. Rows (zero based)", piv, "det =", det)
    assert D.subs(u, 1).rank() == 16 and D.subs(u, -1).rank() == 14
    # Remove one profile, leaving the m triangle with B parallel to a.
    L = response(v, vm, {('m', 1): 1, ('m', -1): u}, labels=('B','c','a'), planes=('m',))
    L = L.col_join(A0.cross(v['B'])).col_join(A0.cross(vm['B'])).jacobian(variable('aBc'))
    idx = [36, 37, 39, 40, 0, 3, 4, 6, 9, 10, 12, 15, 17, 18, 21, 23, 24, 30]
    other = sp.factor(L[idx, :].det())
    assert sp.cancel(other+6561*u**4*(u**3+2)*(2*u**3+1)/65536) == 0
    print("Five profiles, auxiliary minor:", other)
    i, j, k, l = sp.symbols("r s t g", real=True)
    x, y = i+sp.I*j, k+sp.I*l
    vp = {'a': sp.conjugate(x)*A0, 'b': x*b0, 'C': x*C0, 'c': x*C0, 'B': -sp.conjugate(x)*b0}
    minus = {'b': x*B0+y*ex, 'C': x*c0+y*ez, 'a': -sp.conjugate(x)*E0-sp.conjugate(y)*ey,
             'c': -x*c0-y*ex, 'B': sp.conjugate(x)*B0+sp.conjugate(y)*ez}
    for sig, sol in [(1, vp), (-1, minus)]:
        neg = conjdict(sol)
        vals = sp.Matrix([y0 for U in (sol, neg) for key in 'abC' for y0 in U[key]])
        assert all(sp.expand(f) == 0 for f in D.subs(u, sig)*vals)
        assert vals.jacobian([i, j, k, l]).rank() == 3-sig
        for z in [sol['b']+sol['c'], sol['B']-neg['C']]:
            assert all(sp.expand(f) == 0 for f in A0.cross(z))
        ans = polars(sol, neg)
        if sig == 1:
            for key in ('n', 'm'):
                assert_same(ans[key], 3*(i**2+j**2)*N)
        else:
            assert_same(ans['n'], ((i-k)**2+(j-l)**2)*N)
            assert sp.simplify(sp.re(ans['m'][0])-(i+k)**2-(j+l)**2) == 0
    print("Kernels at u=+1,-1 checked, dimensions 2 and 4. Incompatible cross products.")


def two():
    i, j, k, l = sp.symbols("r s t g", real=True)
    x, y = i+sp.I*j, k+sp.I*l

    def both(x, y):
        return {'a': sp.Matrix([sp.conjugate(x), 0, sp.conjugate(y)]),
                'b': u*sp.Matrix([0, x, y]), 'C': sp.Matrix([x, y, 0])/u,
                'c': w*sp.Matrix([x, -y, 0]), 'B': w*sp.Matrix([0, sp.conjugate(x), -sp.conjugate(y)])}
    sol = both(x, y)
    U = {('n', 1): 1, ('n', -1): u, ('m', 1): 1, ('m', -1): w}
    rows = response(sol, conjdict(sol), U, labels=('b', 'C', 'B', 'c', '0', '2'))
    assert all(sp.cancel(f) == 0 for f in rows)
    Q0 = polars(both(x, x), conjdict(both(x, x)))
    for name, sg in [('n', 1), ('m', -1)]:
        assert_same(Q0[name].subs(w, u), (i*i+j*j)*sp.Matrix([sg, -1-2*u**3, sg])/u**2)
    # h parallel to a. Substitute the only possible y and ratio w/u.
    for z in [sp.I, -sp.I]:
        vp = both(x, -z*x)
        vn = conjdict(vp)
        for col in [vp['b']+vp['c'], vp['B']-vn['C']]:
            assert all(sp.cancel(a1.subs(w, z*u)) == 0 for a1 in A0.cross(col))
        Qt = polars(vp, vn)['n'].subs(w, z*u)
        assert sp.cancel(u**2*(Qt[0]-Qt[1])-(i*i+j*j)*(1+z+(1-3*z)*u**3)) == 0
        assert abs((1+z)/(1-3*z))**2 == sp.Rational(1, 5)
    print("Two tones. Four rank-four systems, incompatible signs or |u^3|^2=1/5.")


polar = dict(a=e, e=a, b=-B, B=-b, c=-C, C=-c)
axes = np.stack(list(ds.values()))
pol = np.stack([polar[k] for k in ds])
plane = np.stack(list(ts.values()))


def hostile():
    vp = {k: sp.Matrix(polar[k]) for k in ks}
    U = {('n', 1): 1, ('n', -1): -1, ('m', 1): -1, ('m', -1): 1}
    assert not any(response(vp, vp, U))
    assert all(not any(E0.cross(y)) for y in [vp['b']+vp['c'], vp['B']-vp['C']])
    for label, d in ts.items():
        active = [l for l in ds if ds[l]@d == 0]
        assert abs(round(np.linalg.det([polar[l] for l in active]))) == 2
        g = sum((int(np.cross(ds[k], ds[t])@d//3)*np.cross(polar[k], polar[t])
                 for k, t in combinations(active, 2)))
        assert np.array_equal(g, d)
    assert np.array_equal(pol[1], a)
    print("Hostile columns pass all short and axial tests. Actual quadratic vectors: n, m, p, q.")


def data(i, pts, short=False):
    args = pts[:, :3]@axes.T
    z = args[:, 1]
    it = range(3, i.bit_length()+1)
    if short:
        k = i.bit_length()-1
        assert 1 << k == i and k % 2 == 0 and i >= 4096 and np.max(abs(pts)) <= 5
        it = (k,)
    W = sum((wave(k, i, z)*(1+2*fast(z, i, 1 << k).real)/3 for k in it),
            start=np.zeros(len(pts)))
    coeff = np.zeros(args.shape)
    T = np.zeros(len(pts))
    phase = pts[:, :3]@plane.T
    for r in range(i-96 if short else 3, i+1):
        t, s = amp(r), amp(r+1) if r < i else 0.
        coeff += (t-s)*(fast(args, i, r).real-1)
        T -= .75*(t*t-s*s)*(fast(phase, i, r).real-1).sum(axis=1)
    return coeff, W, T


def frame(i, pts):
    coeff, W, T = data(i, pts)
    F = E+np.einsum("ni,ij,ik->njk", coeff, pol, axes)+W[:, None, None]*np.outer(e, e)
    out = np.zeros((len(pts), 4, 4))
    out[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    out[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return out, T/3


def record():
    anchor, _ = frame(16, np.zeros((1, 4), dtype=int))
    assert np.allclose(anchor[0, 0], np.array([1., 2., 3., 16.])/16, rtol=0, atol=1.e-14)
    bound = 24*amp(3)+4*amp(8)/(1-2**(-.25))
    assert bound < .033
    print("Bound on spatial perturbation", round(bound, 9))
    rng = np.random.default_rng(1561)
    r = rng.integers(-10000, 10000, size=(153, 4))
    for i in [*range(3, 24), 31, 32, 63, 64]:
        for u1, u2 in zip(frame(i, r), frame(i+1, r*2)):
            assert abs(u1-u2).max() < 2.e-13
        if i <= 23:
            for axis, sector in product((1, 3), (0, 15)):
                def turn(j, l):
                    K = Record(j).K(r*2.**(-i)+l*I[axis]*2.**(-i-2), axis, sector)
                    return np.linalg.solve(I-K/2, I+K/2)
                assert abs(turn(i, 2)-turn(i+1, 1)@turn(i+1, 3)).max() < 2.e-13
    print("Stored profiles, both signs and products of half-rotations through grid 23.")


def probe():
    xyz = np.indices((3, 3, 3)).reshape(3, -1).T
    pts = np.concatenate([xyz+h for h in np.vstack([E, -E]).astype(int)])
    z = xyz@plane.T
    target = -1.5*np.sin(Q)*np.sin(Q*z)@plane
    assert abs(np.linalg.norm(target)/sqrt(27)-9/(2*sqrt(2))) < 2.e-14
    idx, = np.flatnonzero((xyz == np.array([1, 1, 2])).all(axis=1))

    def div(cof):
        g = cof.reshape(6, 27, 3, 3)
        return np.einsum("insi->ns", g[:3]-g[3:])/2

    def minor(inc):
        return np.cross(inc[:, :, [1, 2, 0]], inc[:, :, [2, 0, 1]], axis=1)
    print("Grid      RMS N/t^2       max change N/t^2     weighted mixed/t^3")
    for k in [4, 6, 8, 10, 12, 16, 20, 24, 28]:
        i, t = 1 << k, amp(1 << k)
        coeff, W, T = data(i, pts, short=i > 4096)
        base = np.einsum("ni,ij,ik->njk", coeff, pol, axes)
        add = W[:, None, None]*np.outer(e, e)
        second = minor(base+add)
        mixed = second-minor(base)
        actual = div(second)/t**2
        loss = abs(div(mixed)).max()/t**2
        # The constant weight is removed before evaluating the very small correction.
        first = W[:, None, None]*(2*E-np.outer(e, e))
        weighted = div(np.expm1(2*T)[:, None, None]*(first+mixed))[idx, 1]/t**3
        assert np.max(abs(actual-target)) < 64/i
        assert loss < 20/i
        assert abs(weighted+4.5) < 100*(t+1/i)
        print(f"{i:9}   {np.linalg.norm(actual)/sqrt(27):12.9f}        {loss:16.11f}"
              f"    {weighted:17.10f}")


if __name__ == "__main__":
    invert()
    one()
    two()
    hostile()
    record()
    probe()
    original(frame)
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=frame, record=Record, commutator=bracket, phase=w0-2*I[0])
