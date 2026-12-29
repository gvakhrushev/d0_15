"""C8. Two hidden increments in four 111 planes. Exact checks and original loops."""
from collections import defaultdict
from itertools import product
from math import sqrt

import numpy as np
import sympy as sp

from cross_readout import E, I, Q, Record, BASE, bracket, w0, total, fast, cofactor
from two_planes import amp

S = (1, -1)
a = {i: np.array([1, 0, -i]) for i in S}
b = {i: np.array([0, 1, -i]) for i in S}
normals = {(s, t): np.array([s, t, 1]) for s, t in product(S, repeat=2)}
d, m = normals[1, 1], normals[-1, -1]


def cube(v):
    return (v+1) % 3-1


def angular(n, j, k, f):
    l = sp.Matrix(k)
    j = sp.Matrix(j)
    C = [sp.Rational(1, 4) if z else 1 for z in k]
    z = sp.Matrix([j[p]*sum(f[i]*(C[p]*l[i]-sp.Rational(int(n[i]), 4)) for i in range(3))
                   - sum(j[i]*f[i]*(C[i]*l[p]-sp.Rational(int(n[p]), 4)) for i in range(3))
                   for p in range(3)])
    A = j.dot(f)*l-j*f.dot(l)
    return l.cross(A).col_join(l.cross(z))


def signs():
    tab = defaultdict(list)
    X, Y = sp.symbols("X Y")
    for (s, t), n in normals.items():
        A, B = a[-s], b[-t]
        assert np.array_equal(np.cross(a[s], b[t]), n)
        assert np.array_equal(np.cross(A, B), normals[-s, -t])
        assert {(int(w@A), int(w@B)) for w in normals.values()} == {
            (0, 0), (2*s, 2*t), (0, 2*t), (2*s, 0)}
        poly = sum(int(c)*(X**int(A[j])*Y**int(B[j])-X**int(-A[j])*Y**int(-B[j]))
                   for j, c in enumerate(np.cross(A, B)))
        assert sp.expand(poly-(X**s-1)*(Y**t-1)*(1-X**(-s)*Y**(-t))) == 0
        for j, p, neg, pos in (
            (a[s], s, t*b[t], np.array([-s, t, 0])),
            (b[t], t, s*a[s], np.array([s, -t, 0])),
            (A, s, t*E[1], -normals[s, -t]),
            (B, t, s*E[0], -normals[-s, t]),
        ):
            for h, mode in ((-p, neg), (p, pos)):
                assert np.array_equal(cube(n+h*j), mode)
                for sign in S:
                    tab[tuple(sign*mode)].append((sign*n, j, sign*h))
    print("Exact signs in (1485),", sum(map(len, tab.values())), "entries on", len(tab), "frequencies.")
    f, g = [sp.Matrix(sp.symbols(x)) for x in ("x y z", "X Y Z")]
    for j in (*a.values(), *b.values()):
        for k in [j, -j]:
            (n1, v1, _), (n2, v2, _) = tab[tuple(k)]
            rows = angular(n1, v1, k, f)+angular(n2, v2, k, g)
            P = sp.Matrix([sp.Matrix(n1).dot(f), sp.Matrix(n2).dot(g)]).col_join(rows)
            mat = P.jacobian(f.col_join(g))
            assert mat.rank() == 6
            if np.array_equal(k, b[1]):
                det = mat[[0, 1, 2, 3, 5, 6], :].det()
                assert det == -sp.Rational(9, 2)
    for j in (0, 1):
        assert len(tab[tuple(E[j])]) == 4
    print("Rank 6 for all eight longitudinal readings, determinant (1497):", det)
    # In (1454), the two swaps impose total symmetry on the tensor.
    idx = list(product(range(3), repeat=3))
    Id = sp.eye(27)
    def swap(i, j):
        return sp.Matrix.vstack(*(Id[idx.index(tuple(p[j] if k == i else p[i] if k == j else p[k]
                                                    for k in range(3))), :]-Id[h, :]
                                  for h, p in enumerate(idx)))
    mat = swap(0, 1).col_join(swap(0, 2))
    assert mat.rank() == mat.col_join(swap(1, 2)).rank() == 17
    print("Triple with three separate planes: both kernels intersect in dimension 10, C vanishes.")


def read_pair(x, s, t, i, j):
    """Twice L_ab on a scalar or a vector, with arbitrary array axes for its arguments."""
    def shift(r, h):
        return np.roll(r, tuple(-v for v in h), (i, j))
    out = sum(int(q)*(shift(x, (r, v))-shift(x, (-r, -v)))
              for q, r, v in zip(normals[s, t], a[s], b[t]))
    for w in normals.values():
        if not np.array_equal(w, normals[s, t]):
            out = shift(out, (a[s]@w, b[t]@w))-out
    return out


def alternation():
    rng = np.random.default_rng(1490)
    size = 12
    u, v, w = rng.integers(-7, 8, (3, size, 3))
    count = 0
    for s, t, reflect in product(S, S, S):
        x, y, z = u[:, None, None, :], (u if reflect == 1 else v)[None, :, None, :], w[None, None]
        left = read_pair(np.sum(y*read_pair(np.cross(x, z), s, t, 0, 2), -1), s*reflect, t, 1, 2)
        right = read_pair(np.sum(x*read_pair(np.cross(y, z), s*reflect, t, 1, 2), -1), s, t, 0, 2)
        assert np.array_equal(left, -right) and left.any()
        count += 1
    print("Integer contractions (1490) for one or two functions, all signs:", count)
    # Real outer product and one common complex scalar.
    c, d0 = rng.integers(-8, 9, (2, size))
    t = rng.integers(-8, 9, (size, size))+1j*rng.integers(-8, 9, (size, size))
    def G(p, q):
        return np.outer(np.roll(c, -p-2)-np.roll(c, -p), np.roll(d0, -q-2)-np.roll(d0, -q))*t
    for s, t0 in product(S, S):
        assert np.vdot(G(0, 0), G(2*s, 2*t0)) == np.vdot(G(2*s, 0), G(0, 2*t0))
    # Complex factors would defeat the reflection, even with exact diagonal invariance.
    z = np.exp(2j*np.pi/size)
    g = z**(np.arange(size)[:, None]-np.arange(size)[None, :])
    assert np.max(abs(np.roll(g, (2, 2), (0, 1))-g)) < 1e-12
    assert np.min(abs(np.roll(g, (2, -2), (0, 1))-g)) > 1
    print("Real reflection checked. A complex pair alone would not force the second sign.")


def wave(k, j, z):
    M = 2**k
    if k % 2 == 0:
        num, denpow = 1, j-M+1
        if denpow <= 0:
            return np.zeros_like(z, dtype=float)
        if denpow == 1:
            return -2*amp(M)*(z % 2)
        if denpow == 2:
            return amp(M)*np.array([0, -1, -2, -1])[z % 4]
    else:
        num, denpow = (1 << (M//4))//(2*k+3), j-3*M//4
        if denpow <= 0:
            return np.zeros_like(z, dtype=float)
    den = 1 << denpow
    scaled = np.array([num*int(w) % den / den for w in z.ravel()]).reshape(z.shape)
    return amp(M)*(np.cos(2*np.pi*scaled)-1)


def sample(j, n):
    x, y, Z, W, r = (n[:, :3]@np.stack([a[1], b[1], a[-1], b[-1], d]).T).T
    f, g, U, V, T = np.zeros((5, len(n)))
    for k in range(3, j.bit_length()+1):
        U += wave(k, j, Z)
        V += wave(k, j, W)
    alpha = np.stack([x, y, r])
    for l in range(3, j+1):
        m, p = amp(l), amp(l+1) if l < j else 0.
        F, G, H = fast(alpha, j, l).real-1
        f += (m-p)*F
        g += (m-p)*G
        T += .75*(m*m-p*p)*H
    return f, g, U, V, T


def matrix(f, g, u, v0):
    return (np.outer(b[1], a[1])*f[:, None, None]+np.outer(a[1], b[1])*g[:, None, None]
            +np.outer(a[1], a[-1])*u[:, None, None]+np.outer(b[1], b[-1])*v0[:, None, None])


def frame(j, n):
    f, g, U, V, T = sample(j, n)
    F = E+matrix(f, g, U, V)
    A = np.zeros((len(n), 4, 4))
    A[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    A[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return A, T/3


def storage():
    bound = 8*amp(3)+8*amp(8)/(1-2**(-1/4))
    assert bound < .06
    print("Uniform bound on ||F-I||:", round(bound, 9))
    n = np.random.default_rng(1500).integers(-10000, 10000, size=(96, 4))
    for i in [*range(3, 24), 31, 32, 63, 64, 127, 128]:
        for old, new in zip(frame(i, n), frame(i+1, 2*n)):
            assert np.max(abs(old-new)) < 1.e-13
        for axis in (1, 3):
            def turn(j, l):
                k = Record(j).K(n*2.**(-i)+l*I[axis]*2.**(-i-2), axis, 0)
                return np.linalg.solve(I-k/2, I+k/2)
            assert np.max(abs(turn(i, 2)-turn(i+1, 1)@turn(i+1, 3))) < 1.e-13
    print("Stored fields and both half-rotations for grids 3-23 and near 32, 64, 128.")
    for k in (7, 9, 11, 13):
        M, p = 2**k, 2*k+3
        assert p*3 < 2**(M//8-2)
        for j in range(7*M//8, M+1):
            assert 3*pow(2, M-j, p) % p != 0
            assert -wave(k, j, np.array([3]))[0] >= 2*amp(M)/p**2
    print("Odd blocks: whole final eighth through k=13.")


def measurements():
    n = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    steps = np.vstack([I[:3], -I[:3]]).astype(int)
    target = 1.5*np.sin(Q)*np.sin(Q*((n[:, :3]@d) % 3))[:, None]*d
    assert abs(np.linalg.norm(target)/sqrt(len(n))-9/(4*sqrt(2))) < 1e-13
    sites = np.concatenate([n+x for x in steps])
    def div(arr):
        values = arr.reshape(6, 27, 3, 3)
        return np.einsum("insi->ns", values[:3]-values[3:])/2
    def both(k, j):
        U = wave(k, j, sites[:, :3]@a[-1])
        V = wave(k, j, sites[:, :3]@b[-1])
        return U, V, (U*V)[:, None, None]*np.outer(d, m)
    print("i     N/t^2 RMS     weighted mixed/t^4    next mixed/t^2")
    for k in (4, 6, 8, 10, 12):
        j = 2**k
        f, g, U, V, T = sample(j, sites)
        uk, vk, L = both(k, j)
        measured = sum(i*l*cofactor(matrix(f, g, U-uk*(i < 0), V-vk*(l < 0)))
                       for i, l in product((-1, 1), repeat=2))
        assert np.max(abs(measured-L)) < 1.e-20
        assert np.all(div(L) == 0)
        N = div(cofactor(matrix(f, g, U, V)))/amp(j)**2
        assert np.max(abs(N-target)) < 16/j
        G = div(L*np.expm1(2*T)[:, None, None])[18]/amp(j)**4
        assert abs(G-4.5).max() < 30/j
        Next = div(both(k, j+1)[2])[9]/amp(j)**2
        assert abs(Next-1).max() < 1e-14
        print(f"{j:4}   {np.linalg.norm(N)/sqrt(len(n)):11.8f}   {G[0]:19.8f}      {Next[0]:12.8f}")


def explicit_rows():
    from check import ETA, site_rows
    sites = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    table = np.indices((5, 5, 5, 1)).reshape(4, -1).T-np.array([1, 1, 1, 0])
    print("Maximum residuals on 27 sites for the active mixed pair, both meters.")
    for j in (16, 17):
        R = Record(j)
        h = 2.**(-j)
        E0, phi = frame(j, table)
        def at(p):
            r = np.rint(p[..., :3]/h).astype(int)+1
            assert r.min() >= 0 and r.max() <= 4
            return r@np.array([25, 5, 1])
        R.e = lambda p: E0[at(p)]
        R.phi = lambda p, sector: phi[at(p)]
        rows = site_rows(R, sites*h, h, ETA, (0, 15))
        assert all(np.isfinite(w).all() for w in rows)
        print(f"{j:3}   " + " ".join(f"{abs(w).max():.6f}" for w in rows))


if __name__ == "__main__":
    signs()
    alternation()
    storage()
    measurements()
    explicit_rows()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=frame, record=Record, commutator=bracket, phase=w0-2*I[0])
