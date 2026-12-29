"""C8. A correction of third order with no assumption of periodicity.

See SIDE_REPAIR_RU.md. Modular ranks are nonzero minor witnesses only.
The upper bounds on the remaining ranks use exact integer arithmetic.
"""
from contextlib import contextmanager
from itertools import product

import numpy as np
from sympy.polys.matrices import DomainMatrix

import axial_cubic as ac
from axial_cubic import (p, imag, Q, eye, shifts, signs, turn, stencil, multishift,
                         field, row_reduce, response, sc, nine, pencil, rays)


def waves():
    # Twice the Fourier amplitudes of H_*.  The factor multiplying V is
    # a + b*sqrt(-3)/3.  All three spatial components of V are small.
    for j in (1, 2):
        yield eye[j], eye[j], -6, -4
    for z in (-1, 1):
        h = eye[1]+z*eye[2]
        yield h, h, 1, 0
        for q in (-1, 1):
            yield eye[0]+q*h, 2*eye[0]+q*h, 0, 1


def incidences():
    for i, u in enumerate(shifts):
        for d, v, a, b in waves():
            for sign in (-1, 1):
                k = shifts.index(tuple((u-sign*d[:3]) % 3))
                if a:
                    yield i, k, d, v, a, 0
                if b:
                    w = eye[0] if a else v
                    yield i, k, d, w, 0, sign*b


@contextmanager
def fourth_field():
    with field():
        # sqrt(-3) = 2 i sin(2 pi/3)
        r = int(2*imag*sc(np.array([Q]))[0][0]) % p
        assert (r*r+3) % p == 0
        saved, ac.inputs = ac.inputs, [[] for _ in shifts]
        try:
            for i, k, d, v, a, b in incidences():
                ac.inputs[i].append((k, d, v, (a+b*r*pow(3, -1, p)) % p))
            yield
        finally:
            ac.inputs = saved


def plane(roots, parity, axis):
    branches = [e for e in signs if not np.dot(e, parity) % 2]
    s, c, g, pm = stencil(roots, branches, axis)
    skip = [k for k in range(27) if any(
        not np.all((1+C) % p) or len(set(C[:3][S[:3] != 0])) < 2
        for S, C in zip(s[:, k], c[:, k]))]
    M = multishift(roots, branches, axis, skip=skip)
    return M, s, c, g, pm, skip


def normal(z):
    # The two special points have q_2 = +/- q_1. Compute M' N for
    # a change of q_2. N has purely passive polarizations on the children.
    roots = [turn(16, j) for j in z]
    M, s, c, g, pm, skip = plane(roots, (0, 1, 1), 1)
    assert not skip and pm == [1, 0, 2, 3]
    N = nine.kernel(M) % p
    assert N.shape == (540, 18) and not np.any(N[:108])
    N = N.reshape(5, 27, 4, 18)
    assert not np.any(N[:, :, :3, :])
    N = N[:, :, 3]
    R = np.zeros((M.shape[0], 18), dtype=np.int64)
    src = np.zeros((27, 22, 18), dtype=np.int64)
    for l in range(1, 5):
        ds = c[l]*eye[2]
        for i in range(27):
            R[135+i*12+11] -= ds[i, 2]*N[l, i]
            S, C = s[l, i], c[l, i]
            F = response(g, S, C)
            v = np.zeros(10, dtype=np.int64)
            v[:6] = 2*nine.star[:, 2]*pow(int(S[0]), -1, p) % p
            B = (F@v % p)*np.repeat([2*C[1], 2*C[2], 2, 2], [6, 6, 6, 4]) % p
            tot, w = 0, 0
            for k, d, V, coef in ac.inputs[i]:
                x, D, P = s[l, k, :3], d[pm][:3], V[pm][:3]
                A = np.cross(x, D)
                q = A@S[:3] % p
                dq = (np.cross(ds[k, :3], D)@S[:3]+A@ds[i, :3]) % p
                r, dr = P@S[:3] % p, P@ds[i, :3] % p
                tot += coef*(r*q % p) % p*N[l, k]
                w += coef*((r*dq+dr*q) % p) % p*N[l, k]
            assert not np.any(tot % p)
            src[i] -= np.outer(B, w % p)
    R[135+27*12:] = src.reshape(-1, 18)
    assert len(row_reduce(np.column_stack((M, R)))[1]) == 540
    print("Plane", z, "rank 522, adjoining transverse derivatives 540.")


def all_planes():
    # Each primitive residue of a normal modulo 64 lies in one of these cases.
    normals = np.array(list(product(range(64), repeat=3)), dtype=np.int64)
    count = 0
    for r in signs[1:]:
        j = r.index(1) if sum(r) == 1 else (r.index(0) if sum(r) == 2 else 2)
        a, b = [k for k in range(3) if k != j]
        if sum(r) == 2:
            choices = [(16, 2, n) for n in range(1, 16, 2)]
        elif r == (1, 0, 0):
            choices = [(16, 0, 3)]+[(8*t, n*t, 3)
                                     for t in (2, 4, 8) for n in (1, 3, 5, 7)]
        else:
            choices = [(8, n, 3) for n in range(0, 8, 2)]
        remaining = normals[np.all(normals % 2 == r, axis=1)]
        for d, x, y in choices:
            z = np.zeros(3, dtype=int)
            z[j], z[a], z[b] = x, 1, y
            remaining = remaining[remaining@z % d != 0]
            if r == (0, 1, 1) and y in (1, 15):
                normal((2, 1, 1 if y == 1 else -1))
            else:
                M = plane([turn(d, m) for m in z], r, a)[0]
                assert len(row_reduce(M)[1]) == 540, (r, d, z)
            count += 1
        assert not len(remaining)
    assert count == 49
    print("49 tests cover all 229376 primitive residues of the normal modulo 64.")


def lines():
    for w in product((-1, 0, 1), repeat=3):
        if next((i for i in w if i), 0) != 1:
            continue
        w = np.array(w)
        n = np.count_nonzero(w)
        pivot = np.flatnonzero(w)[0]
        q = [turn(16, i) for i in w]
        fixed = [shifts.index(tuple((w*a) % 3)) for a in range(3)]
        active = list(range(27))
        if n == 1:
            active = [i for i in active if i not in fixed]
        if n == 3:
            active = fixed
        M = multishift(q, [signs[0], w % 2], pivot, active, fixed, fixed)
        nullity = (6 if w[0] else 1) if n == 1 else (6 if n == 3 else 2*int(not w[0]))
        assert M.shape[1]-len(row_reduce(M)[1]) == nullity
        print("Line", w.tolist(), "width", M.shape[1], "nullity", nullity)

    outputs = [
        [26, 24, 21], [26, 24, 21], [25, 24, 21], [25, 24, 21],
        [26, 23, 20], [26, 25, 24], [26, 24, 23, 21], [26, 24, 23, 21],
        [25, 24, 22, 21], [25, 24, 22, 21], [26, 23, 20], [26, 25, 23, 22],
        [26, 25, 20, 19], [26, 25, 20, 19], [23, 22, 20, 19], [23, 22, 20, 19],
        [26, 25, 24], [26, 25, 23, 22]]
    assert len(list(rays())) == len(outputs)
    for h in range(1, 14):
        for a in (1, 3, 5, 7):
            x = turn(2**(h+3), a)
            for (u, v), js in zip(rays(), outputs):
                M = pencil(u, v, x, turn(8), js)
                assert len(row_reduce(M)[1]) == 18, (u, v, h, a)
    print("All other slopes: 13 x 4 x 18 full rank witnesses.")


def phase(u, w, gamma, l):
    # u = tan(x/2)/sqrt(3), all sines divided by sin(Q).
    # Numerators relative to a denominator 2*(1+3u^2) on a child
    # or 2*(1+3u^2)^2 on the parent.
    D, S, C = 1+3*u*u, 4*u, 1-3*u*u
    if l == 0:
        D, S, C = D*D, 2*S*C, 2*C*C-D*D
    sg = (0, 1, -1)[gamma]
    cg = (2, -1, -1)[gamma]
    if not w:
        return 2*sg*D, cg*D
    b = -1 if l == 2 else 1
    return b*(S*cg+2*C*sg), b*(2*C*cg-3*S*sg)//2


def exact_columns(u, diagonal):
    # Six columns of shifts along the passive axis. Each scalar entry
    # is stored by its two rational components for 1 and sqrt(-3).
    blocks = []
    for l in range(3):
        if diagonal and l == 0:
            continue
        m = (0, 1, int(diagonal))
        ph = np.array([[phase(u, w, (j if l == 0 else -j) % 3, l)
                        for j, w in zip(gamma, m)] for gamma in shifts], dtype=object)
        s = ph[:, :, 0]
        M = np.zeros((27, 6, 2), dtype=object)
        for i, k, d, v, a, b in incidences():
            j0, j1, j2 = shifts[k]
            if diagonal:
                if j0:
                    continue
                ix = [(a0, b0) for a0 in range(3) for b0 in range(a0, 3)].index(
                    tuple(sorted((j1, j2))))
                mult = 1
            else:
                if not j2:
                    continue
                ix = j1+3*int(j0 != 0)
                mult = (1, 1, -1)[j0]
                if l == 0:
                    mult *= 2*(1+3*u*u)
                else:
                    # c(x-gamma_1) or its negative, plus cos(Q)
                    mult *= ph[k, 1, 1]-(1+3*u*u)
            a1, a2, a3 = s[k]
            b1, b2, b3 = (int(x) for x in d[:3])
            c1, c2, c3 = s[i]
            q = ((a2*b3-a3*b2)*c1+(a3*b1-a1*b3)*c2+(a1*b2-a2*b1)*c3)
            value = mult*q*(s[i]@v[:3].astype(object))
            M[i, ix, 0] += 3*a*value
            M[i, ix, 1] += b*value
        X, Y = M[:, :, 0], M[:, :, 1]
        blocks.append(np.block([[X, -3*Y], [Y, X]]))
    return np.vstack(blocks)


def exact_low():
    for diagonal, count, target in ((False, 73, 10), (True, 31, 8)):
        ranks = []
        for u in range(count):
            M = exact_columns(u, diagonal)
            R = DomainMatrix.from_list_sympy(*M.shape, M.tolist())
            ranks.append(R.rank())
        assert max(ranks) == target
        print(f"Exact six-column test, diagonal={diagonal}, {count} samples, "
              f"maximum complex rank {target//2}.")


def cusp(i, n):
    # d(2^(m+3) x) is zero at a node x=n/2^i as soon as m+3 >= i.
    ans = np.zeros(len(n))
    for j in range(3, i):
        m = 1 << (i-j)
        d = np.array([min(int(k) % m, -int(k) % m)/m for k in n])
        keep = d > 0
        ans[keep] += 2.**(3-j)/np.sqrt(4-np.log2(d[keep]))
    return ans*2.**-32


def record(i, points):
    from fourth_repair import record as old

    E, phi = old(i, points)
    E[:, :, 0] += cusp(i, points[:, 0])[:, None]*E[:, :, 1]
    return E, phi


def trial():
    from shared_tones import total, Record, bracket, w0, I
    from fourth_repair import xyz

    for i in (4, 7, 12, 31):
        pts = np.column_stack((xyz, np.zeros(27, dtype=int)))
        assert np.array_equal(cusp(i, pts[:, 0]), cusp(i+1, 2*pts[:, 0]))
        for a, b in zip(record(i, pts), record(i+1, 2*pts)):
            assert np.max(abs(a-b)) < 2.e-15
    for i in (6, 12, 32, 96, 256):
        x = cusp(i, np.array([0, 3]))
        assert not x[0] and x[1] > 2.**-32/np.sqrt(i+1)
        print(f"Three steps at level {i:3}: 2^32 sqrt(i) times the shear = "
              f"{2.**32*np.sqrt(i)*x[1]:.6f}")
    print("Full C6 trial on BASE before comparisons.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (4, 5):
        total(i, field_fn=record, record=Record, commutator=bracket, phase=w0-2*I[0])


if __name__ == "__main__":
    exact_low()
    with fourth_field():
        M = multishift((3, 11, 7), signs)
        assert M.shape == (1161, 972) and len(row_reduce(M)[1]) == 972
        print("Full torus. Rank 972/972.")
        all_planes()
        lines()
    trial()
