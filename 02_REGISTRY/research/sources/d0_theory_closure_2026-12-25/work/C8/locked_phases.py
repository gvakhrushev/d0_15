"""C8. Exact third roots at every refinement, with adjacent levels cancelling."""
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from itertools import combinations, product
from math import gcd

import numpy as np
import sympy as sp

from birth import Trial
from check import BASE, ETA, site_rows
from cubic_group import M, directions, group_meter, res
from helicity import I, T, cayley_value
from interference import bracket, mu, rot, square
from residue_cell import Q, fit, loops, xyz

a, b, c, d, u = np.array([[-1, 0, 1], [0, 1, -1], [1, -1, 0],
                          [1, 1, 1], [1, 0, 0]])
shorts = np.stack((a, b, c))
eps = Fr(1, 1024)


def tail(i):
    """Real and imaginary / sqrt(3) components summed from i to infinity."""
    r = 0
    while i >= 2+3**(r+1)+(r+1):
        r += 1
    count = 3**r
    pos = i-(2+count+r)
    s, w = (-1)**r, eps/4**r
    assert 0 <= pos <= 2*count
    return (w*(4*count-Fr(1, 3)-Fr(pos, 2)), s*w*(Fr(1, 5)-Fr(pos % 2, 2)))


def coeff(m):
    return tuple(x-y for x, y in zip(tail(m), tail(m+1)))


def dot(x, y):
    return x[0]*y[0]+3*x[1]*y[1]


def cancellations():
    z = sp.symbols('x y r s')
    V = [M(e) for e in (a, b, c, -a, -b, -c)]
    D = M(d)
    pol = lambda v, j: z[2*j]*v+z[2*j+1]*D.cross(v)
    expect = 3*(dot(z, z)+2*dot(z, z[2:]))
    for i in range(3):
        w = D-3*sp.eye(3)[:, i]
        val = sp.zeros(3, 1)
        for j in [0, 1]:
            for e, f in (combinations(V, 2) if j == 0 else product(V, repeat=2)):
                if e+(-2)**j*f == w:
                    n = e.cross(f)
                    assert n.cross(D).is_zero_matrix
                    val += n.dot(D)*pol(e, 0).cross(pol(f, j))
        assert sp.expand(val-D*expect).is_zero_matrix

    for i in range(3, 1000):
        x, y = coeff(i), coeff(i+1)
        assert dot(x, x) == -2*dot(x, y) > 0
        assert tail(i)[0] > 0
    print("112, all three sums, polynomial times d:", sp.expand(expect))
    print("Adjacent cancellations exact at 997 levels. Without the next level, none.")
    print("                        i    i^p |tail|    (G_111)_0   |(G_i - G_(i+1))_0|")
    p = np.log(4/3)/np.log(3)
    for r in [0, 1, 4, 8, 20, 50]:
        i = 3**r+2+r
        g = 9*dot(tail(i), tail(i))
        z = 9*dot(tail(i+1), tail(i+1))
        print(f"{i:25} {i**p*np.sqrt(float(g))/3:.8f} {float(g):.6e} {float(abs(g-z)):.6e}")


def equal_sums():
    # All directions, both signs. Group by *actual* fastest vector.
    table = defaultdict(list)
    for gap in range(9):
        for e, f in (combinations(directions, 2) if gap == 0 else product(directions, repeat=2)):
            n = e.cross(f)
            if not all(n):
                continue
            v = e+(-2)**gap*f
            assert gcd(*map(int, v)) == 1
            table[tuple(v)].append((gap, n))
    stats = Counter()
    for v, items in table.items():
        D = max(k for k, _ in items)
        if D > 1:
            assert len(items) == 1
            assert len(set(map(abs, v))) == 3 and all(v)
            continue
        # Coefficient of each sine harmonic for all representations.
        rows = M([[sum(n[i]*(1 if x > 0 else -1) for i, x in enumerate(v)
                       if abs(x) == r) for _, n in items] for r in (1, 2, 3)])
        stats[tuple(sorted(map(abs, v))), len(items), rows.rank()] += 1
    assert stats == {((0, 1, 1), 2, 0): 12, ((0, 1, 2), 2, 1): 24,
                     ((1, 1, 2), 3, 1): 24, ((1, 1, 3), 2, 1): 24,
                     ((1, 2, 3), 2, 2): 48}
    print("Type, multiplicity, sine rank, signed vectors")
    for (v, count, rank), n in sorted(stats.items()):
        print(' ', ''.join(map(str, v)), count, rank, n)
    print("Unique primitive sums, gaps 2..8:", sum(max(j for j, _ in s) >= 2
                                                    for s in table.values()))


def third_order():
    D, B = M(d), M(b)
    z = sp.symbols('delta')
    Y, K = sp.zeros(3, 1), sp.zeros(3, 1)
    for o in (1, -1):
        e = res(B-o*D)
        y = e+z*B*e[0]
        K -= 9*e*B.dot(y)
        Y -= 9*group_meter(B, o*D, e)*y/6
    assert sp.expand(K[0]+36*z) == sp.expand(Y[0]+27*z) == 0
    print("Shear, b-mode first component in units of i sin Q:", K[0], Y[0])
    print(" t          K(fit)      Y(fit)      K(series)   Y(series)")
    for t in (.01, .005, .0025, .00125, .000625):
        for shear in (0, 1/16):
            F = np.broadcast_to(np.eye(3)-shear*np.outer(b, u), (27, 3, 3)).copy()
            for e in shorts:
                F += ((np.cos(Q*xyz@e)-1)*2*t)[:, None, None]*np.outer(e, e)
            alpha, p, g, y = fit(F)
            G, Y = loops(F, alpha, p)
            assert max(np.max(abs(g-G)), np.max(abs(y-Y))) < 1.e-13
            scale = -9*t**2*np.cos(Q*xyz@d)/(1-6*t)**2
            alpha0, p0 = np.exp(2*scale), np.exp(4*scale/3)
            K, Z = loops(F, alpha0, p0)
            if not shear:
                assert max(np.max(abs(g)), np.max(abs(y))) < 1.e-13
                continue
            normalized = (g[:, 0]/alpha, y[:, 0]/p, K[:, 0]/alpha0, Z[:, 0]/p0)
            vals = [np.exp(-1j*Q*xyz@b)@z/(27*t**3) for z in normalized]
            assert max(abs(q.real) for q in vals) < 1.e-5
            print(f"{t:.6f}  "+" ".join(f"{q.imag:11.6f}" for q in vals))
    goal = -np.sin(Q)*np.array([36, 27, 36, 27])/16
    assert np.max(abs(np.imag(vals)-goal)) < .03
    print(" limit    "+" ".join(f"{v:11.6f}" for v in goal))


def mat(r):
    """Tail columns before multiplication by cosine and by 2."""
    x, y = map(float, tail(r))
    return np.vstack((x*shorts+y*np.cross(d, shorts), 2.**(3-r)*b/48))


def size(r):
    return float(dot(tail(r), tail(r)))


def fields(j, n):
    # Physical period 3/8. At m >= j all corresponding exponentials agree.
    n = np.asarray(n)[..., :3]
    axes = np.vstack((shorts, u))
    M0 = np.broadcast_to(np.eye(3)-2*mat(3).T@axes, n.shape[:-1]+(3, 3)).copy()
    scale = np.zeros(n.shape[:-1])
    for m in range(3, j+1):
        den = 3*(1 << (j-m))
        cs = np.cos((2*np.pi/den)*((n@axes.T) % den))
        ds = np.cos((2*np.pi/den)*((n@d) % den))
        w = mat(m) if m == j else mat(m)-mat(m+1)
        add = (2*cs[..., :, None]*w).swapaxes(-1, -2)@axes
        before = size(m)/np.linalg.det(M0)
        M0 += add
        after = 0 if m == j else size(m+1)/np.linalg.det(M0)
        scale -= 9*(before-after)*ds
    ext = np.broadcast_to(I, n.shape[:-1]+(4, 4)).copy()
    ext[..., :3, :3] = M0
    assert np.max(abs(d@M0-d)) < 1.e-13
    return BASE@ext*np.exp(T*scale[..., None, None]), scale/3


class Record(Trial):
    def K(self, x, r, sector):
        phase = np.rint(np.ldexp(x[..., 2]-x[..., 0], self.j))
        angle = np.ldexp(mu*np.cos(Q*(phase % 3)), -self.j)
        return cayley_value(angle, np.where(square[r] == 0, 1., square[r]))[..., None, None]*rot[r]


def storage():
    nodes = np.random.default_rng(1215).integers(-200, 201, size=(100, 4))
    turn = lambda K: np.linalg.solve(I-K/2, I+K/2)
    for j in range(3, 18):
        x = nodes*2.**(-j)
        for e, f in zip(fields(j, nodes), fields(j+1, 2*nodes)):
            assert np.max(abs(e-f)) < 1.e-13
        for r in (1, 3):
            p = I[r]*2.**(-j-2)
            R = lambda l, k: turn(Record(l).K(x+k*p, r, 0))
            assert np.max(abs(R(j, 2)-R(j+1, 1)@R(j+1, 3))) < 1.e-13
    print("Stored frame, meters, two half-rotations through 15 refinements")


def full_rows(j):
    h, N = 2.**(-j), 3*(1 << (j-3))
    n = np.indices((N, N, N, 1)).reshape(4, -1).T
    es, ps = fields(j, n)
    def index(x):
        k = np.rint(np.ldexp(x[..., :3], j)).astype(np.int64) % N
        return (k[..., 0]*N+k[..., 1])*N+k[..., 2]
    rec = Record(j)
    rec.e = lambda x: es[index(x)]
    rec.phi = lambda x, sector: ps[index(x)]
    out = []
    for block in np.array_split(n, (len(n)+127)//128):
        x = h*block
        E = rec.e(x)
        inv = np.linalg.inv(E)
        ge, gk, _, gy = site_rows(rec, x, h, ETA, (0, 15))
        de = (ge*E).sum((-1, -2))
        dk = np.zeros(len(x))
        for i in (1, 3):
            Ki = rec.K(x+I[i]*h/2, i, 0)
            dk -= (gk[:, :, i]*(ETA@Ki)).sum((0, 2, 3))
        H = -np.linalg.det(E)*(inv@bracket@inv.transpose(0, 2, 1))[:, 1, 3]
        assert np.min(H) > 0
        pred = 2*H*(mu*np.cos(Q*((block[:, 2]-block[:, 0]) % 3)))**2
        out.append(np.stack([de, dk, pred, np.max(abs(gy), axis=(0, 2))]))
    result = np.hstack(out)
    de, dk, target, _ = result.mean(axis=1)
    assert abs(de+dk-target) < .02*h**2
    print(f"{j:3} {len(n):6} {de+dk:12.8f} {target:12.8f} {np.max(result[3]):12.6f}")


if __name__ == "__main__":
    cancellations()
    equal_sums()
    third_order()
    storage()
    print("Complete period and 48 oriented loops, both meters")
    print("  j  sites       full C6        (981)       max|gy|")
    for j in (3, 4, 5):
        full_rows(j)
