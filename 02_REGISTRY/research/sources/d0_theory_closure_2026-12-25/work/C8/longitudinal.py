"""C8. Collinear cancellation on selected levels and on their two halves."""
from fractions import Fraction
from itertools import product

import numpy as np
import sympy as sp

from check import BASE, ETA, site_rows
from helicity import T, I, index, actual
from interference import Four, eps, mu, a, b, bracket, torus
from layers import directions

Q = 2*np.pi/3
P = np.array([1, -1, 0, 0])
R = np.array([0, 0, -1, 0])
pulse = [4, 8, 16, 32]


def sample(j, n):
    # All phases use integer residues on the current grid, including future pulses.
    def phase(m, axis):
        N = 1 << j
        # Modulo 2^j, signed int64 wrap is harmless for j<=54.
        return (n@axis*index(min(m, j)) % N)*(2*np.pi/N)

    def cos_at(m, axis):
        return np.cos(phase(m, axis))

    f, g, t, phi = np.zeros((4, len(n)))
    for i in range(3, min(j, 20)+1):
        w = 2.**(-3*i)*(1 if i == j else 7/8)
        f += w*(cos_at(i, a)-1)
        g += w*(cos_at(i, b)-1)

    for k in pulse:
        J, M = 3*k, 2*k
        f += 2.**(-k//2)*(cos_at(J, a)-cos_at(J-1, a))
        g += 2.**(-k)*(cos_at(M, b)-cos_at(M-1, b))

    for k in pulse:
        J, M = 3*k, 2*k
        # Freeze the denominator strictly before the pulse, including the smooth series.
        old_g = sum((7/8)*2.**(-3*m)*(cos_at(m, b)-1) for m in range(3, min(21, M-1)))
        for u in pulse:
            if u < k:
                old_g += 2.**(-u)*(cos_at(2*u, b)-cos_at(2*u-1, b))
        D = 1-eps*old_g
        old = np.sin(phase(M, b))+.5*np.sin(phase(M-1, b))
        common = 2.**(-5*k//2)*eps**2*Q*old/D
        for r, sign, p in ((J, 1, -Q), (J-1, -1, Q/2)):
            C = np.cos(p/2)**2
            term = common*sign*np.tan(p/2)*np.sin(phase(r, a))
            t += term
            phi -= term*C/(C+2)
    F = I+eps*(np.outer(P, a)*f[:, None, None]+np.outer(R, b)*g[:, None, None])
    return F, t, phi, f, g


class Record(Four):
    # Cache all vertex data before calling the 48-loop implementation.
    def __init__(self, j, nodes, tune=True, linked=False):
        super().__init__(j, tune=tune, linked=linked)
        self.periodic = j <= 4
        if self.periodic:
            all_pos = torus(j).astype(np.int64)
        else:
            all_pos = np.unique((nodes[:, None]+list_offsets).reshape(-1, 4), axis=0)
            self.ids = {tuple(x): i for i, x in enumerate(all_pos)}
        self.F, t, phi, f, g = sample(j, all_pos)
        self.scale, self.meter = tune*t, tune*phi
        self.frames = BASE@self.F*np.exp(self.scale[:, None, None]*T)
        self.H = np.exp(2*self.scale)*(1-eps*g)*(2+57*eps*f/32)
        inv = np.linalg.inv(self.frames)
        expected = -np.linalg.det(self.frames)*(inv@bracket@inv.transpose(0, 2, 1))[:, 1, 3]
        assert np.max(abs(self.H-expected)) < 1.e-13

    def pos(self, x):
        n = np.rint(np.ldexp(x, self.j)).astype(np.int64)
        if self.periodic:
            r = n % (1 << self.j)
            return (((r[..., 0] << self.j)+r[..., 1]) << self.j)+r[..., 2]
        keys = np.fromiter((self.ids[tuple(p)] for p in n.reshape(-1, 4)), dtype=int)
        return keys.reshape(n.shape[:-1])

    def data(self, x):
        ids = self.pos(x)
        return self.F[ids], None, self.scale[ids], None

    def e(self, x):
        return self.frames[self.pos(x)]

    def phi(self, x, sector):
        return self.meter[self.pos(x)]


list_offsets = np.array(list(product(range(-1, 2), repeat=4)))


def local(k, ell=0, count=14):
    j = 3*k+ell
    n = np.random.default_rng(1115).integers(-(1 << (j-1)), (1 << (j-1)), (count, 4))
    n[:, 3] = 0
    n = np.vstack([n, n+I[0].astype(int)])
    val = []
    for tune in (False, True):
        rec = Record(j, n, tune)
        _, H, y = actual(rec, n)
        gamma = H[:, 3, [2, 4, 5]]
        assert np.max(abs(H[:, :3])) < 2.e-13
        raw = np.column_stack([gamma, y])
        val.extend([np.max(abs(raw)), np.max(abs(raw[:count]-raw[count:]))])
    return np.array(val)*2.**(5*k//2)/eps**2


def algebra():
    assert np.array_equal(np.cross(P[:3], R[:3]), a[:3])
    assert a@P == a@R == 0 and b@R == -1
    sigma = sp.sqrt(3)
    for theta, coeff, after in [(-2*sp.pi/3, -sp.Rational(1, 9), -sp.Rational(5, 4)),
                                (sp.pi/3, -sp.Rational(3, 11), (6-5*sigma)/12)]:
        C = sp.cos(theta/2)**2
        assert sp.simplify(C+(2+C)*coeff) == 0
        assert sp.simplify(1-sp.cos(theta)-sp.sin(theta)*sp.tan(theta/2)) == 0
        residual = (1-sp.cos(theta/2))/2-sp.sin(theta/2)*sp.tan(theta/2)
        assert sp.simplify(residual-after) == 0
    print("One-level tuning of K and y: -1/9, -3/11. Lift defects: -5/4, (6-5*sqrt(3))/12")

    # n.sin(p a+q b) = A sin q (cos p-1) + B sin p (cos q-1).
    counts = {}
    for u, v, n in directions():
        A = sum(x*y for x, y, z in zip(n, v, u) if z)
        B = sum(x*y for x, y, z in zip(n, u, v) if z)
        assert sum(x*y for x, y in zip(n, u)) == sum(x*y for x, y in zip(n, v)) == 0
        order = 1 if sum(map(abs, u)) == 2 else 2
        assert (order == 1 and A != 0) or (order == 2 and not A and B != 0)
        for sn, cn, sm, cm in [(Fraction(3, 5), Fraction(4, 5), Fraction(-5, 13), Fraction(-12, 13)),
                               (Fraction(-8, 17), Fraction(-15, 17), Fraction(7, 25), Fraction(24, 25))]:
            lhs = sum(z*(x*sn*(cm if y else 1)+y*sm*(cn if x else 1))
                      for x, y, z in zip(u, v, n))
            assert lhs == A*sm*(cn-1)+B*sn*(cm-1)
        counts[order] = counts.get(order, 0)+1
    assert counts == {1: 144, 2: 48}
    print("Signed ordered pairs by power of the small angle:", sorted(counts.items()))


def checks():
    n = np.random.default_rng(1116).integers(-50, 50, (80, 4))
    for j in range(3, 25):
        for old, new in zip(sample(j, n), sample(j+1, 2*n)):
            assert np.max(abs(old-new)) < 2.e-14
    print("Frame, scale and meter agree at retained sites on 22 lifts")
    print(" k lift     jump in tuned (K,y) / jump without tuning, sampled adjacent sites")
    for k, ell in product((4, 8, 16), (0, 1)):
        r = local(k, ell, 10)
        assert np.min(r) > 0. and np.all(np.isfinite(r))
        if ell == 0:
            assert r[3] < r[1]/6
        else:
            assert r[3] > 2*r[1]
        print(f"{k:2d} {ell:3d}     "+("< 1/6" if not ell else "> 2"))


def linked(j):
    n = torus(j)
    h = 2.**(-j)
    rec = Record(j, n, linked=True)
    sums = np.zeros(3)
    for m in np.array_split(n, len(n)//64):
        x = m*h
        ge, gk, _, _ = site_rows(rec, x, h, ETA, (0, 15))
        de = (ge*rec.e(x)).sum()
        dk = sum(-(gk[:, :, r]*(ETA@rec.K(x+h*I[r]/2, r, 0))).sum() for r in (1, 3))
        phase = (2*np.pi*index(j)*h)*(m@(a+b))
        pred = (2*mu**2*rec.H[rec.pos(x)]*np.cos(phase)**2).sum()
        sums += np.array([de, dk, pred])
    de, dk, pred = sums/len(n)
    assert abs(de+dk-pred) < 3.e-8 and 1.7/256 < pred < 2.3/256
    print(f"{j:2d} {de:13.9f} {dk:13.9f} {de+dk:13.9f} {pred:13.9f}")


if __name__ == "__main__":
    algebra()
    checks()
    print("Linked, all sites, both sectors and 48 orientations")
    print(" j        e term        K term       full C6     quadratic")
    for level in (3, 4):
        linked(level)
