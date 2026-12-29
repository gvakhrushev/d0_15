"""C8. Repair of the cubic axial term with unrestricted frame letters.

Rank witnesses for a polynomial matrix. See AXIAL_CUBIC_RU.md. The large
prime allows the dyadic samples on all the relevant two-angle subtori.
"""
from contextlib import contextmanager
from itertools import product

import numpy as np

import nine
from nine import G, eye, inv, sc, row_reduce, response, interaction, lin


p = 786433
assert all(p % j for j in range(2, 888))
root = 10
assert pow(root, (p-1)//3, p) != 1 and pow(root, (p-1)//2, p) != 1


def turn(d, a=1):
    assert not (p-1) % d
    return pow(root, (p-1)//d*int(a), p)


Q, imag = turn(3), turn(4)


def half(x):
    # Reduce before multiplying, including at the half-angle term of H.
    return x % p * ((p+1)//2) % p


@contextmanager
def field():
    saved = nine.p, nine.imag, nine.half
    try:
        nine.p, nine.imag, nine.half = p, imag, half
        yield
    finally:
        nine.p, nine.imag, nine.half = saved


shifts = list(product(range(3), repeat=3))
signs = list(product(range(2), repeat=3))
powers = np.array([[turn(3, j) for j in (*v, 0)] for v in shifts], dtype=np.int64)
waves = []
for a in (-1, 1):
    x = np.array([0, 1, a, 0])
    waves.append((x, x, 1))
    for w in (-1, 1):
        v = np.array([-1, -w, 0, 0]) if a == 1 else np.array([-1, 0, w, 0])
        waves.append((eye[0]+w*x, v, -imag))
# Twice the Fourier coefficients. The vertex label at a child is reversed.
inputs = [[] for _ in shifts]
for i, u in enumerate(shifts):
    for d, v, factor in waves:
        for sign in (-1, 1):
            k = shifts.index(tuple((u-sign*d[:3]) % 3))
            inputs[i].append((k, d, v, 1 if factor == 1 else sign*factor))


def stencil(roots, allowed, pivot=0, g=G):
    q = np.r_[roots, 1].astype(np.int64)
    pts = np.array([q*q % p*powers % p, *[
        q*(1-2*np.r_[e, 0]) % p*inv(powers) % p for e in allowed]])
    assert np.all(pts[1:]*pts[1:] % p == pts[0])
    pm = [pivot, *[k for k in range(3) if k != pivot], 3]
    s, c = sc(pts[:, :, pm])
    g = g[pm][:, pm]
    return s, c, g, pm


def force(s, c, t, f, d, v, fixed):
    out = interaction(s, c, t, f, d, v)
    if fixed:
        # On a signed line phi=0 in place of -t^T zeta.
        D = np.outer(v, d) % p
        out[6:] = (out[6:]+np.outer(lin(s, c, D)-lin(t, f, D), t)) % p
    return out


def transfer(s, c, g, pm, i, letters, signed=()):
    """22 rows at one output shift. letters(l,k) maps unknowns to zeta."""
    total = 0
    for l in range(len(s)):
        S, C = s[l, i], c[l, i]
        F = response(g, S, C)
        rhs = 0
        for k, d, v, coef in inputs[i]:
            T = letters(l, k)
            if T is None:
                continue
            V = v[pm].copy()
            V[3] = (-V[:3]@g[:3, 3]*pow(int(g[3, 3]), -1, p)) % p
            B = force(S, C, s[l, k], c[l, k], d[pm], V, k in signed)
            rhs = rhs+coef*(B@T % p)
        if np.isscalar(rhs):
            continue
        R = F@(rhs % p) % p
        if l:
            R *= -np.repeat([2*C[1], 2*C[2], 2, 2], [6, 6, 6, 4])[:, None]
        total += R
    return None if np.isscalar(total) else total % p


def rays():
    for i, j, k in ((0, 1, 2), (1, 0, 2), (2, 0, 1)):
        e0, e1, e2 = eye[[i, j, k], :3]
        for e in (-1, 1):
            yield e0, e1+e*e2
            yield e1+e*e2, e0
        yield e0, e1
        yield e0, e2


def pencil(u, v, x, y, outputs=range(27)):
    """The 18 columns correspond to the two allowed polarizations at 9 shifts."""
    roots = [pow(x, int(i), p)*pow(y, int(j), p) % p for i, j in zip(u, v)]
    h, j = np.flatnonzero(u)[0], np.flatnonzero(v)[0]
    s, c, g, pm = stencil(roots, [signs[0], u % 2], h)
    pol = np.column_stack([np.r_[np.cross(u, v), 0], eye[3]])[pm]
    T = {}
    for l, (a, b) in enumerate(product(range(3), repeat=2)):
        k = shifts.index(tuple((a*u+b*v) % 3))
        A, B = c[1, k, 0], c[1, k, pm.index(j)]
        for r, factor in enumerate((1, B+A, B-A)):
            Z = np.zeros((4, 18), dtype=np.int64)
            Z[:, 2*l:2*l+2] = pol*factor % p
            T[r, k] = Z
            assert not np.any(s[r, k]@Z % p)
        assert not np.any((sum(s[r, k, :, None, None]*T[r, k]
                               for r in (1, 2))-s[0, k, :, None, None]*T[0, k]) % p)

    def letters(r, k):
        return T.get((r, k))
    matrices = []
    for i in outputs:
        R = transfer(s, c, g, pm, i, letters)
        if R is not None:
            matrices.append(R)
    return np.vstack(matrices)


# A few output shifts suffice. Indices in lexicographic order.
outlets = [
    [26, 24, 21, 17, 15, 12], [26, 24, 21, 17, 15, 12],
    [25, 24, 21, 16, 15, 12], [25, 24, 21, 16, 15, 12],
    [23, 25, 26], [24, 25, 26],
    [26, 16, 23, 18], [26, 16, 23, 18],
    [25, 17, 21, 19], [25, 17, 21, 19],
    [23, 25, 26], [26, 22, 18],
    [26, 14, 24, 19], [26, 14, 24, 19],
    [23, 17, 22, 18], [23, 17, 22, 18],
    [24, 25, 26], [26, 22, 18],
]


def slopes():
    assert len(list(rays())) == len(outlets) == 18
    for h in range(1, 14):
        for a in (1, 3, 5, 7):
            x = turn(2**(h+3), a)
            for i, ((u, v), outputs) in enumerate(zip(rays(), outlets)):
                M = pencil(u, v, x, turn(8), outputs)
                assert len(row_reduce(M)[1]) == M.shape[1] == 18, (h, a, i)
        print(f"v2 = {h:2d}  4 odd residues x 18 placements, full rank", flush=True)


def multishift(roots, allowed, pivot=0, active=None, fixed=(), skip=()):
    s, c, g, pm = stencil(roots, allowed, pivot)
    if active is None:
        active = list(range(27))
    width = 4*len(s)*len(active)
    I = np.eye(width, dtype=np.int64)
    blocks = {(l, k): I[4*j:4*j+4] for j, (l, k) in
              enumerate(product(range(len(s)), active))}

    def letters(r, k):
        return blocks.get((r, k))

    rows = []
    for (l, k), Z in blocks.items():
        if k not in fixed:
            C = half(1+c[l, k])
            rows.append((((sum(C)-C)*s[l, k]) % p@Z)[None, :])
    for i in active:
        A = sum((1 if not l else -1)*s[l, i, :3, None, None]*letters(l, i)
                for l in range(len(s)))
        rows.append(A.reshape(-1, width))
    for i in range(27):
        if i not in skip:
            R = transfer(s, c, g, pm, i, letters, fixed)
            if R is not None:
                rows.append(R)
    return np.vstack(rows) % p


def planes():
    nplanes = 0
    normals = np.array(list(product(range(32), repeat=3)), dtype=np.int64)
    for r in signs[1:]:
        allowed = [e for e in signs if not np.dot(e, r) % 2]
        j = r.index(1) if sum(r) == 1 else (r.index(0) if sum(r) == 2 else 2)
        a, b = [k for k in range(3) if k != j]
        if sum(r) == 2:
            choices = [(16, 2, n) for n in range(1, 16, 2)]
        elif r == (1, 0, 0):
            choices = [(8, 0, 3)]+[(8*t, n*t, 3) for t in (2, 4) for n in (1, 3, 5, 7)]
        else:
            choices = [(8, n, 3) for n in range(0, 8, 2)]
        remaining = normals[np.all(normals % 2 == r, axis=1)]
        for d, x, y in choices:
            z = np.zeros(3, dtype=int)
            z[j], z[a], z[b] = x, 1, y
            remaining = remaining[remaining@z % d != 0]
            roots = [turn(d, m) for m in z]
            # Omit an entire output-shift equation in case of a degeneracy.
            s, c, _, _ = stencil(roots, allowed, a)
            skip = [k for k in range(27) if any(
                not np.all((1+C) % p) or len(set(C[:3][S[:3] != 0])) < 2
                for S, C in zip(s[:, k], c[:, k]))]
            M = multishift(roots, allowed, a, skip=skip)
            assert M.shape[1] == len(row_reduce(M)[1]) == 540
            nplanes += 1
        assert not len(remaining)
    assert nplanes == 45
    print("Planes. 45 witnesses cover all 28672 primitive residues modulo 32.")
    # This simpler witness leaves one free column in the truncated system.
    skip = [j for j, t in enumerate(shifts) if not t[0]]
    reduced = multishift([turn(8, i) for i in (2, 1, 3)], signs[:4], 1, skip=skip)
    assert len(row_reduce(reduced)[1]) == 539
    print("With the first angle 2/8 and nine output shifts dropped the rank is 539/540.")


def signed():
    for w in product((-1, 0, 1), repeat=3):
        if next((j for j in w if j), 0) != 1:
            continue
        w = np.array(w)
        n = np.count_nonzero(w)
        piv = np.flatnonzero(w)[0]
        q = [turn(16, i) for i in w]
        allowed = [signs[0], w % 2]
        fixed = [shifts.index(tuple((w*a) % 3)) for a in range(3)]
        active = list(range(27))
        if n == 1:
            active = [i for i in active if i not in fixed]
        if n == 3:
            active = fixed
        T = multishift(q, allowed, piv, active, fixed, fixed)
        nullity = (6 if n == 3 else int(w[0] == n == 1))
        assert T.shape[1]-len(row_reduce(T)[1]) == nullity
        print("Signed line", w.tolist(), "width", T.shape[1], "kernel", nullity)


def axial_component():
    # Fourier coefficient at Q e2 of div^c(P ((tr H) I-H^t)) on the actual 3-cell.
    import sympy as sp
    from shared_tones import K, drivers, polar

    r = sp.sqrt(3)/2
    def phase(m):
        return (1, -sp.S.Half+sp.I*r, -sp.S.Half-sp.I*r)[int(m) % 3]

    M = sp.zeros(3)
    for u in shifts:
        H = sp.zeros(3)
        for j, (d, v) in enumerate(zip(drivers, polar)):
            z = phase(u@d)
            a = sp.re(z)-1 if j < 2 else sp.im(z)
            H += a*sp.Matrix(v)*sp.Matrix(d).T
        P = 3*sum(sp.im(phase(u@k)) for k in K)
        M += phase(-u[2])*P*(H.trace()*sp.eye(3)-H.T)
    a = (sp.I*r*M[:, 2]/27).applyfunc(sp.expand)
    assert a == -3*sp.sqrt(3)*sp.I/4*sp.Matrix([0, 1, 3])
    # The scalar contraction at the axis vanishes for *every* shifted pure name.
    for w in shifts:
        t = (np.array(w)+1) % 3-1
        u = (eye[2, :3]-t+1) % 3-1
        assert np.cross(t, u)[2] == 0
    # A component on a nonaxial frequency need not vanish.
    assert np.cross([0, 1, -1], [1, 1, 1])@[1, -1, 0] != 0
    print('Cubic coefficient:', list(a))


if __name__ == "__main__":
    axial_component()
    with field():
        M = multishift((3, 11, 7), signs)
        assert M.shape == (1161, 972) and len(row_reduce(M)[1]) == 972
        print("Full torus. Rank 972/972.")
        planes()
        signed()
        slopes()
