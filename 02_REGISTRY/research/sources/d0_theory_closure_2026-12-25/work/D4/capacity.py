"""Д4. Нить на трёхмерном торе. Максимизирующий вес и его перенос."""

import numpy as np
import sympy as sp


def exact():
    # Invariant in the third direction. Use a two-dimensional Green function.
    for n in (2, 4, 6):
        H = sp.eye(n * n)
        for k in range(n * n):
            i, j = divmod(k, n)
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                H[k, k] += n * n
                H[k, ((i + a) % n) * n + (j + b) % n] -= n * n
        g = sp.zeros(n * n, 1)
        g[0] = n * n
        v = H.inv(method="DM") * g
        assert H * v == g and min(v) > 0
        assert (v.T * H * v)[0] / n**2 == v[0] > 1
        # Error on replacing the linear weight by the square in (12).
        assert H * v.applyfunc(lambda x: x**2) != g * v[0]
        print("exact line", n, "X^2", v[0], "Y^2", 1)


def spectrum(n):
    w = 2 * np.pi * np.fft.fftfreq(n)
    s = (2 * n * np.sin(w / 2)) ** 2
    return 1 + s[:, None] + s[None, :]


def green(n):
    V = 1 / spectrum(n)
    h0 = V.sum()
    v = (n * n) * np.fft.ifft2(V).real / np.sqrt(h0)
    return h0, v


def apply_H(v):
    n = len(v)
    return v + n * n * sum(2 * v - np.roll(v, 1, d) - np.roll(v, -1, d) for d in (0, 1))


def check_weight():
    past = 0
    for n in (8, 16, 32, 64, 128, 256, 512):
        x2, v = green(n)
        assert x2 > past and v.min() > 0
        past = x2
        g = apply_H(v)
        assert abs((v * g).mean() - 1) < 1e-8
        assert abs(v[0, 0] ** 2 - x2) < 1e-12
        assert np.abs(apply_H(v * v)).mean() < 4 + 1e-7
        print("n=%3d   X^2=%.7f   Y^2/X^2=%.7f" % (n, x2, 1 / x2))
    for n in (16, 32, 64, 128):
        x2, v = green(n)
        w = np.fft.fftfreq(n)
        xx = np.sqrt(w[:, None] ** 2 + w[None, :] ** 2)
        y = np.clip((xx - 1 / 8) * 8, 0, 1)
        a = np.ones_like(y)
        a[y == 1] = 0
        inside = (y > 0) & (y < 1)
        a[inside] = 1 / (1 + np.exp(1 / (1 - y[inside]) - 1 / y[inside]))
        for s in (1, 2, 3):
            m = n * 2**s
            V = np.zeros((m, m), dtype=complex)
            k = np.round(n * w).astype(int)
            V[np.ix_(k, k)] = (m / n) ** 2 * np.fft.fft2(v) * a
            b = np.fft.ifft2(V)
            assert np.max(np.abs(b.imag)) < 1e-11
            b = b.real
            old = v.repeat(2**s, 0).repeat(2**s, 1)
            assert np.linalg.norm(b - old) / m < 2 / n
            assert abs((apply_H(b) * b).mean()) < 2
            assert np.abs(apply_H(b) * b).mean() < 5
            assert np.abs(apply_H(b * b)).mean() < 12
    print("12 transfers to depths 1,2,3: H^1, cell error, weighted H and H of square")


if __name__ == "__main__":
    exact()
    check_weight()
