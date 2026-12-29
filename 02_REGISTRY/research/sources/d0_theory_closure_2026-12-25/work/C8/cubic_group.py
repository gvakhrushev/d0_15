"""C8. Old and new waves, including simultaneous residue classes of (1122)."""
from itertools import combinations, product

import numpy as np
import sympy as sp

from residue_cell import Q, xyz, fit, loops


I = sp.eye(3)
M = sp.Matrix
T = sp.Symbol('T')
signs = (-1, 1)
directions = [M(x) for x in product((-1, 0, 1), repeat=3) if any(x)]


def res(x):
    return x.applyfunc(lambda a: (a+1) % 3-1)


def line(x, y):
    return x == y or x == -y


def forms(x):
    """Columns of a rational basis in the plane perpendicular to x."""
    return M.hstack(*x.T.nullspace())


def weight(k):
    return sp.diag(*[1-3*t**2/4 for t in k])


def producing_pairs():
    entries = []
    for a, b in combinations(directions, 2):
        n = a.cross(b)
        v = a+b
        d = res(v)
        if all(n) and n.dot(d):
            assert abs(n.dot(d)) == 3
            assert not line(a, d) and not line(b, d)
            assert d.dot(d) in (2, 3)
            assert v in [d-3*d[i]*I[:, i] for i in range(3) if d[i]]
            assert sorted([a.dot(a), b.dot(b)]) == [2, 5-d.dot(d)]
            entries.append((a, b, v, d))
    for a, b, v, d in entries:
        assert sum(v == u for _, _, u, _ in entries) == 4-d.dot(d)
        if d.dot(d) == 3:
            continue
        # Either factor may be the second distinguished direction.
        for e, f in ((a, b), (b, a)):
            w = e-f
            u = res(w)
            assert u.dot(u) == 2 and not line(u, d) and not line(u, e)
            assert abs(e.cross(-f).dot(u)) == 3
            other = [(r, s) for r, s, x, _ in entries
                     if x == w and r != e and s != e]
            assert len(other) == 1
            assert all(not line(x, e) and not line(x, d) for x in other[0])
    print("Producing pairs (both signs, unordered):", len(entries))
    print("Squared length of the residue and multiplicity of each sum:", sorted(set(
        (int(d.dot(d)), sum(v == w for _, _, w, _ in entries))
        for _, _, v, d in entries)))
    return entries


def triples(d):
    seen = set()
    for k in directions:
        if line(d, k) or tuple(k) in seen:
            continue
        B = [k, res(k+d), res(k-d)]
        seen.update(tuple(o*x) for o in signs for x in B)
        yield B
    assert len(seen) == 24


def old_minor(d, e):
    """p=0 and pi/3. The sine units are sin(Q)."""
    q = d
    c0 = weight(d)
    c = []
    s = []
    for v, w in zip(d, e):
        r = 1-3*v**2/2
        f = 1-w**2/2
        c.append((1+r*f-3*v*w/4)/2)
        s.append(v*f+r*w)
    C = sp.diag(*c)
    s = M(s)
    change = C*e*s.T - s*e.T*C - c0*e*q.T + q*e.T*c0
    A = M.hstack(change*forms(d), s, ((1+C.trace())*I-C)*s)
    return M([[0, 0, 1, 1+c0.trace()-sp.Rational(1, 4)]]).col_join(A).det()


def group_meter(k, f, e):
    return 4*(weight(k)*e*k.T+f*e.T*weight(f))


def block(d, B):
    L = sp.zeros(6)
    for m, o in product(range(3), signs):
        ix = (m-o) % 3
        k, e = B[m], B[ix]
        Y = forms(k).T*group_meter(k, o*d, e)*forms(d)
        L[2*m:2*m+2, 2*ix:2*ix+2] = (1 if o == 1 else T)*Y
    return L


def spectator(d, B, generators):
    z = d.cross(B[0])
    f = d.cross(z)
    P = [d-3*I[:, i] for i in range(3) if d[i]]
    assert all(a.dot(z) for a in generators)
    assert all(d.cross(e).cross(z) == sp.zeros(3, 1) for e in B)
    cosd = 2*weight(d)-I
    for e in B:
        assert all(e.cross(d)) is False
        s = cosd*e
        assert d.cross(s) != sp.zeros(3, 1) and not z.dot(s)
    # The axis equation has no direct G input. The other two chosen
    # equations use only Y. At the first row the slow frequency sets
    # must be disjoint for the two columns of amplitudes.
    first = next(i for i, k in enumerate(B) if k.dot(k) == 1 and
                 all(v+w != B[(i+1) % 3]-B[(i-1) % 3] for v in P for w in P))
    rows = []
    for m in (first, (first+1) % 3, (first-1) % 3):
        k = B[m]
        for kind in ("Y", "K"):
            if kind == "K" and k.dot(k) != 1:
                continue
            scalars = []
            for o in (1, -1):
                e = B[(m-o) % 3]
                R = group_meter(k, o*d, e) if kind == "Y" else e*k.T
                assert forms(k).T*R*z == sp.zeros(2, 1)
                scalars.append(int((z.cross(k)).dot(R*f)))
            if all(scalars):
                rows.append((m, kind, scalars))
                break
        if len(rows) == 2:
            break
    assert len(rows) == 2 and rows[0][0] == first
    print('    auxiliary equations (row, Y or K, factors)', rows)


def check_orbits(entries):
    for d in [M([1, 1, 0]), M([1, 1, 1])]:
        print('d =', tuple(d))
        generators = [u for a, b, _, r in entries if r == d for u in (a, b)]
        for B in triples(d):
            active = any(x in generators or -x in generators for x in B)
            assert all(all(d.cross(x)) == active for x in B)
            print("  orbit", [tuple(x) for x in B])
            L = block(d, B)
            if active:
                assert all(x in generators or -x in generators for x in B)
                assert all(sorted(map(abs, 16*d+e)) in
                           ([15, 16, 17], [1, 15, 16], [1, 16, 17], [1, 15, 17]) for e in B)
                v = sp.expand(L.det())
                c = v.coeff(T, 6)
                assert c and v == c*(T**6-1)
                minors = [(old_minor(d, e), old_minor(d, -e)) for e in B]
                assert all(a or b for a, b in minors)
                print("    p=pi/3 or -pi/3 minors", minors)
                print("    det / (T^6-1) =", c, "rank at 1 =", L.subs(T, 1).rank())
            else:
                assert L.rank() == 2
                spectator(d, B, generators)


def numeric_stencil():
    a, b, c, d = np.array([[-1, 0, 1], [0, 1, -1], [1, -1, 0], [1, 1, 1]])
    print("27 residues, 48 oriented loops, both meters. First component at b, divided by t^3.")
    print("  t           origin max     K(quarter)      Y(quarter)   Y(quarter, explicit)")
    target = -3*np.sqrt(3)
    for t in (.01, .005, .0025, .00125, .000625):
        values = []
        for x in (0., .25):
            pos = np.array([x, 0, 0])
            F = np.broadcast_to(np.eye(3), (27, 3, 3)).copy()
            F0 = np.eye(3)
            # At x=1/4 the central node has residue -1 on axis 0:
            # L_i = 3 mod 4, so the subtracted fast cosine uses 6*pi*x.
            frozen = lambda e: np.cos(6*np.pi*pos@e)
            for e in (a, b, c):
                R = 2*t*np.outer(e, e)
                F0 -= R*frozen(e)
                F += (np.cos(Q*((xyz+pos)@e))-frozen(e))[:, None, None]*R
            R = 2*t**3*np.outer(d, d)
            F += (np.cos(Q*((xyz+pos)@d))-frozen(d))[:, None, None]*R
            center = np.where((xyz == ([2, 0, 0] if x else [0, 0, 0])).all(axis=1))[0][0]
            assert np.max(abs(F[center]-np.eye(3))) < 1.e-14
            det0 = 1-4*t if x else (1-6*t)**2
            assert abs(np.linalg.det(F0)-det0) < 1.e-14
            alpha, p, g, y = fit(F)
            h, z = loops(F, alpha, p)
            assert max(np.max(abs(g-h)), np.max(abs(y-z))) < 1.e-13
            if not x:
                assert max(np.max(abs(h)), np.max(abs(z))) < 1.e-13
                values.append(max(np.max(abs(h)), np.max(abs(z))))
                continue
            phase = np.exp(-1j*Q*xyz@b)
            scale = -3*t**2*sum(np.cos(Q*(xyz+pos)@(d-3*e))
                                for e in np.eye(3))/np.linalg.det(F0)
            _, Y = loops(F, np.exp(2*scale), np.exp(4*scale/3))
            for Z in (h, z, Y):
                val = phase@Z[:, 0]/(27*t**3)
                assert abs(val.imag) < 1.e-5
                values.append(val.real)
        print(f"{t:8.6f} {'< 1e-13':>14}"+"".join(f"{v:16.4f}" for v in values[1:]))
    print("  limit", " "*14, f"{target:16.6f}"*3)
    assert max(abs(z-target) for z in values[1:]) < .1


def phases():
    d, b = M([1, 1, 1]), M([0, 1, -1])
    z = (sp.sqrt(3)+sp.I)/2
    for x in (sp.Integer(1), z):
        P = x**(-2)+2*x
        A = -3*P
        Y, K = sp.zeros(3, 1), sp.zeros(3, 1)
        for o in signs:
            f = o*d
            e = res(b-f)
            amp = (A if o == 1 else sp.conjugate(A))*x**e[0]
            Y += amp*group_meter(b, f, e)*e/6
            K += amp*e*b.dot(e)
        val = [sp.simplify(sp.expand_complex(C[0]*sp.I*sp.sqrt(3)/2)) for C in (K, Y)]
        ratio = sp.expand_complex((sp.conjugate(A)/A)**6).simplify()
        assert val == [0 if x == 1 else -3*sp.sqrt(3)]*2
        assert (ratio == 1) == (x == 1)
        print("Origin" if x == 1 else "Quarter", "T^6 =", ratio, "K and Y", val)


if __name__ == '__main__':
    check_orbits(producing_pairs())
    phases()
    numeric_stencil()
