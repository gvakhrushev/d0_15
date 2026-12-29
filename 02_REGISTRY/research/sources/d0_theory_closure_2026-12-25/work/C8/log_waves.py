"""C8. Two logarithmic waves and odd frequencies with unique lifts."""
from itertools import combinations, product
from math import log2, ceil

import numpy as np
import sympy as sp

from check import BASE, ETA, G, site_rows, symbol
from continuous import frequency
from unequal import A, B, N


def rotation():
    E = np.eye(4)
    rng = np.random.default_rng(57124)
    for j in (6, 8, 10):
        n = 2**j

        def f(t, level):
            def wave(i):
                return np.expm1(2j*np.pi*frequency(i)*t)
            return sum(wave(i)/(i*(i+1)) for i in range(1, level))+wave(level)/level

        def row(z):
            g = np.outer(z.conj(), z).imag
            return sum(v*(np.roll(g, (-A[i], -B[i]), (0, 1))
                          - np.roll(g, (A[i], B[i]), (0, 1)))*n/2
                       for i, v in enumerate(N))

        phase = np.arange(n)/n
        tail = np.expm1(2j*np.pi*frequency(j)*phase)/j
        assert np.max(abs(row(tail))) < 1.e-8
        assert frequency(j-2) == frequency(j-1)
        assert frequency(j-3) < frequency(j-1) < frequency(j)
        W = row(f(phase, j))
        coeff = np.fft.fft2(W)[-frequency(j-1), frequency(j)]/n**2
        p, q = -2*np.pi*frequency(j-1)/n, 2*np.pi*frequency(j)/n
        expected = n*(np.sin(p+q)-np.sin(p)-np.sin(q))/(j*j*(j-2))
        assert abs(coeff-expected) < 1.e-9
        assert np.mean(W**2) >= 2*expected**2-1.e-8
        # Counting only the latest of the two equal frequencies gives a wrong answer.
        assert abs(coeff/expected-(j-2)/(2*(j-1))) > .4

        pts = rng.integers(0, n, (9, 4))/n
        assert np.max(abs(f(pts@A, j)-f(pts@A, j+1))) < 1.e-10

        class Record:
            def e(self, x):
                u, v = f(x@A, j), f(x@B, j)
                return BASE+(u.real[..., None, None]*np.outer(E[0], A)
                             + u.imag[..., None, None]*np.outer(E[1], A)
                             + v.real[..., None, None]*np.outer(E[0], B)
                             + v.imag[..., None, None]*np.outer(E[1], B))/128

            def K(self, x, r, t):
                return np.zeros(x.shape[:-1]+(4, 4))

            def phi(self, x, t):
                return np.zeros(x.shape[:-1])

            def y(self, x, t):
                return np.zeros(x.shape)

        ge, gk, gp, gy = site_rows(Record(), pts, 1/n, ETA, (0, 15))
        assert max(np.max(abs(r)) for r in [ge, gp, gy]) < 1.e-7
        idx = np.rint(n*np.stack([pts@A, pts@B])).astype(int) % n
        out = np.zeros_like(gk)
        out[:, :, 3, 2, 3] = -W[tuple(idx)]/(2*128**2)
        out -= np.swapaxes(out.copy(), -1, -2)
        assert np.max(abs(gk/n-out)) < 1.e-8
    print("Equal tails cancel. Coefficient (171), physical rows in both sectors and old samples: j=6,8,10")


def transitions():
    dirs = [a for a in product((-1, 0, 1), repeat=3) if a > (0, 0, 0)]
    pairs = [(a, b) for a in dirs for b in dirs if all(np.cross(a, b))]
    assert len(pairs) == 48
    # Common odd denominator D. The signs are part of the labels.
    # Form the images of the fine grid in the old integer frequency units.
    for D in (3, 7, 15):
        j, M = 40, ceil(log2(8*D))+5
        labels = [i for i in range(-(D//2), D//2+1) if i]
        n = D*2**M
        power = (8*D-1).bit_length()
        inv = 1 << (M-power+1)
        fine = {}
        collision = False

        def residue(label, level):
            return (1 if label > 0 else -1)*((-abs(label)*pow(2, -level, D)) % D)

        def generate(level, depth):
            for m in range(power, depth+1):
                for u, t in product(labels, repeat=2):
                    R = residue(u, level-m)
                    small = R << (depth-m)
                    if small % (inv << (depth-M)) == 0:
                        continue
                    odd = (residue(t, level) % D) << depth
                    assert (small - (residue(u, level) << depth)) % D == 0
                    assert 8*abs(small) <= 1 << depth
                    for a, b in pairs:
                        k = tuple((small*x+odd*y) % (D << depth) for x, y in zip(a, b))
                        yield (a, b, u, t), k, m, small

        for label, k, m, _ in generate(j+1, M+1):
            # Doubling the frequency halves the denominator.
            old = tuple(t % n for t in k)
            if old in fine:
                assert fine[old][:2] == (label, k)
                collision |= fine[old][2] != m
            fine[old] = (label, k, m)
        count = 0
        shifted = False
        for label, k, m, small in generate(j, M):
            a, b, u, t = label
            lift = tuple((small*x+(residue(t, j+1) << (M+1))*y) % (2*n)
                         for x, y in zip(a, b))
            assert fine[k][:2] == (label, lift)
            shifted |= lift != k
            count += 1
        assert collision and count and shifted
        print("D =", D, "old terms =", count, "one fine lift per frequency, repeated labels allowed")


def internal():
    # Coefficients at the two possible minimal powers. Dropping one equation
    # cannot distinguish the two wedge terms (2,-1) for weights (1,2).
    r, s1, s2 = sp.symbols("r s1 s2")
    matrix = sp.Matrix([[s1, s2], [r-s1, r-s2]])
    assert matrix.det().expand() == (r*(s1-s2)).expand()
    assert matrix.subs({s1: 1, s2: 2, r: 3})*sp.Matrix([2, -1]) == sp.Matrix([0, 3])
    singular = sp.Matrix([[0, 0, 0, 1], [0, -1, 0, 0], [0, 0, -1, 0], [1, 0, 0, 1]])
    for g in (sp.diag(-1, -1, -1, 1), G, singular):
        low = symbol(g, [0]*4)[17:35, 1:19]
        high = symbol(g, [1, 2, -3, 0])[17:35, 1:19]
        assert low == high
        assert low.det() == 2**20*g[3, 3]**6*g.det()**3 != 0
    print("Two minimal powers: exact determinant, one orientation alone loses rank")
    print("18 active W columns: same block for different phases, three exact nonsingular tests")


if __name__ == "__main__":
    transitions()
    internal()
    rotation()
