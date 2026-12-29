"""C8. A four-profile attempt with three pairs on one plane and two simple planes."""
from collections import defaultdict
from itertools import product
from math import sqrt

import numpy as np
import sympy as sp

from four_planes import E, I, S, Q, BASE, Record, total, bracket, w0, amp, wave, angular, cube
from check import ETA, site_rows
from three_steps import fast

a, e = np.array([1, 0, -1]), np.array([1, 0, 1])
b, c = np.array([0, 1, -1]), np.array([1, 1, 0])
n, m, p = np.array([1, 1, 1]), np.array([-1, 1, -1]), np.array([-1, 1, 1])
directions = dict(a=a, e=e, b=b, c=c)
normals = dict(n=n, m=m, p=p)
axes = np.stack([a, e, b, c])
pol = np.stack([a, -b, -b, c])


def small_system():
    W = sp.Matrix(sp.symbols("x y z"))
    q = sp.Symbol("q")
    ident = {tuple(v): k for k, v in directions.items()}
    ident.update({tuple(u): str(i) for i, u in enumerate(np.eye(3, dtype=int))})
    ident.update({(1, -1, 0): "C", (0, 1, 1): "B"})
    for label, h in directions.items():
        table = defaultdict(list)
        for key, k in directions.items():
            if key == label:
                continue
            for name, t in normals.items():
                if not h@t:
                    continue
                for sig, eps in product(S, repeat=2):
                    r = cube(sig*t+eps*k)
                    if sum(abs(r)) == 3 or sum(abs(r)) == 1 and r[np.argmin(abs(h))]:
                        continue
                    if r[np.flatnonzero(r)[0]] < 0:
                        continue
                    table[ident[tuple(r)]].append((key, name, sig, eps, r))
        print(label, " ".join(z+"="+"+".join(k+t for k, t, *_ in row)
                             for z, row in sorted(table.items())))

        def single(z, deleted=()):
            (k, t, sign, _, angle), = [r for r in table[z] if r[0] not in deleted]
            mat = angular(sign*normals[t], directions[k], angle, W).jacobian(W)
            assert mat.rank() == 3
            return k+t

        if label == "e":
            assert single("b") == "an" and single("c") == "am"
            assert single("C", "a") == "bn" and single("B", "a") == "cm"
        if label == "b":
            assert single("c") == "am" and single("a") == "cm"
        if label == "c":
            assert single("b") == "an" and single("a") == "bn"
        if label == "a":
            for key, kernel in [("b", c), ("c", b)]:
                row = table[key]
                assert {l for l, *_ in row} == {"e", "c" if key == "b" else "b"}
                f = sum((angular(sig*normals[t], directions[k], r, W if k == "e"
                                 else sp.Matrix(e)*q) for k, t, sig, eps, r in row), sp.zeros(6, 1))
                mat = f.jacobian(W.col_join(sp.Matrix([q])))
                assert mat.rank() == 3 and mat.nullspace() == [sp.Matrix([*kernel, 1])]
        else:
            for idx in ("0", "1", "2"):
                if idx not in table:
                    continue
                (k, t, sig, eps, angle), = table[idx]
                hidden = np.array(h)
                hidden[2 if h[2] else 1] *= -1
                assert hidden@h == 0
                mat = angular(sig*normals[t], directions[k], angle, W).jacobian(W)
                assert mat*sp.Matrix(hidden) != sp.zeros(6, 1)
    print("All isolated short inputs have rank three. Two distinct kernels, four axial exclusions.")


def fields(i, points, local=False):
    x = points[:, :3]
    r = x@axes.T
    ids = range(3, i.bit_length()+1)
    if local:
        # Only fixed sites, i=2**k with even k. Omitted old packets are O(2**(-i)).
        k = i.bit_length()-1
        assert i == 1 << k and k % 2 == 0 and i >= 4096 and np.max(abs(x)) <= 4
        ids = [k]
    W = sum((wave(k, i, r[:, 1])*(1+2*fast(r[:, 1], i, 1 << k).real)/3
             for k in ids), start=np.zeros(len(points)))
    R = np.zeros(r.shape)
    T = np.zeros(len(points))
    phase = x@np.stack([n, m]).T
    for s in range(i-96 if local else 3, i+1):
        v, u = amp(s), amp(s+1) if s < i else 0.
        R += (v-u)*(fast(r, i, s).real-1)
        plus, minus = fast(phase, i, s).real.T
        T += .75*(v*v-u*u)*(plus-minus)
    return R, W, T


def form(R, W):
    return E+np.einsum("nk,ki,kj->nij", R, pol, axes)+W[:, None, None]*np.outer(e, e)


def frame(i, points):
    R, W, T = fields(i, points)
    F = form(R, W)
    A = np.zeros((len(points), 4, 4))
    A[:, 1:, :3] = np.exp(T[:, None, None])*(BASE[1:, :3]@F)
    A[:, 0, :] = np.exp(-T[:, None])*BASE[0]
    return A, T/3


def storage():
    anchor, _ = frame(16, np.zeros((1, 4), dtype=int))
    assert np.allclose(anchor[0, 0], np.array([1., 2., 3., 16.])/16, rtol=0, atol=1.e-14)
    err = 16*amp(3)+4*amp(8)/(1-2**(-.25))
    assert err < .06
    print("Uniform bound on ||F-I||:", round(err, 9))
    r = np.random.default_rng(1537).integers(-2500, 2500, (139, 4))
    for j in [*range(3, 24), 31, 32, 63, 64]:
        for u, v in zip(frame(j, r), frame(j+1, 2*r)):
            assert np.max(abs(u-v)) < 2.e-13
        if j <= 23:
            for axis in (1, 3):
                def turn(i, t):
                    K = Record(i).K(r*2.**(-j)+t*I[axis]*2.**(-j-2), axis, 0)
                    return np.linalg.solve(I-K/2, I+K/2)
                assert np.max(abs(turn(j, 2)-turn(j+1, 1)@turn(j+1, 3))) < 2.e-13
    print("Nested samples and both half-rotations through grid 23. Profiles also near grids 32 and 64.")


center = np.array([1, 0, 2], dtype=int)
up = np.eye(3, dtype=int)


def neighbors(index):
    for axis in (0, 2):
        for sign, offset in product(S, (-1, 0, 1)):
            num = sign*(2 if offset == 0 else 1)
            yield axis, up[axis]*sign+up[index]*offset, index, num
            yield axis, up[index]*sign+up[axis]*offset, axis, -num


def exact_residue():
    # (p-1) F in (1058) has coefficients q and q*B at orders two and three.
    def cosrel(z):
        return sp.Rational(-3, 2) if z % 3 else sp.Integer(0)

    def B0(z):
        return sum((cosrel(d@z)*sp.Matrix(np.outer(v, d)) for d, v in zip(axes, pol)),
                   sp.zeros(3, 3))
    B = B0(center)
    e0 = sp.Matrix(e)
    first, second = sp.zeros(3, 3), sp.zeros(3, 3)
    for row, offset, col, num in neighbors(1):
        z = center+offset
        q = cosrel(n@z)-cosrel(m@z)
        assert z@e % 3 or q == 0
        first[row, col] += q*num/8
        second[row, :] += q*num/8*B0(z)[:, col].T
    assert (e0.T*first*e0)[0] == 0
    value = (e0.T*(B.T*first+first*B.T-second)*e0)[0]
    assert value == -sp.Rational(9, 8)
    print("Coefficient of mixed Y in component 1 after removing W: order two 0, order three", value)


def measured():
    xyz = np.indices((3, 3, 3)).reshape(3, -1).T
    six = np.concatenate([xyz+h for h in np.vstack([up, -up])])
    extra = list(neighbors(1))
    pts = np.vstack([six, [center+off for _, off, _, _ in extra], center])
    target = 1.5*np.sin(Q)*(np.outer(np.sin(Q*(xyz@n)), n)-np.outer(np.sin(Q*(xyz@m)), m))
    assert abs(np.linalg.norm(target)/sqrt(27)-2.25) < 1.e-14

    def div(g, v):
        mass = g[:len(six)].reshape(6, 27)
        return (mass[:3]-mass[3:]).T@v/2
    print("i    RMS N/t^2        delta Y/(W t^3)       max third plane/t^2")
    for k in (4, 6, 8, 10, 12, 16, 20, 24, 28):
        i = 1 << k
        t = amp(i)
        R, W, T = fields(i, pts, local=i > 4096)
        A, H, B, C = R.T
        assert abs(W[-1]/t+2) < 1.e-9
        third = div((H-B)*C+W*(C-B), p)
        actual = -np.outer(div(A*B, n), n)+np.outer(div(A*C, m), m)+np.outer(third, p)
        assert np.max(abs(actual/t**2-target)) < 22/i
        F = form(R, 0*W)
        G = form(R, W)
        # Recompute all central minors without subtracting nearly identical diagonal entries.
        raw = np.zeros_like(actual)
        for l in range(3):
            for r in range(l+1, 4):
                col = R[:, l, None]*pol[l]+(W[:, None]*e if l == 1 else 0.)
                tmp = np.cross(col, R[:, r, None]*pol[r])[:len(six)].reshape(6, 27, 3)
                raw += np.einsum("rni,r->ni", tmp[:3]-tmp[3:], np.cross(axes[l], axes[r]))/2
        assert np.max(abs(actual-raw)) < 1.e-13*t*t
        r = np.expm1(4*T/3)
        change = np.zeros((3, 3))
        old = np.zeros((3, 3))
        for h, (row, _, col, num) in enumerate(extra, len(six)):
            old[row] += num/8*r[h]*F[h, :, col]
            change[row] += num/8*r[h]*(W[h]*e*e[col])
        inv = np.linalg.inv(F[-1])
        after = np.linalg.inv(G[-1])
        result = ((after*change).sum()-W[-1]*((np.outer(inv@e, e@after))*old).sum())
        value = result/(W[-1]*t**3)
        assert abs(value+9/8) < 1/(t*i)+30*t
        print(f"{i:4d} {np.linalg.norm(actual)/sqrt(27)/t**2:14.9f} {value:21.9f}"
              f" {np.max(abs(third))/t**2:23.9f}")


def original(frame_fn=frame):
    site = np.indices((3, 3, 3, 1)).reshape(4, -1).T
    halo = np.indices((5, 5, 5, 1)).reshape(4, -1).T-np.array([1, 1, 1, 0])
    print("27 sites for active W. Maximum original residuals, 48 loops and both meters.")
    for i in (16, 17, 31):
        rec = Record(i)
        h = 2.**(-i)
        E0, phi = frame_fn(i, halo)

        def at(x):
            d = np.rint(x[..., :3]/h).astype(int)+1
            assert d.min() >= 0 and d.max() <= 4
            return d@np.array([25, 5, 1])
        rec.e = lambda x: E0[at(x)]
        rec.phi = lambda x, sector: phi[at(x)]
        rows = site_rows(rec, site*h, h, ETA, (0, 15))
        assert all(np.isfinite(w).all() for w in rows)
        print(f"{i:3d}   " + " ".join(f"{abs(w).max():.6f}" for w in rows))


if __name__ == "__main__":
    small_system()
    exact_residue()
    storage()
    measured()
    original()
    print("One whole torus per grid, 48 oriented loops and both meters.")
    print("  i  sites     full C6       (981)     e        K        Phi      y   (maxima)")
    for i in (3, 4, 5):
        total(i, field_fn=frame, record=Record, commutator=bracket, phase=w0-2*I[0])
