"""C8. Sparse second profile with two polarizations, statement (110)."""

from itertools import permutations, product

import numpy as np
import sympy as sp

from check import BASE, ETA, G, SKEW, site_rows
from unequal import A, B, N


def scale_envelope():
    # Use the largest term of the elementary upper modulus.
    # Units are log_2 multiplied by 12, so all comparisons are exact.
    d = [8**k for k in range(6)]
    jmax = 3*d[-2]
    b = [max(-4*m-12*max(0, j-m) for m in d) for j in range(jmax+1)]
    q = [9*j+b[j] for j in range(jmax+1)]
    for m in d[:-1]:
        assert q[m] == 5*m and q[3*m] == -m
    # Select unbiased old records, then the right maximum with delta=1/12.
    # In this test the second selection sometimes traverses thousands of levels.
    saved = -10**6
    future_max = [0]*(jmax+1)
    best = jmax
    for i in range(jmax, -1, -1):
        if i+b[i] > best+b[best]:
            best = i
        future_max[i] = best
    steps = []
    for k in range(jmax+1):
        if q[k] <= saved:
            continue
        saved = q[k]
        j = future_max[k]
        assert q[j] >= saved
        steps.append(j-k)
        if k % 137 != 0 and k not in d:
            continue
        assert all(b[i]+(i-j) <= b[j] for i in range(j, jmax+1))
        assert all(b[i] <= b[j]+9*(j-i) and q[i] <= q[j] for i in range(j+1))
    assert max(steps) > 500
    print("Peaks, 12*log2 modulus ratio at d, 3d:", [(q[m], q[3*m]) for m in d[:-1]])
    print("Two-sided choice, largest extra distance:", max(steps))


def two_signs():
    axes = [sp.Matrix([*x, 0]) for x in product([-1, 0, 1], repeat=3)
            if x > (0, 0, 0)]
    counts = [0, 0]
    for g in [G, sp.diag(-1, -1, -1, 1)]:
        inv = g.inv()
        for a, b in permutations(axes, 2):
            n = a[:3, :].cross(b[:3, :])
            if not all(n):
                continue
            triple = max(map(abs, n)) == 1
            for P, Q in [(2, 3), (1, 1)]:
                parts = []
                for sign in [-1, 1]:
                    xi = sign*P*a+Q*b
                    cube = xi.applyfunc(lambda z: z**3)
                    if n.dot(cube[:3, :]) == 0:
                        assert triple and P == Q
                        continue
                    parts.append(sp.Matrix.hstack(*[
                        (L*inv*xi).col_join(sp.Matrix([cube.dot(inv*L[:, 3])]))
                        for L in SKEW]))
                # With one active sign the limiting test is not decisive.
                r = sp.Matrix.vstack(*parts).rank()
                assert (len(parts) == 1 and r < 6) or (len(parts) == 2 and r == 6)
                counts[len(parts)-1] += 1
    assert counts == [48, 144]
    print("Common polarization, one sign inconclusive:", counts[0],
          "two signs force zero:", counts[1])


def waves(t, w, j):
    f = sum(2.**(-m/4)*np.sin(2*np.pi*2**m*t) for m in range(j))
    g1, g2 = np.zeros_like(w), np.zeros_like(w)
    d = 1
    while d < j:
        p = 2*np.pi*2**d*w
        g1 += 2.**(-d/3)*np.sin(p)
        g2 += 2.**(-d/3)*(np.cos(p)-1.)
        d *= 8
    return f, g1, g2


def physical():
    rng = np.random.default_rng(1772)
    I = np.eye(4)

    class Candidate:
        def e(self, x):
            f, g, z = waves(x@A, x@B, j)
            return BASE+(f[..., None, None]*np.outer(I[0], A)
                         + g[..., None, None]*np.outer(I[1], B)
                         + z[..., None, None]*np.outer(I[2], B))/128

        def K(self, x, r, a):
            return np.zeros(x.shape[:-1]+(4, 4))

        def phi(self, x, a):
            return np.zeros(x.shape[:-1])

        def y(self, x, a):
            return np.zeros(x.shape)

    for j in [3, 4, 7, 9, 10, 12]:
        n = 2**j
        x = rng.integers(n, size=(9, 4))/n
        for old, new in zip(waves(x@A, x@B, j), waves(x@A, x@B, j+1)):
            assert np.max(abs(old-new)) < 1.e-11
        ge, gk, gp, gy = site_rows(Candidate(), x, 1/n, ETA, (0, 15))
        def pair(y):
            f, g, z = waves(y@A, y@B, j)
            return np.stack([f*g, f*z], axis=-1)
        W = sum(m*(pair(x+I[i]/n)-pair(x-I[i]/n))*n/2
                for i, m in enumerate(N))
        expected = np.zeros_like(gk)
        expected[:, :, 3, 2, 3] = -W[:, 0]/(2*128**2)
        expected[:, :, 3, 1, 3] = W[:, 1]/(2*128**2)
        expected -= np.swapaxes(expected.copy(), -1, -2)
        assert max(np.max(abs(y)) for y in [ge, gp, gy]) < 1.e-7
        assert np.max(abs(gk/n-expected)) < 1.e-9
        assert np.min(np.max(abs(W), axis=0)) > .001
        if j == 9:
            w = np.arange(n)/n
            all_cos = waves(w, w, j)[2]
            missed = waves(w, w, j-1)[2]
            assert np.max(abs(all_cos-missed)) > .25
    print("Both sectors on 6 levels, two independent passive components and old sites OK")
    for d in [1, 8]:
        j = d+2
        n = 2**j
        x = np.arange(n)/n
        f, g, _ = waves(x, x, j)
        y = np.outer(f, g)
        W = sum(m*(np.roll(y, (-A[i], -B[i]), (0, 1))-np.roll(y, (A[i], B[i]), (0, 1)))*n/2
                for i, m in enumerate(N))
        signal = np.fft.fft2(W)[n//4, n//4]/n**2
        assert abs(signal-2j*2**(5*d/12)) < 1.e-9
        assert np.mean(W**2) >= 8*2**(5*d/6)-1.e-9
    print("FFT at both peaks, observed squared means meet the lower bound")


if __name__ == "__main__":
    scale_envelope()
    two_signs()
    physical()
