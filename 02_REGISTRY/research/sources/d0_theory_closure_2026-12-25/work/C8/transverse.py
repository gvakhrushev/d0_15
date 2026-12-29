"""C8. Plane corrections to the order-three record and their exact masks."""
from itertools import product

import numpy as np

from check import BASE, ETA, site_rows
from resonance import Record, a, b, eps

I = np.eye(4, dtype=np.int64)
dirs = np.array([[0, 1, 0], [0, 1, 1], [0, 1, -1], [1, -1, -1], [1, 0, 0]])
probes = np.array([[1, 1, 0], [0, 0, 1]])
r = I[[0, 0, 0, 0, 1]].copy()
r[3] += I[1]
s = I[[2, 1, 1, 0, 2]].copy()
s[1] -= I[2]
s[[2, 3]] += I[2]
indices = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1)]


def exact_masks():
    A, B = a[:3], b[:3]
    assert np.all(dirs@A % 3)
    assert not np.any(np.diag(dirs@r[:, :3].T))
    assert not np.any(np.diag(dirs@s[:, :3].T))
    lines = [np.array(x) for x in product((-1, 0, 1), repeat=3) if x > (0, 0, 0)]
    left = [tuple(x) for x in lines if np.all(dirs@x != 0)]
    assert left == [tuple(A)] and len(lines) == 13
    for offset in probes:
        assert offset@A == 0
    print("Five plane normals cover 12 of 13 wave lines, only a omitted")
    # Every k belongs to a finite orbit under doubling. Compare the
    # full folded support with and without the plane normal (1,1,1).
    cases = 0
    for N in (12, 24, 42, 120, 282):
        Q = N//3
        shifts = np.array([0*A, Q*A, -Q*A, Q*B, -Q*B])
        for p in range(N):
            if 6*p % N == 0:
                continue
            k = p*A+Q*B
            assert not np.any((dirs@(k-shifts).T) % N == 0)
            qq = k+N*np.array(list(product((0, 1), repeat=3)))
            assert not np.any((dirs@(qq[:, None]-2*shifts).reshape(-1, 3).T) % (2*N) == 0)
            in111 = qq.sum(axis=1) % (2*N) == 0
            inlines = in111 & (qq[:, 2] % (2*N) == 4*Q)
            assert in111.sum() == 4 and inlines.sum() == 2
            cases += 1
    print(f"{cases} regular angles: both lifts retained; four with an extra 111 plane")


def psi(x):
    return abs(x-np.rint(x))


def corr(n, j):
    size = n.shape[:-1]
    xy = np.stack([n@r.T, n@s.T], axis=-1)
    values, idx = np.unique(xy.reshape(-1, 2), axis=0, return_inverse=True)
    z = np.zeros(len(values))
    for m in range(1, j):
        w = m**(-.5)-(m+1)**(-.5)
        z += w*psi(np.ldexp(values, m-j)).prod(axis=1)
    F = np.zeros((*size, 4, 4))
    for (i, l), q in zip(indices, np.moveaxis(z[idx].reshape(*size, 5), -1, 0)):
        F[..., i, l] = eps**2*q
    return F


class Planes(Record):
    def __init__(self, j):
        super().__init__(j, power=.5)

    def e(self, x):
        R = corr(self.argument(x), self.j)
        old = super().e(x)
        return old+BASE@R@np.linalg.solve(BASE, old)


def independent_checks():
    # Three-step mask without any floating point calculation.
    rng = np.random.default_rng(523)
    for N in (6, 9, 12):
        n = np.indices((N,)*3).reshape(3, -1).T
        Z = np.zeros(len(n), dtype=np.int64)
        for x, y in zip(r, s):
            z = rng.integers(-50, 51, (N, N))
            Z += z[(n@x[:3]) % N, (n@y[:3]) % N]
        Z += rng.integers(-50, 51, N)[(n@a[:3]) % N]
        Z = Z.reshape((N,)*3)
        spike = np.zeros_like(Z)
        spike[0, 0, 0] = 1

        def filtered(U, shift, axis):
            for v in [3*I[axis, :3], shift, *dirs]:
                U = np.roll(U, tuple(-v), (0, 1, 2))-U
            return U

        for i, shift in product(range(3), probes):
            assert not np.any(filtered(Z, shift, i))
            assert np.any(filtered(Z+spike, shift, i))
    print("Exact masks on five superposed bivariate arrays and one line; isolated spike detected")


def numerical():
    n = np.stack([I[0]*0, 3*I[0], I[2], I[2]+3*I[0], -I[1], I[0]+I[2]])
    print(" j   (527)/eps^2   K/t^2    y/t^2")
    for j in (16, 32, 64, 128, 256):
        h = 2.**(-j)
        w = j**(-.5)-(j+1)**(-.5)
        x = n*h
        rec = Planes(j)
        assert np.max(abs(rec.e(x)-Planes(j+1).e(x))) < 2.e-14
        F = np.linalg.solve(BASE, rec.e(x))
        z = (F[3, 0, 0]-F[2, 0, 0]-F[1, 0, 0]+F[0, 0, 0])/(eps**2*w)
        ge, gk, gp, gy = site_rows(rec, x, h, ETA, (0, 15))
        assert np.max(abs(ge)) == np.max(abs(gp)) == 0
        assert np.max(abs(gk[0]-gk[1])) == np.max(abs(gy[0]-gy[1])) == 0
        K = np.max(abs(gk))*h*h*j
        Y = np.max(abs(gy))*h*j
        assert abs(z-3/8) < .04
        assert 0 < K < .01 and 0 < Y < .01
        print(f"{j:3} {z:10.5f} {K:10.6f} {Y:10.6f}")


if __name__ == "__main__":
    exact_masks()
    independent_checks()
    numerical()
