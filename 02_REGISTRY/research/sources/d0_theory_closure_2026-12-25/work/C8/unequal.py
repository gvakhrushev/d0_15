"""C8. A critical product of a one-third wave and a two-thirds modulated wave."""
from itertools import product
from math import gcd, sin, pi
import numpy as np
from check import site_rows, ETA, BASE

A, B = np.array([1, 1, 0, 0]), np.array([1, 0, 1, 0])
C = np.array([1, 0, 0, 0])
N = np.cross(A[:3], B[:3])
U, V = np.eye(4)[:2]/64


def profiles(x, j):
    t, w, c = x@A, x@B, x@C
    f = np.zeros_like(t)
    g = np.zeros_like(t)
    for m in range(j-1):
        f += 2**(-m/3)*np.sin(2*pi*2**m*t)
        g += 2**(-2*m/3)*np.sin(2*pi*2**m*w)*np.cos(2*pi*2**(m//2)*c)
    return f, g


def row_check():
    # Mixed part, keeping exactly the same nodes and both sensor sectors.
    rng = np.random.default_rng(20261226)
    for j in [4, 6, 8]:
        h = 2.**(-j)
        nodes = h*rng.integers(0, 2**j, size=(5, 4))

        class Record:
            def e(self, p):
                f, g = profiles(p, j)
                return BASE+on1*f[..., None, None]*np.outer(U, A)+on2*g[..., None, None]*np.outer(V, B)

            def K(self, p, r, a):
                return np.zeros(p.shape[:-1]+(4, 4))

            def phi(self, p, a):
                return np.zeros(p.shape[:-1])

            def y(self, p, a):
                return np.zeros(p.shape)

        def scalar(p):
            f, g = profiles(p, j)
            return f*g

        for f, g in zip(profiles(nodes, j), profiles(nodes, j+1)):
            assert np.max(abs(f-g)) < 2.e-13
        w = sum(n*(scalar(nodes+h*np.eye(4)[i])-scalar(nodes-h*np.eye(4)[i]))/(2*h)
                for i, n in enumerate(N))
        mixed = 0
        for on1, on2 in product([0, 1], repeat=2):
            r = Record()
            assert np.linalg.det(r.e(nodes)).min() > .5
            ge, gk, gp, gy = site_rows(r, nodes, h, ETA, (0, 15))
            assert all(np.isfinite(a).all() for a in (ge, gk, gp, gy))
            assert max(np.max(abs(ge)), np.max(abs(gp))) < 1.e-10
            if on2 == 0:
                assert max(np.max(abs(gy)), h*np.max(abs(gk))) < 1.e-10
            else:
                assert max(np.max(abs(gy)), h*np.max(abs(gk))) > 1.e-6
            mixed += (-1)**(on1+on2)*gk*h
        expected = np.zeros_like(mixed)
        expected[:, :, 3, 2, 3] = -w/(2*64**2)
        expected[:, :, 3, 3, 2] = w/(2*64**2)
        assert np.max(abs(mixed-expected)) < 5.e-11
        assert np.max(abs(w)) > .05
    print("Both sectors and all 24 connection entries: mixed term, storage and controls OK")


def spectral_check():
    # Index arithmetic includes every negative frequency and all sample aliases.
    assert abs(round(np.linalg.det(np.array([A[:3], B[:3], C[:3]])))) == 1
    for j in range(4, 32):
        n = 2**j
        m = j-2
        p, r = 2**m, 2**(m//2)
        targets = {(p, p, r), (p, p, n-r)}
        inputs = [(i, l, u, v, w)
                  for i, l in product(range(j-1), repeat=2)
                  for u, v, w in product((-1, 1), repeat=3)
                  if (u*2**i % n, v*2**l % n, w*2**(l//2) % n) in targets]
        assert inputs == [(m, m, 1, 1, -1), (m, m, 1, 1, 1)]
        # |Fourier coefficient| = (2+sin(2 pi r/n))/2, not including 1/64^2.
        assert gcd(p, n) == p and 0 < r < n//2
        value = 1+sin(2*pi*r/n)/2
        assert value > 1
        if j in (4, 8, 10, 20, 31):
            print("j=%2d amplitude=%.8f" % (j, value))
        if j <= 6:
            # Independent direct average over the entire torus, not one section.
            x = np.stack(np.meshgrid(*([np.arange(n)/n]*3), indexing="ij"), axis=-1)
            pts = np.pad(x, ((0, 0), (0, 0), (0, 0), (0, 1)))
            f, g = profiles(pts, j)
            w = sum(nx*(np.roll(f*g, -1, axis=i)-np.roll(f*g, 1, axis=i))*n/2
                    for i, nx in enumerate(N))
            spectrum = np.fft.fftn(w)/n**3
            dg = sum(nx*(np.roll(g, -1, axis=i)-np.roll(g, 1, axis=i))*n/2
                     for i, nx in enumerate(N))
            subtracted = np.fft.fftn(f*dg)/n**3
            frequencies = set()
            for sign in [-1, 1]:
                freq = (p*A+p*B+sign*r*C)[:3] % n
                frequencies.update({tuple(freq), tuple((-freq) % n)})
                assert abs(spectrum[tuple(freq)]-1j*(1+sign*(value-1))) < 1.e-10
                assert abs(subtracted[tuple(freq)]-.5j*(1-np.cos(2*pi*r/n))) < 1.e-10
            assert len(frequencies) == 4
            assert np.mean(w*w) >= 4+sin(2*pi*r/n)**2-1.e-10
    print("Four coefficients: levels 4..31; complete FFT grids 16,32,64; mean-square bound 4")


if __name__ == "__main__":
    row_check()
    spectral_check()
