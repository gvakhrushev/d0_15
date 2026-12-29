"""C8. Nested coefficients of a continuous profile, and transfer on special lines."""

from functools import lru_cache
from math import pi

import numpy as np
import sympy as sp

from check import ETA, encode, site_rows
from length import KAPPA
from oblique import BASIS, EPS, GEN, MU, NU, OFFSET, central, trig

SIGMA = 3/4


def weights(depth):
    r = np.arange(1 << depth)
    d = np.zeros_like(r, dtype=float)
    d[0] = 1/2
    d[1:] = .5*(1-SIGMA)*(SIGMA/2)**np.floor(np.log2(r[1:]))
    return d+.5*(SIGMA/2)**depth


@lru_cache(None)
def profiles(j):
    n = 1 << j
    L = np.zeros(n, dtype=complex)
    P = np.zeros(n)
    Y = np.zeros(n)
    k = np.arange(n)
    for m in range(1, j):
        b = 1 << m
        if b*2 < n:
            d = weights(j-m-2)
            at = b*(4*np.arange(len(d))+1)
            L[at] += d/(2*m*m)
            L[-at] += d/(2*m*m)
        else:
            L[b] += 1/(m*m)
        L[0] -= 1/(m*m)
        angle = 2*pi*((b*k) % n)/n
        P += (np.cos(angle)-1)/m**2
        Y += m*m*2.**(-m/2)*np.sin(angle)
    L = (np.fft.ifft(L)*n).real
    assert max(abs(L[0]), abs(P[0]), abs(Y[0])) < 1.e-12
    return L, P, Y


def coefficients(j, depth):
    n = 1 << j
    N = n << depth
    d = weights(depth)
    assert abs(d.sum()-1) < 1.e-14
    assert np.max(abs(weights(depth+1).reshape(2, -1).sum(0)-d)) < 1.e-14
    L = profiles(j+depth)[0]
    plus, minus = [np.fft.fft(np.roll(L, shift)-L)/N for shift in (-1, 1)]
    u = pi*(4*np.arange(len(d))+1)/(2 << depth)
    v = u[:, None]
    factor = np.sin(u+v)-np.sin(v)-np.sin(u)
    predicted = .25j*np.outer(d, d)*factor/(j-2)**4
    plus, minus = [z[n//4::n] for z in [plus, minus]]
    observed = (np.outer(plus, plus)-np.outer(minus, minus))/2
    assert np.max(abs(predicted-observed)) < 1.e-14
    assert np.all(factor != 0)
    a = d @ np.exp(1j*u)
    assert abs(a.imag*(a.real-1)-2*(j-2)**4*predicted.imag.sum()) < 1.e-13
    assert a.imag > 0
    scale = 2**depth*2*(j-2)**4
    return scale*np.sum(abs(predicted)), scale*abs(predicted.sum())


class Record:
    def __init__(self, j, null):
        self.j = j
        self.n = 2**j
        self.null = null

    def read(self, x):
        k = np.rint(self.n*x).astype(int) % self.n
        a, b, c = np.moveaxis(k[..., :3], -1, 0)
        t = (a+b) % self.n
        L, P, Y = profiles(self.j)
        _, _, v, p = trig(self.j, k)
        f = EPS*L[t]
        d = 1+f if self.null else OFFSET[1]+0*f
        r = np.stack([OFFSET[0]+NU*p, d, OFFSET[2]+NU*v], axis=-1)
        return f, KAPPA*L[(a+c) % self.n], EPS*P[a], r, MU*Y[t]*v

    def e(self, x):
        f, b, a, r, _ = self.read(x)
        e = np.broadcast_to(BASIS, x.shape+(4,)).copy()
        e[..., 1, 0] -= a
        e[..., 2, 0] += f
        e[..., 2, 1] += f
        e[..., 3, 0] += b
        e[..., 3, 2] += b
        e[..., 0, :3] = r
        return e

    def K(self, x, i, sector):
        omega = self.read(x)[-1]
        return (2*np.tan(omega/(2*self.n))*(i == 3))[..., None, None]*GEN

    def y(self, x, sector):
        return np.zeros_like(x)

    def phi(self, x, sector):
        return np.zeros(x.shape[:-1])


def rows(j, null):
    n = 1 << j
    f, f2 = Record(j, null), Record(j+1, null)
    x = np.random.default_rng(920+j).integers(n, size=(6, 4))/n
    E = f.e(x)
    assert np.min(np.linalg.det(E)) > .75
    assert np.max(abs(E-f2.e(x))) < 1.e-12
    if null:
        assert np.max(abs((E.swapaxes(1, 2)@ETA@E)[:, 1, 1])) < 1.e-13

    def rot(K):
        return np.linalg.inv(np.eye(4)-K/2)@(np.eye(4)+K/2)

    R, half = rot(f.K(x, 3, 0)), rot(f2.K(x, 3, 0))
    assert np.max(abs(R-half@half)) < 1.e-12
    ge, _, _, _ = site_rows(f, x, 1/n, ETA, (0, 15))
    p, _, _, r, omega = f.read(x)

    def sine(i, step):
        return n*np.sin((f.read(x+np.eye(4)[i]*step/n)[-1]-omega)/n)

    f1 = p[:, None]*np.array([1, 1, 0])+np.array([0, 1, 0])
    expected = -(np.cross(f1, r)*central(sine, j)).sum(-1)
    measured = (ge[:, 0, :]*E[:, 0, :]).sum(-1)
    assert np.max(abs(expected-measured)) < 2.e-8
    assert np.max(abs(measured)) > 1.e-5


def amplitude(j):
    return sum(.5*2**(l/2)*np.sin(2*pi*2.**(-l))*(1+(SIGMA/2)**(l-2))/2
               for l in range(2, j))


def tilted_difference(j):
    # The old node sees all m >= j with floor(m/8)<j. Group the common phases.
    total = sum(2.**((j-m)/2)*np.sin(pi*(2.**(m-j)+2.**(m//8-j)))**2 for m in range(j))
    for a in range(j//8, j):
        coeff = sum(2.**(-m/4) for m in range(max(8*a, j), 8*a+8))
        total += (1+(a == j-1))*2.**(j/2)*coeff**2*np.sin(pi*2.**(a-j))**2
    return total


def full(j):
    n = 1 << j
    x, y, z = np.indices((n, n, n))
    points = np.stack([x, y, z, x*0], axis=-1)
    f, _, _, r, omega = Record(j, False).read(points/n)
    f1 = np.stack([f, 1+f, f*0], -1)
    loop = central(lambda i, a: n*np.sin((np.roll(omega, -a, i)-omega)/n), j)
    grad = central(lambda i, a: np.roll(omega, -a, i), j)
    T = -np.mean((np.cross(f1, r)*loop).sum(-1))
    linear = -np.mean((np.cross(f1, r)*grad).sum(-1))
    v = (r[..., 2]-OFFSET[2])/NU
    L, _, Y = profiles(j)
    aj = -np.sqrt(n)*np.mean(Y*(np.roll(L, -1)-L))
    dj = -np.sqrt(n)*np.mean(v*(np.roll(v, -1, 0)-v))
    assert abs(aj-amplitude(j)) < 1.e-11
    assert abs(dj-tilted_difference(j)) < 1.e-11
    curl = n/2*(np.roll(r[..., 2], -1, 0)-np.roll(r[..., 2], 1, 0)
                - np.roll(r[..., 0], -1, 2)+np.roll(r[..., 0], 1, 2))
    mixed = MU*EPS*NU*aj*dj
    assert abs(linear-mixed-np.mean(omega*(1+f)*curl)) < 1.e-12
    assert abs(linear-mixed) < 1.e-12
    assert abs(T-linear) < 2*np.max(abs(omega))**3/n
    print(f"j={j} loop {T:.12f} mixed {mixed:.12f}")


def two_axes(A, m, G):
    # Equation (933). The same two readings also occur at an isolated point.
    u, v, w, x, alpha = sp.symbols("u v w x alpha")
    m = sp.Matrix([*m, 1])
    g = sp.diag(-A, 0)+G*m*m.T
    for s in ([1, 1, 0], [1, 1, 1], [3, -2, 5], [-2, -7, 0]):
        letter = encode(g, 0, alpha*sp.Matrix(s), (u, v, w), x)
        active = letter[1:13, :].jacobian([u, v, w, x, alpha])
        assert active.rank() == 5


def main():
    for depth in (0, 1, 2, 3, 5, 7, 9):
        weight, signed = coefficients(4, depth)
        print(f"depth {depth} terms {4**depth} absolute {weight:.5f} signed {signed:.5f}")
    for j in (3, 4, 6, 8):
        for null in (True, False):
            rows(j, null)
    print("stored sites, products, both sectors and 48 orientations, including g11=0")
    for j in range(3, 7):
        full(j)
    d = sum(2**(l/2)*np.sin(pi*2.**(-l))**2 for l in range(1, 128))
    for j in (36, 48, 64):
        linear = MU*EPS*NU*amplitude(j)*tilted_difference(j)
        print(f"j={j} grouped linear {linear:.12f} sine error at most {90000/2**j:.6g}")
    assert sp.Rational(1, 32*64*48*2)-sp.Rational(90000, 2**36) > sp.Rational(3, 10**6)
    print(f"limiting mean {MU*EPS*NU*amplitude(128)*d:.12f}")
    for m in ([0, 0, 0], [0, 0, 4], [2, 0, 1], [2, -3, 4]):
        two_axes(sp.Matrix([[4, 1, 2], [1, 9, -1], [2, -1, 16]]), m, sp.Integer(1))
    print("16 exact tests of two-axis recovery from the first two links")


if __name__ == "__main__":
    main()
