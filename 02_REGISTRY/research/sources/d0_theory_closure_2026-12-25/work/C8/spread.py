"""C8. Old components in a three-dimensional four-wave record."""
from itertools import product
from math import pi, sqrt

import numpy as np
import sympy as sp

from interference import a, a1, b, b1, axes, c, actions, Four, torus, eps
from helicity import I, index, actual

Q = 2*pi/3


def tails(m):
    return np.array([sqrt(3/m)/9, (8/9)*2.**(-m)])


def second(m):
    # A smooth nonzero series on every scale, plus sparse pulses of the same sign.
    ans = np.full(2, (1/9)*2.**(-4*(m-3)))
    k = 64
    while k <= m:
        if m == k:
            ans[0] += 2.**(-k//4)
        if m == 3*k//2:
            ans[1] += 2.**(-k//4)
        k *= 8
    return ans


def terms(j, series=tails):
    return np.stack([series(m)-series(m+1) for m in range(3, j)]+[series(j)])


def waves(j, n, coeff):
    y = n@axes.T
    f = np.zeros(y.shape, complex)
    for m, (u, v) in enumerate(coeff, 3):
        p = (2*pi*index(m))*2.**(-j)
        f += (np.exp(1j*p*y)-1)*np.array([u, u, v, v])
    return f


def profile(j, n, unused=0.):
    return waves(j, n, terms(j)), None


def difference(j, n, coeff):
    result = np.zeros(len(n))
    for i in range(3):
        def at(x):
            p, r, q, s = waves(j, x, coeff).T
            return (np.cross(a[:3], b[:3])[i]*(p*q).imag
                    +np.cross(a1[:3], b1[:3])[i]*(r*s).imag)
        result += (at(n+I[i])-at(n-I[i]))/2
    return result


def matrix(j, coeff):
    p = np.array([2*pi*index(k)*2.**(-j) for k in range(3, j+1)])
    # Full cosine amplitudes divided by the step; do not subtract 1 numerically.
    u = -4*np.sin(p/2)**2*coeff[:, 0]
    v = np.sin(p)*(coeff[:, 1]*2.**j)
    M = np.outer(u, v)
    np.fill_diagonal(M, 0.)
    M[-2:, -2:] = 0.
    return M


def aliases():
    for j in range(3, 112):
        N = 1 << j
        seen = {}
        for m, n, sign, pair in product(range(3, j+1), range(3, j+1), (1, -1), (0, 1)):
            key = tuple(sign*(int(A)*index(m)+int(B)*index(n)) % N
                        for A, B in zip(axes[pair, :3], axes[2+pair, :3]))
            if key in seen:
                assert seen[key] == (m, n, sign, 0) and pair == 1
                assert m == n or min(m, n) == j-1
            else:
                assert not pair or (m != n and min(m, n) < j-1)
                seen[key] = m, n, sign, pair
    rng = np.random.default_rng(1086)
    for j in (5, 6):
        n = torus(j)
        for coeff in (terms(j), rng.normal(size=(j-2, 2))+1j*rng.normal(size=(j-2, 2))):
            raw = difference(j, n, coeff)*2.**j
            expected = np.linalg.norm(matrix(j, coeff))**2
            assert abs(np.mean(raw**2)-expected) < 2.e-12*expected
            # Directly test both complex positive-frequency factors, including their phases.
            for pos, axis in enumerate((a, b)):
                r = np.arange(3, j-1)
                angles = np.outer(n@axes[2-2*pos], [index(int(m)) for m in r])
                angles += (n@axis)[:, None]*index(j)
                read = 2*raw@np.exp((-2j*pi*2.**(-j))*angles)/len(n)
                pred = matrix(j, coeff)
                assert np.max(abs(read-(pred[0:-2, -1] if pos else pred[-1, 0:-2]))) < 2.e-10
    print("Signed frequencies through j=111; direct 32^3, 64^3 squares and complex probes: OK")


class Record(Four):
    def data(self, x):
        n = np.rint(np.ldexp(x, self.j)).astype(np.int64)
        f, _ = profile(self.j, n)
        return f, None, np.zeros(x.shape[:-1]), None


def original():
    n = np.random.default_rng(1087).integers(-11, 12, (20, 4))
    for j in range(5, 10):
        x = n*2.**(-j)
        rec = Record(j, linked=False)
        E = rec.e(x)
        assert np.max(abs(E-Record(j+1).e(x))) < 3.e-15
        _, H, y = actual(rec, n)
        assert max(np.max(abs(y)), np.max(abs(H[:, :3]))) < 3.e-14
        pred = eps**2*c[:3]*((difference(j, n, terms(j))/np.linalg.det(E))[:, None])
        assert np.max(abs(pred)) > 1.e-6
        assert np.max(abs(H[:, 3, [2, 4, 5]]-pred)) < 3.e-14
    print("Stored frame and unlinked passive row at 20 sites x 5 levels, both sectors: OK")
    print("Linked record: 48 orientations, both sectors, all sites")
    print(" j       e part       K part       full C6    quadratic")
    for j in (3, 4):
        frame, connection, pred, raw = actions(j, profile)
        assert abs(raw-11/1536) < 2.e-14 and abs(pred-raw) < 2.e-14
        assert abs((frame+connection-pred)*4**j-297/268435456) < 1.e-8
        print(f"{j:2d} {frame:12.9f} {connection:12.9f} {frame+connection:12.9f} {pred:12.9f}")


def energy():
    Q0 = 2*sp.pi/3
    target = (4*sp.sqrt(3)*Q0/27)**2
    assert sp.simplify(target-64*sp.pi**2/2187) == 0
    print(" j     full square     tail A       gaps <=8       probe A")
    for j in (12, 24, 48, 96, 192, 384, 768):
        coeff = terms(j)
        M = matrix(j, coeff)
        r = np.array([2*pi*index(k)*coeff[k-3, 1] for k in range(3, j)])
        r /= np.linalg.norm(r)
        total = np.sum(M**2)
        primary = M[-1, :-1]
        print(f"{j:3d} {total:14.9f} {primary@primary:12.9f}"
              f" {sum(np.sum(np.diag(M,k)**2) for k in range(-8,9)):14.9f} {r@primary/2:13.9f}")
    assert abs(total-float(target)) < .002
    assert abs(primary@r/2+sqrt(float(target))/2) < .002
    print("Limits: square = 64*pi^2/2187, probe = -4*pi*sqrt(3)/81")


def pulses():
    target = 2*sp.Rational(17, 16)*sp.sin(2*sp.pi/3)**2*(2*sp.pi/3)**4
    probe = sp.sqrt(51)*sp.pi**2/36
    assert sp.simplify(target-17*sp.pi**4/54) == 0
    assert sp.simplify(target-8*probe**2) == 0
    print(" j   gap     full square     tail B       probe B")
    for m in (64, 512):
        j = 3*m//2
        coeff = terms(j, second)
        M = matrix(j, coeff)
        total = np.sum(M**2)
        r = np.array([2*pi*index(m-1), 2*pi*index(m)])*2.**(-m)
        r = r**2*np.array([-1., 1.])
        r /= np.linalg.norm(r)
        primary = M[m-4:m-2, -1]
        assert abs(total-float(target)) < 1.e-9
        assert abs(primary@r/2-float(probe)) < 1.e-9
        print(f"{j:3d} {j-m:5d} {total:15.9f} {primary@primary:12.9f} {primary@r/2:13.9f}")
    print("Limits on the active subsequence: square = 17*pi^4/54, probe = pi^2*sqrt(51)/36")


if __name__ == "__main__":
    aliases()
    energy()
    pulses()
    original()
