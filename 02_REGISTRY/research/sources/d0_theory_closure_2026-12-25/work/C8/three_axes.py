"""C8. Three intersecting families of C6 axial modes."""

from itertools import combinations

import numpy as np
import sympy as sp

from axis import I, SKEW, axial, bivectors, density, reduced_gradient, site_rows
from check import BASE, ETA, G


def modes(g):
    xs = []
    for i in range(3):
        p = [i, (i+1) % 3, (i+2) % 3, 3]
        b = sp.eye(4)[:, p]
        for k in range(3):
            r = bivectors(axial((b.T*g*b)[1:, 1:], *sp.eye(3)[:, k]))
            xs.append([b*r[p.index(j)]*b.T for j in I])
    return xs


def gram(g):
    xs = modes(g)
    d = -g-2*g[:, 3]*g[:, 3].T/g[3, 3]
    return sp.Matrix(9, 9, lambda i, j: -sum((u*d*x)[s, r] for r, u in enumerate(xs[i])
                                             for s, x in enumerate(xs[j])))/2


def ranks():
    std = sp.diag(-1, -1, -1, 1)
    e = sp.eye(4)
    e[3, 0] = 2
    tilted = e.T*std*e
    for g in (std, G, tilted):
        x = modes(g)
        passive = sp.Matrix([[(z[3])[r, t] for z in x] for r, t in combinations(I, 2)])
        p = sp.Matrix([[sum((a*g*z[t]-z[t]*g*a)[3, t] for t in I)
                        for z in x] for a in SKEW])
        full = sp.Matrix([[z[t][(r+1) % 3, (r+2) % 3] for z in x]
                          for r in range(3) for t in ((r+1) % 3, (r+2) % 3, 3)])
        assert full == sp.eye(9)
        assert passive.rank() == p.rank() == 6
        assert all(p[:, 3*r:3*r+3].rank() == 3 for r in range(3))
        assert all(sum((z[t][:, t] for t in I), sp.zeros(4, 1)).is_zero_matrix for z in x)
        assert all(z[i//3].is_zero_matrix for i, z in enumerate(x))
    print("diagonal, shifted, tilted: passive values 6, passive equation 6, spatial readout I_9")
    m = gram(tilted).extract([0, 5], [0, 5])
    assert m == sp.Matrix([[1, 3], [3, 5]])
    assert (sp.Matrix([[-3, 1]])*m*sp.Matrix([-3, 1]))[0] == -4
    print("same-site form: positive diagonals 1,5 but mixed value -4")


def parity():
    rng = np.random.default_rng(312)
    for n in (4, 8, 16):
        q = np.arange(2*n)
        t, x, y = np.meshgrid(q, q, q, indexing="ij")
        checker = 4*((x % 2 == 0) & (y % 2 == 0))-1
        b = rng.integers(-80, 80, size=(3,)+(2*n,)*3)
        psi = rng.integers(-12, 12, size=(2*n, 2*n))
        phi = rng.integers(-12, 12, size=(2*n, 1, 1))

        def d(a, i):
            return np.roll(a, -1, i)-np.roll(a, 1, i)

        weight = psi*phi
        p = sum(d(b[i], i) for i in range(3))
        observed = np.sum(p*weight*checker)
        actual = -sum(np.sum(b[i]*np.roll(checker, 1, i)*d(weight, i)) for i in range(3))
        assert observed == actual
        for i in range(3):
            assert np.sum(np.roll(checker, 1, i).reshape(2*n, n, 2, n, 2), (2, 4)).max() == 0
        # With no passive equation a second axial wave can hide in the
        # transverse parity filter even though it has zero full average.
        b0 = 1-2*(x % 2)
        assert np.mean(b0) == 0 and np.mean(b0*checker) == 1
        assert all(np.all(d(b0, i) == 0) for i in range(3))
    print("three-axis parity: exact central adjoint; unfiltered cross alias 1, full mean 0")


def both_sectors():
    # Periodic verification of the mixed coefficient, including the starts
    # of edges outside each based plaquette. Every axial array has mean zero.
    n = 4
    rng = np.random.default_rng(311)
    e = BASE.copy()
    e[:, 0] += 2*e[:, 3]
    g = e.T@ETA@e
    proj = np.eye(4)-np.outer(e[:, 3], e[:, 3]@ETA)/g[3, 3]
    y = np.array(modes(sp.Matrix(g)), float)
    generators = e@y@g@np.linalg.inv(e)
    a = rng.normal(scale=.1, size=(3, n, 3))
    a -= np.mean(a, axis=1, keepdims=True)
    data = np.zeros((n, n, n, 4, 4, 4))
    target = 0.
    for r in range(3):
        p = [r, (r+1) % 3, (r+2) % 3, 3]
        target += 2*n*n*sum(density(e[:, p], v) for v in a[r])
        shape = [1, 1, 1, 4, 4, 4]
        shape[r] = n
        waves = np.einsum("jk,kabc->jabc", a[r], generators[3*r:3*r+3])
        data += waves.reshape(shape)
    assert target > 0.
    for r in range(3):
        assert np.max(abs(np.diff(data[..., r, :, :], axis=r))) == 0.

    class Field:
        def e(self, p):
            return np.broadcast_to(e, p.shape+(4,))

        def phi(self, p, sector):
            return np.zeros(p.shape[:-1])

        def y(self, p, sector):
            return np.zeros_like(p)

        def K(self, p, r, sector):
            idx = np.rint(p/h).astype(int) % n
            return factor*h*data[idx[..., 0], idx[..., 1], idx[..., 2], r]

    lattice = np.indices((n,)*3).reshape(3, -1).T
    nodes = np.c_[lattice, np.zeros(n**3)]
    errors = []
    for m in (32, 128, 512):
        responses = []
        h = 1/m
        for factor in (1., -1.):
            ge, gk, _, _ = site_rows(Field(), h*nodes, h, ETA, (0, 15))
            frames = np.broadcast_to(e, ge.shape)
            k = (factor*h*data).reshape((-1, 4, 4, 4))
            responses.append(reduced_gradient(ge, gk, frames, k, proj))
        errors.append(abs(np.mean(responses)/target-1))
    assert errors[-1] < 5.e-6 and errors[0] > 90*errors[-1]
    print("3 axes, 64 cells, two sectors: relative errors", " ".join("%.2e" % t for t in errors))


def retained_filter():
    # Same transverse sites on the fine grid at even and odd axial indices.
    # Changing the transverse class in the second term returns an alias.
    rng = np.random.default_rng(314)
    for n in (5, 9, 12):
        old = 2*np.arange(n)
        y, z = rng.integers(-7, 8, size=(2, 2*n, 3))
        y[:, 0] = (-1)**np.arange(2*n)
        z[:, 0] = 0
        odd = 2*rng.integers(-17, 18, size=(n, 3))
        a = np.empty((2*n, 3), int)
        a[1::2] = odd
        a[::2] = (odd+np.roll(odd, 1, axis=0))//2
        total = a[:, None, None]+y[None, :, None]+z[None, None, :]
        response = total[:, ::2, ::2].sum(axis=(1, 2))
        other = total[:, 1::2, ::2].sum(axis=(1, 2))
        def residual(field, sample):
            return 2*field[old]-sample[old-1]-sample[old+1]
        assert not np.any(residual(response, response))
        assert np.all(residual(response, other)[:, 0] == 4*n*n)
        response[1, 2] += 1
        assert np.any(residual(response, response))
    print("same transverse grid: cancellation exact; wrong grid and one bad axial value detected")


if __name__ == "__main__":
    ranks()
    parity()
    both_sectors()
    retained_filter()
