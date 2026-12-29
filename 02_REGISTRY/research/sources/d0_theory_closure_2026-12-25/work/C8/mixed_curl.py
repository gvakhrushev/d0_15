"""C8. Large mixed increments, axial cancellation and a stored triple of spins."""
from math import pi

import numpy as np
import sympy as sp

from dual_plane import (Data, I, R, ETA, P, T, rows, observed, eps, wave, z)


E0 = np.stack([z, *P.T], axis=1)@R
v = np.array([1., 1., 1., 0.])
w = np.array([1., -1., 0., 0.])
scale = 1/64
p, q = 1/3, 2/3


def flow(x, i, a):
    val = 0.*x
    for j in range(1, i):
        val += 2.**(-a*j)*(1.-np.cos(2*pi*((x*2**j) % 1)))
    return val


def shape(x, i, direction):
    f = flow(x@v, i, p)
    g = flow(x@direction, i, q)
    return (E0+scale*f[..., None, None]*np.outer(z, v)
            +scale*g[..., None, None]*np.outer(E0[:, 3], direction))


def spin(E, r):
    g = T(E)@ETA@E
    A, u, lam = g[..., 1:, 1:], g[..., 0, 3], g[..., 3, 3]
    a = g[..., 1:, 0]/u[..., None]
    H = a[..., :, None]*A[..., 2:3, :]
    U = (A-H-T(H))/lam[..., None, None]
    gain = lam**2/np.linalg.det(A)
    t = U@I[r, 1:, None]
    W = np.einsum("abc,...c->...ab", eps, t[..., 0])
    F = E[..., :, 1:]
    mat = gain[..., None, None]*(F@W@T(F)@ETA)
    trace = 2*gain**2*lam*np.linalg.det(U)
    assert np.all(trace > 0) and (abs(u) > .02).all()
    return mat, trace


class Mixture(Data):
    def __init__(self, i, direction, pulse=False):
        super().__init__(i, pulse)
        self.direction = direction

    def e(self, x):
        return shape(x, self.i, self.direction)

    def K(self, x, r, sector):
        if not self.wave:
            return np.zeros(x.shape[:-1]+(4, 4))
        t = x-self.h*I[r]/2
        amp = wave(t, self.i)
        return (self.h*amp)[..., None, None]*spin(self.e(t), r)[0]

    def formula(self, x):
        if np.array_equal(self.direction, v):
            return np.zeros(len(x))
        S, T0 = x@v, x@w
        diff = (flow(S+self.h, self.i, p)-flow(S-self.h, self.i, p))/2
        lap = (flow(T0+self.h, self.i, q)+flow(T0-self.h, self.i, q))/2-flow(T0, self.i, q)
        return -scale**2*np.linalg.det(E0)*diff*lap/(R[0, 0]*np.linalg.det(self.e(x))*self.h)


def checks():
    print(" i   parallel max   crossed free      error          spin error   storage    min trace")
    for i in [7, 10, 13]:
        h = 2.**(-i)
        x = np.zeros((23, 4))
        x[:, 0] = h*np.arange(23)
        x[:, 1] = h*((np.arange(23)*7) % 17)
        x[:, 2] = h*((np.arange(23)*11) % 19)
        base, cross, move = Mixture(i, v), Mixture(i, w), Mixture(i, w, True)
        assert np.array_equal(Mixture(i, v.copy()).formula(x), np.zeros(len(x)))
        flat = rows(base, x)
        noise = max(np.max(abs(a)) for a in flat)
        assert noise < 1.e-7
        E = cross.e(x)
        check = rows(cross, x)
        actual = observed(E, check[4])
        free = cross.formula(x)
        err = abs(actual-free).max()
        assert err < 1.e-9 and abs(free).max() > .0001
        assert abs(check[4][:, :, :3]).max() < 1.e-8
        assert max(abs(check[t]).max() for t in [0, 5, 6]) < 1.e-8
        nxt = Mixture(i+1, w, True)
        assert abs(E-nxt.e(x)).max() < 1.e-12
        storage = 0.
        for r in range(4):
            def turn(M, y):
                H = M.K(y+M.h*I[r]/2, r, 0)
                return np.linalg.solve(I-H/2, I+H/2)
            e = turn(move, x)-turn(nxt, x)@turn(nxt, x+nxt.h*I[r])
            storage = max(storage, abs(e).max()/h**(4/3))
        trial = rows(move, x)
        mis = abs(observed(E, trial[4])-free+wave(x, i)).max()
        print(f"{i:2}  {noise:12.3e}   {abs(free).max():12.7f}  {err:12.3e}"
              f"    {mis:10.6f}  {storage:9.4f}  {spin(E, 3)[1].min():10.5f}")
        assert np.isfinite(mis+storage+err) and mis < 5*h**(1/3) and storage < 40


def spectra():
    print(" i  one P in a parallel pair     sum for a crossed pair")
    H = lambda x: (1+np.exp(1j*x))/2
    D = lambda x: 1j*np.sin(x)*H(x)**3
    a, b = pi/8, pi/2
    ref1 = (2**(4*p+2*q)+2**(2*p+4*q))*(D(a)+D(b)-D(a+b))/4
    t = pi/4
    ref2 = 4j*(np.cos(t)-1)*np.sin(t)*H(2*t)*H(t)
    for i in [8, 10, 14]:
        m = 1 << i
        t0 = np.arange(m)/m
        F, G = flow(t0, i, p), flow(t0, i, q)
        def sym(f):
            g = (np.roll(f, -1)-np.roll(f, 1))/2
            for _ in range(3):
                g = (g+np.roll(g, -1))/2
            return g
        # 1/h times the normalized Fourier coefficient after removing scale^2 and the bivector.
        one = np.fft.fft(F*sym(G)+G*sym(F)-sym(F*G))[5*m//16]
        z1, z2 = [np.fft.fft(f)[m//8]/m for f in (F, G)]
        two = 2j*m*(np.cos(t)-1)*np.sin(t)*H(2*t)*H(t)*z1*z2
        if i == 8:
            # Direct divergence on the two phase variables without factorization.
            W = F[:, None]*G[None, :]
            dirs = [(int(v[j]), int(w[j])) for j in range(3)]
            roll = lambda A, e: np.roll(A, tuple(-s for s in e), axis=(0, 1))
            r = sum(c*(roll(W, e)-roll(W, (-e[0], -e[1])))/2
                    for c, e in zip([1, 1, -2], dirs))
            for e in dirs:
                r = (r+roll(r, e))/2
            assert abs(np.fft.fft2(r)[m//8, m//8]/m-two) < 1.e-10
        assert abs(one-ref1)+abs(two-ref2) < 1.e-10
        print(f"{i:2}      {abs(one):18.10f}            {abs(two):18.10f}")


def identities():
    # Product on two independent Fourier modes. Check the transverse difference formula.
    u = sp.symbols("u:3", nonzero=True)
    v1 = sp.symbols("v:3", nonzero=True)
    s = lambda x: (x-1/x)/2
    chi = lambda x: (x+1/x)/2
    r, t = [sp.Matrix(sp.symbols(name+":3")) for name in ("r", "t")]
    a, b, c = [sp.Matrix([s(y) for y in x]) for x in [u, v1, [u[j]*v1[j] for j in range(3)]]]
    left = c[0]*r.cross(t)[0]
    err = 0
    for i, j in [(1, 2), (2, 1)]:
        sign = j-i
        err += sign*(chi(v1[0])*((a[0]*r[i]-a[i]*r[0])*t[j]
                                 +r[0]*((a[i]+b[i])*t[j]-(b[i]*t[j]-b[j]*t[i])/2))
                     +chi(u[0])*(r[i]*(b[0]*t[j]-b[j]*t[0])
                                 +((a[j]+b[j])*r[i]-(a[j]*r[i]-a[i]*r[j])/2)*t[0]))
    assert sp.expand(left-err) == 0
    for i in range(3):
        assert sp.factor((a[i]+b[i])-(u[i]*v1[i]-1)*(1/u[i]+1/v1[i])/2) == 0
    print("Exact central product identity and cancellation by transverse differences.")


if __name__ == "__main__":
    identities()
    spectra()
    checks()
